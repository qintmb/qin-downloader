# Qin Downloader

MVP downloader media publik berbasis Next.js, FastAPI, dan yt-dlp. Mendukung Instagram, Threads, X, Facebook, Reddit, Discord, dan TikTok. Tidak memerlukan akun. Server tidak menyimpan media secara permanen.

---

## Daftar Isi

- [Prasyarat](#prasyarat)
- [Instalasi Lokal](#instalasi-lokal)
  - [Backend](#backend)
  - [Frontend](#frontend)
- [Docker](#docker)
- [Deploy ke Coolify](#deploy-ke-coolify)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [Arsitektur](#arsitektur)
- [Batasan](#batasan)

---

## Prasyarat

| Komponen | Versi | Keterangan |
|----------|-------|------------|
| Python | ≥ 3.12 | Backend runtime |
| Node.js | ≥ 20 | Frontend runtime |
| yt-dlp | latest | Ekstraksi media (otomatis terinstall via uv) |
| ffmpeg | any | Konversi/format media |
| Docker | ≥ 24 | Opsional, untuk containerized deployment |

**macOS:**
```bash
brew install python@3.12 node ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.12 python3.12-venv nodejs npm ffmpeg
```

**Arch Linux:**
```bash
sudo pacman -S python nodejs npm ffmpeg
```

---

## Instalasi Lokal

### Backend

1. **Clone repository:**
   ```bash
   git clone https://github.com/qintmb/qin-downloader.git
   cd qin-downloader
   ```

2. **Buat environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Install dependencies dengan uv:**
   ```bash
   cd backend
   ~/.local/bin/uv sync
   ```

   Jika belum punya uv:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   source ~/.bashrc  # atau ~/.zshrc
   ```

4. **Jalankan backend:**
   ```bash
   ~/.local/bin/uv run uvicorn app.main:app --reload --port 8000
   ```

   Backend berjalan di `http://localhost:8000`.

5. **Verifikasi:**
   ```bash
   curl http://localhost:8000/api/v1/health
   # Output: {"status":"ok","service":"Qin Downloader","extractor":"yt-dlp","ffmpeg":true}
   ```

### Frontend

Buka terminal baru:

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Jalankan development server:**
   ```bash
   npm run dev
   ```

   Frontend berjalan di `http://localhost:3000`.

3. **Build untuk production:**
   ```bash
   npm run build
   npm run start
   ```

---

## Docker

### Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Frontend: `http://localhost:3000`  
Backend: `http://localhost:8000`

### Service di Docker Compose

| Service | Port | Fungsi |
|---------|------|--------|
| frontend | 3000 | Next.js app |
| backend | 8000 | FastAPI API |
| redis | 6379 | Job store (opsional, belum diaktifkan) |
| postgres | 5432 | Activity log (opsional, belum diaktifkan) |

### Stop Containers

```bash
docker compose down
```

Hapus volume juga:
```bash
docker compose down -v
```

### Lihat Logs

```bash
docker compose logs -f backend
docker compose logs -f frontend
```

---

## Deploy ke Coolify

Server `linux` sudah menjalankan Coolify. Langkah deploy:

### 1. Persiapan Repository

Pastikan repo sudah terpush ke GitHub:
```bash
git push origin main
```

### 2. Buat Resource di Coolify

1. Login ke Coolify dashboard (biasanya di port 8000 atau via domain).
2. Pilih **New Resource** → **Docker Compose**.
3. Connect GitHub repository: `qintmb/qin-downloader`.
4. Pilih branch: `main`.

### 3. Konfigurasi Environment

Di Coolify, buka tab **Environment** dan isi:

```env
APP_ENV=production
APP_NAME=Qin Downloader
FRONTEND_URL=https://your-domain.com
BACKEND_URL=https://api.your-domain.com
CORS_ORIGINS=https://your-domain.com
IP_HASH_SECRET=<generate-random-32-char-string>
RATE_LIMIT_ANALYZE=10
RATE_LIMIT_ANALYZE_WINDOW=60
RATE_LIMIT_DOWNLOAD=5
RATE_LIMIT_DOWNLOAD_WINDOW=600
JOB_TTL_SECONDS=900
EXTRACTION_TIMEOUT=120
MAX_MEDIA_SIZE_MB=500
TRUSTED_PROXY_IPS=<coolify-proxy-ip>
```

Generate secret:
```bash
openssl rand -base64 32
```

### 4. Konfigurasi Domain

- **Frontend:** Expose port 3000, assign domain (e.g., `dl.your-domain.com`).
- **Backend:** Expose port 8000, assign domain (e.g., `api.dl.your-domain.com`) atau biarkan internal jika pakai reverse proxy.

### 5. Deploy

Klik **Deploy** di Coolify. Tunggu hingga semua container healthy.

### 6. Verifikasi

```bash
curl https://api.your-domain.com/api/v1/health
```

---

## Environment Variables

| Variable | Default | Keterangan |
|----------|---------|------------|
| `APP_ENV` | `development` | Environment mode |
| `APP_NAME` | `Qin Downloader` | Nama aplikasi |
| `FRONTEND_URL` | `http://localhost:3000` | URL frontend |
| `BACKEND_URL` | `http://localhost:8000` | URL backend |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed origins (comma-separated) |
| `IP_HASH_SECRET` | `change-me-in-production` | Secret untuk hash IP (wajib ganti di production) |
| `RATE_LIMIT_ANALYZE` | `10` | Max analyze request per window |
| `RATE_LIMIT_ANALYZE_WINDOW` | `60` | Window dalam detik |
| `RATE_LIMIT_DOWNLOAD` | `5` | Max download request per window |
| `RATE_LIMIT_DOWNLOAD_WINDOW` | `600` | Window dalam detik |
| `JOB_TTL_SECONDS` | `900` | TTL job dalam detik (15 menit) |
| `EXTRACTION_TIMEOUT` | `120` | Timeout ekstraksi dalam detik |
| `MAX_MEDIA_SIZE_MB` | `500` | Maksimal ukuran media |
| `TEMP_DIR` | `/tmp/social-downloader` | Direktori temporary |
| `TRUSTED_PROXY_IPS` | `` | IP proxy terpercaya (comma-separated) |
| `DATABASE_URL` | `` | PostgreSQL URL (opsional) |
| `REDIS_URL` | `` | Redis URL (opsional) |
| `DISCORD_BOT_TOKEN` | `` | Token bot Discord (opsional) |

---

## API Endpoints

### Health Check
```http
GET /api/v1/health
```

Response:
```json
{
  "status": "ok",
  "service": "Qin Downloader",
  "extractor": "yt-dlp",
  "ffmpeg": true
}
```

### Analyze Media
```http
POST /api/v1/analyze
Content-Type: application/json

{
  "url": "https://www.instagram.com/reel/ABC123/"
}
```

Response:
```json
{
  "job_id": "abc123...",
  "capability": "xyz789...",
  "platform": "instagram",
  "title": "Video title",
  "author": "username",
  "media_count": 1,
  "media": [
    {
      "id": "0",
      "type": "video",
      "thumbnail": "https://...",
      "width": 1080,
      "height": 1920,
      "extension": "mp4",
      "duration": 30.5,
      "formats": [...]
    }
  ],
  "expires_at": "2026-12-23T07:00:00Z"
}
```

### Job Status
```http
GET /api/v1/jobs/{job_id}
```

Response:
```json
{
  "job_id": "abc123...",
  "status": "ready",
  "expires_at": "2026-12-23T07:00:00Z"
}
```

### Download Media
```http
POST /api/v1/download
Content-Type: application/json
X-Job-Capability: xyz789...

{
  "job_id": "abc123...",
  "selections": [
    {"media_id": "0", "format_id": "best"}
  ],
  "download_mode": "individual"
}
```

Response: Binary file stream (video/mp4 atau application/zip).

---

## Arsitektur

```
┌─────────────────┐      ┌─────────────────┐
│   Browser       │      │   Platform CDN  │
│  (localhost)    │      │  (instagram,    │
└────────┬────────┘      │   tiktok, dll)  │
         │               └────────┬────────┘
         │                        │
         ▼                        │
┌─────────────────┐               │
│  Frontend       │               │
│  Next.js :3000  │               │
└────────┬────────┘               │
         │                        │
         │ POST /api/v1/analyze   │
         │ POST /api/v1/download  │
         ▼                        │
┌─────────────────┐               │
│  Backend        │               │
│  FastAPI :8000  │               │
│  ├─ yt-dlp      │───────────────┘
│  ├─ ffmpeg      │  (fetch metadata + stream)
│  └─ JobStore    │
│     (in-memory) │
└─────────────────┘
```

**Alur:**
1. User paste URL → frontend kirim ke `/analyze`.
2. Backend validasi URL, deteksi platform, jalankan yt-dlp.
3. yt-dlp ambil metadata dari platform (tanpa download).
4. Frontend tampilkan thumbnail + info media.
5. User pilih media → frontend kirim ke `/download`.
6. Backend stream media langsung ke browser (tidak disimpan permanen).

---

## Batasan

- **Tidak bisa mengunduh konten privat** — hanya media publik.
- **Tidak melewati login/paywall/DRM** — yt-dlp akan gagal jika diminta login.
- **Platform dapat berubah** — extractor yt-dlp mungkin rusak jika platform update.
- **In-memory job store** — job hilang jika container restart (solusi: aktifkan Redis).
- **Rate limiting sederhana** — per IP, tidak terdistribusi (solusi: aktifkan Redis).

---

## Checklist MVP

- [x] UI tanpa login, URL input, platform indicators
- [x] Deteksi 7 platform: Instagram, Threads, X, Facebook, Reddit, Discord, TikTok
- [x] SSRF blocking (private/loopback/link-local IPs)
- [x] Metadata normalization dari yt-dlp
- [x] Seleksi media dan ZIP response
- [x] Rate limiting per IP
- [x] TTL job dengan opaque capability token
- [x] Dockerfile dan docker-compose
- [ ] Redis-backed rate limit & job coordination
- [ ] PostgreSQL activity log
- [ ] Discord Bot API adapter
- [ ] Integration tests

---

## Troubleshooting

### yt-dlp tidak ditemukan
```bash
# Backend akan error: "yt-dlp is not installed"
# Solusi: install manual atau pastikan uv sync sudah jalan
cd backend
~/.local/bin/uv sync
~/.local/bin/uv run python -c "import yt_dlp; print(yt_dlp.version.__version__)"
```

### ffmpeg tidak tersedia
```bash
# Backend akan return "ffmpeg": false di health check
# Solusi:
brew install ffmpeg        # macOS
sudo apt install ffmpeg    # Ubuntu/Debian
```

### CORS error di frontend
```bash
# Pastikan CORS_ORIGINS di .env backend sesuai dengan URL frontend
CORS_ORIGINS=http://localhost:3000
# Atau untuk production:
CORS_ORIGINS=https://your-domain.com
```

### Container tidak bisa start
```bash
# Cek logs
docker compose logs backend
docker compose logs frontend

# Common issue: port sudah digunakan
lsof -i :8000
lsof -i :3000
```

---

## Lisensi

MIT
