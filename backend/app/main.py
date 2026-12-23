import asyncio
import io
import logging
import os
import re
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .config import get_settings
from .extractors import analyze_url, detect_platform
from .jobs import JobStore
from .schemas import AnalyzeRequest, DownloadRequest, ExtractionResult
from .security import client_ip, normalize_url

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("qin-downloader")
settings = get_settings()
store = JobStore(settings.job_ttl_seconds)
rate: dict[tuple[str, str], list[float]] = {}
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_methods=["GET", "POST"], allow_headers=["*"])


def error(code: str, message: str, status: int = 400) -> HTTPException:
    return HTTPException(status, detail={"success": False, "error": {"code": code, "message": message}})


def limited(ip: str, action: str, limit: int, window: int) -> None:
    now = time.time()
    key = (ip, action)
    values = [stamp for stamp in rate.get(key, []) if stamp > now - window]
    if len(values) >= limit: raise error("RATE_LIMITED", "Terlalu banyak permintaan. Coba lagi nanti.", 429)
    values.append(now); rate[key] = values


def cap_header(x_job_capability: str | None = Header(default=None)) -> str | None:
    return x_job_capability


@app.get("/api/v1/health")
async def health() -> dict:
    return {"status": "ok", "service": settings.app_name, "extractor": "yt-dlp", "ffmpeg": bool(os.getenv("PATH"))}


@app.post("/api/v1/analyze", response_model=ExtractionResult)
async def analyze(payload: AnalyzeRequest, request: Request) -> ExtractionResult:
    ip = client_ip(request, settings.trusted_proxy_ips)
    limited(ip, "analyze", settings.rate_limit_analyze, settings.rate_limit_analyze_window)
    url = normalize_url(str(payload.url))
    platform = detect_platform(url)
    if platform == "unknown": raise error("UNSUPPORTED_PLATFORM", "Platform belum didukung.")
    job_id, capability, expires = store.create(url)
    expires_at = datetime.fromtimestamp(expires, UTC)
    try:
        result = await asyncio.wait_for(analyze_url(url, platform, job_id, expires_at), settings.extraction_timeout)
    except TimeoutError as exc:
        raise error("EXTRACTION_TIMEOUT", "Analisis terlalu lama. Coba URL lain.", 504) from exc
    except Exception as exc:
        log.info({"event": "analysis_failed", "platform": platform, "error": type(exc).__name__})
        raise error("MEDIA_UNAVAILABLE", "Media publik tidak dapat diekstrak dari URL ini.", 422) from exc
    store.set_result(job_id, result)
    return result.model_copy(update={"capability": capability})


@app.get("/api/v1/jobs/{job_id}")
async def job_status(job_id: str) -> dict:
    job = store.get(job_id)
    if not job: raise error("JOB_NOT_FOUND", "Job tidak ditemukan atau sudah kedaluwarsa.", 404)
    return {"job_id": job_id, "status": "ready" if job.result else "analyzing", "expires_at": job.result.expires_at if job.result else None}


@app.post("/api/v1/download")
async def download(payload: DownloadRequest, request: Request, capability: str | None = Depends(cap_header)):
    ip = client_ip(request, settings.trusted_proxy_ips)
    limited(ip, "download", settings.rate_limit_download, settings.rate_limit_download_window)
    job = store.get(payload.job_id, capability)
    if not job or not job.result: raise error("INVALID_JOB", "Job tidak valid atau capability tidak cocok.", 404)
    selected = [item for item in job.result.media if item.id in {selection.media_id for selection in payload.selections}]
    if not selected: raise error("INVALID_SELECTION", "Media yang dipilih tidak tersedia.")
    # MVP streams through yt-dlp for one item; ZIP remains deterministic and avoids exposing source URLs.
    import yt_dlp
    def fetch(item):
        opts = {"quiet": True, "no_warnings": True, "format": "best", "outtmpl": "-"}
        with yt_dlp.YoutubeDL(opts) as downloader:
            info = downloader.extract_info(job.url, download=False)
            entries = [entry for entry in (info.get("entries") or [info]) if entry]
            source = entries[item.source_index] if item.source_index < len(entries) else info
            return downloader.urlopen(source["url"]).read()
    try:
        if payload.download_mode == "zip" or len(selected) > 1:
            archive = io.BytesIO()
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
                for index, item in enumerate(selected, start=1):
                    zf.writestr(f"{job.result.platform}_{job.result.post_id or payload.job_id}_{index:02d}.{item.extension}", await asyncio.to_thread(fetch, item))
            archive.seek(0)
            return StreamingResponse(archive, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="{job.result.platform}_media.zip"'})
        data = await asyncio.to_thread(fetch, selected[0])
        filename = re.sub(r"[^A-Za-z0-9_.-]", "_", f"{job.result.platform}_{job.result.post_id or payload.job_id}.{selected[0].extension}")
        return StreamingResponse(io.BytesIO(data), media_type="application/octet-stream", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    except Exception as exc:
        raise error("DOWNLOAD_FAILED", "Download gagal. Sumber media mungkin sudah berubah.", 502) from exc


@app.on_event("startup")
async def startup() -> None:
    Path(settings.temp_dir).mkdir(parents=True, exist_ok=True)
