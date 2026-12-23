import asyncio
import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

from .schemas import ExtractionResult, MediaFormat, MediaItem, MediaType

log = logging.getLogger(__name__)
EXECUTOR = ThreadPoolExecutor(max_workers=4)


def detect_platform(url: str) -> str:
    host = urlparse(url).hostname or ""
    if "instagram" in host: return "instagram"
    if "threads" in host: return "threads"
    if host in {"x.com", "www.x.com", "twitter.com", "www.twitter.com"}: return "x"
    if "facebook" in host or host == "fb.watch": return "facebook"
    if "reddit" in host or host in {"redd.it", "v.redd.it"}: return "reddit"
    if "discord" in host: return "discord"
    if "tiktok" in host: return "tiktok"
    return "unknown"


def _format(item: dict) -> MediaFormat:
    height = item.get("height")
    width = item.get("width")
    resolution = f"{height}p" if height else "original"
    return MediaFormat(format_id=str(item.get("format_id", "best")), resolution=resolution,
                       width=width, height=height, filesize=item.get("filesize") or item.get("filesize_approx"),
                       extension=item.get("ext") or "bin", has_audio=item.get("acodec") not in {None, "none"},
                       has_video=item.get("vcodec") not in {None, "none"})


def _extract(url: str, platform: str) -> dict:
    if not shutil.which("yt-dlp"):
        raise RuntimeError("yt-dlp is not installed")
    import yt_dlp
    options = {"quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": False,
               "extract_flat": False, "socket_timeout": 20}
    with yt_dlp.YoutubeDL(options) as downloader:
        return downloader.extract_info(url, download=False)


async def analyze_url(url: str, platform: str, job_id: str, expires_at) -> ExtractionResult:
    loop = asyncio.get_running_loop()
    info = await loop.run_in_executor(EXECUTOR, _extract, url, platform)
    entries = [entry for entry in (info.get("entries") or [info]) if entry]
    media: list[MediaItem] = []
    for index, item in enumerate(entries):
        formats = [_format(fmt) for fmt in item.get("formats", []) if fmt.get("vcodec") not in {None, "none"}]
        ext = item.get("ext") or "bin"
        kind = MediaType.video if item.get("duration") or formats else MediaType.image
        media.append(MediaItem(id=str(index), type=kind, title=item.get("title"), thumbnail=item.get("thumbnail"),
                               width=item.get("width"), height=item.get("height"), extension=ext,
                               filesize=item.get("filesize") or item.get("filesize_approx"), duration=item.get("duration"),
                               formats=formats[-12:], source_index=index))
    if not media:
        raise RuntimeError("No public media found")
    return ExtractionResult(job_id=job_id, platform=platform, post_id=str(info.get("id")) if info.get("id") else None,
                            title=info.get("title"), author=info.get("uploader") or info.get("channel"),
                            media_count=len(media), media=media, status="success", expires_at=expires_at)
