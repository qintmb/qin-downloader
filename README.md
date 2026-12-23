# Qin Downloader

MVP downloader media publik berbasis Next.js, FastAPI, dan yt-dlp. Mendukung Instagram, Threads, X, Facebook, Reddit, Discord, dan TikTok. Tidak memerlukan akun. Server tidak menyimpan media secara permanen.

## Jalankan lokal

```bash
cp .env.example .env
cd backend && ~/.local/bin/uv sync
~/.local/bin/uv run uvicorn app.main:app --reload --port 8000
```

Terminal kedua:

```bash
cd frontend
npm install
npm run dev
```

Buka `http://localhost:3000`.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Set `BACKEND_URL`, `CORS_ORIGINS`, dan `IP_HASH_SECRET` sebelum deployment Coolify. Compose memisahkan frontend/backend, memakai tmpfs untuk media sementara, serta volume hanya untuk Redis/PostgreSQL.

## API

- `POST /api/v1/analyze` — validasi URL, deteksi platform, ambil metadata.
- `GET /api/v1/jobs/{job_id}` — status job.
- `POST /api/v1/download` — download satu media atau ZIP.
- `GET /api/v1/health` — health check.

## Checklist verifikasi MVP

- [x] UI tanpa login, URL input, platform indicators, loading/error state.
- [x] Deteksi tujuh platform, termasuk TikTok, dan validasi hostname.
- [x] SSRF blocking untuk host private, loopback, link-local, reserved.
- [x] Metadata normalization dari yt-dlp.
- [x] Seleksi media dan ZIP response.
- [x] Rate limiting dasar per IP.
- [x] TTL job opaque ID.
- [x] Dockerfile dan compose deployment.
- [ ] Redis-backed rate limit/job coordination.
- [ ] PostgreSQL activity log dan migration.
- [ ] Discord Bot API attachment adapter.
- [ ] Live integration tests seluruh platform.

## Batasan

Platform dapat mengubah extractor atau meminta login. Qin Downloader menolak konten privat/login-required; tidak melewati DRM, paywall, atau access control. Backend MVP memakai in-memory job store agar development tetap ringan; gunakan Redis sebelum deployment publik berskala besar.
