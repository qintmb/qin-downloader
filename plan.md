Buat aplikasi Social Downloader berdasarkan spesifikasi lengkap di bawah ini.

# MASTER DEVELOPMENT PROMPT
# SOCIAL DOWNLOADER — MULTI-PLATFORM MEDIA EXTRACTION WEB APP

## 1. ROLE & RESPONSIBILITIES

Act as a Senior Software Architect, Senior Full-Stack Developer, Python Backend Engineer, DevOps Engineer, and Security Engineer.

Your responsibility is to design, implement, test, document, and prepare a production-ready public web application named **Social Downloader**.

Do not just generate code snippets or a technical proposal. Build the actual working application inside the current repository.

Work autonomously through implementation phases. Inspect the existing repository before making changes. Preserve existing working functionality if this is not a new repository.

Do not stop after creating the frontend mockup. The frontend, backend, extraction engines, streaming system, logging, rate limiting, and Docker deployment must work together.

When encountering an unsupported platform feature, implement a graceful fallback and document the limitation instead of pretending it works.

---

# 2. PROJECT OVERVIEW

Build a public web application that allows users to download publicly accessible media from multiple social media platforms.

Supported platforms:

1. Instagram
2. Threads
3. X / Twitter
4. Facebook
5. Reddit
6. Discord

Main user experience:

1. User opens the website.
2. User pastes a social media URL.
3. Application automatically detects the platform.
4. Backend analyzes the URL.
5. Backend extracts available media and metadata.
6. Frontend displays media previews.
7. User selects images, videos, or carousel slides.
8. User selects available video resolution when applicable.
9. User downloads individual media or multiple media as a ZIP archive.
10. Media is streamed to the user's browser.
11. No permanent media files are stored on the server.

## Core principles

- Public access.
- No user registration.
- No user login.
- No mandatory account.
- No permanent media storage.
- No cloud storage for downloaded media.
- No media library.
- No unnecessary database.
- Temporary processing only.
- IP-based rate limiting.
- Activity logging for security and operational monitoring.
- Mobile-first responsive design.
- Modular extraction engine.
- Easy deployment through Docker and Coolify.

Do not introduce subscriptions, payment gateways, user accounts, or authentication unless explicitly requested.

---

# 3. TECHNOLOGY STACK

Use the following stack.

## Frontend

- Next.js (latest stable compatible version)
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- Lucide icons

Frontend requirements:

- Modern responsive interface.
- Mobile-first.
- Accessible components.
- Good loading states.
- Clear error messages.
- No unnecessary animations.
- Fast initial page load.
- Proper component separation.

## Backend

- Python 3.12+
- FastAPI
- Pydantic
- Uvicorn
- HTTPX
- Structured logging

## Extraction engines

Primary:
- yt-dlp

Secondary:
- gallery-dl

Media processing:
- FFmpeg

Platform-specific integrations:
- Official Discord Bot API where authorized access to Discord attachments is required.
- Platform-specific adapters when generic extractors are insufficient.

Do not implement a separate downloader from scratch for every platform if existing extraction engines already provide the functionality.

## Infrastructure

- Docker
- Docker Compose
- Nginx or compatible reverse proxy
- Redis
- PostgreSQL

Use Redis for:
- Rate limiting.
- Temporary job coordination.
- Concurrent download limits.
- Job status and expiration.

Use PostgreSQL only for:
- Download activity logs.
- Operational statistics.
- Error tracking metadata.

Do not store media files or user accounts in PostgreSQL.

---

# 4. APPLICATION ARCHITECTURE

Implement this architecture:

Browser
  |
  v
Next.js Frontend
  |
  v
Reverse Proxy / HTTPS
  |
  v
FastAPI Backend
  |
  +---- IP Rate Limiter (Redis)
  |
  +---- URL Validator
  |
  +---- Platform Detector
  |
  +---- Extraction Manager
          |
          +---- yt-dlp
          |
          +---- gallery-dl
          |
          +---- Discord API Adapter
  |
  +---- Media Normalizer
  |
  +---- Media Streaming Service
  |
  +---- Temporary Processing
  |
  +---- Activity Logger (PostgreSQL)

Media output:
Backend -> HTTP Streaming -> User Browser

Temporary media:
Temporary directory -> Processing -> Streaming -> Cleanup

Important architectural rules:

1. Frontend must never directly execute extraction engines.
2. Extraction must happen on the backend.
3. Do not expose internal server filesystem paths.
4. Do not expose unrestricted source media URLs to the frontend when avoidable.
5. Use opaque temporary job identifiers.
6. Temporary jobs must expire automatically.
7. Use isolated working directories per job.
8. Limit concurrent extraction processes.
9. Do not execute arbitrary shell commands from user-provided input.

---

# 5. SUPPORTED PLATFORM ADAPTERS

Create an adapter-based extraction architecture.

Suggested interface:

BaseExtractor:
- detect(url)
- analyze(url)
- get_metadata(url)
- get_media_items(url)
- get_available_formats(media)
- download(media, options)

Implement:

1. InstagramExtractor
2. ThreadsExtractor
3. TwitterExtractor
4. FacebookExtractor
5. RedditExtractor
6. DiscordExtractor

Each adapter must declare:
- Supported URL patterns.
- Supported media types.
- Supported extraction engine.
- Authentication requirements.
- Known limitations.
- Supported download methods.

## Instagram

Required:
- Single image posts.
- Single video posts.
- Reels.
- Carousel posts.
- Multiple images.
- Multiple videos.
- Mixed image/video carousel.
- Available video formats.
- Original image quality when available.

Carousel requirements:
- Detect all slides.
- Extract each slide separately.
- Display individual thumbnails.
- Allow selecting one slide.
- Allow selecting multiple slides.
- Allow selecting all slides.
- Support image and video mixed carousels.
- Download selected items.
- Download all as ZIP.

## Threads

Required:
- Public post URL detection.
- Image extraction when available.
- Video extraction when available.
- Multiple media handling when supported.
- Graceful fallback for unsupported posts.

## X / Twitter

Required:
- Single image.
- Multiple images.
- Video.
- Available video resolutions.
- Original image where available.
- Multiple media handling.

## Facebook

Required:
- Public video.
- Public post media.
- Reels where supported.
- Available image media.
- Available video formats.
- Graceful handling of login-required content.

## Reddit

Required:
- Reddit video.
- DASH video/audio merging.
- Image posts.
- Gallery posts.
- Multiple gallery images.
- Available video quality.

## Discord

Required:
- Publicly accessible attachment URLs where supported.
- Discord Bot API integration for authorized server/channel attachments.
- Image attachments.
- Video attachments.
- Multiple attachments.

Never request Discord user tokens or use self-bots.
Do not access private channels without appropriate bot permissions.

IMPORTANT:

Do not promise that every URL is downloadable.

Platform extraction support can change. When extraction is unavailable, return a clear, platform-specific error explaining the limitation.

Do not bypass DRM, paywalls, private access controls, or authentication restrictions.

---

# 6. URL DETECTION & VALIDATION

Create a centralized URL detection service.

Supported domains:

Instagram:
- instagram.com
- www.instagram.com

Threads:
- threads.net
- www.threads.net

X:
- x.com
- www.x.com
- twitter.com
- www.twitter.com

Facebook:
- facebook.com
- www.facebook.com
- fb.watch
- m.facebook.com

Reddit:
- reddit.com
- www.reddit.com
- old.reddit.com
- redd.it
- v.redd.it

Discord:
- discord.com
- media.discordapp.net
- cdn.discordapp.com

Requirements:

- Normalize URLs.
- Validate scheme.
- Validate hostname.
- Reject unsupported domains.
- Reject malformed URLs.
- Handle supported short URLs carefully.
- Prevent arbitrary URL fetching.
- Prevent localhost access.
- Prevent private IP access.
- Prevent internal network access.
- Protect against DNS rebinding.
- Validate redirect destinations.
- Restrict outbound connections to approved platform hosts and necessary CDN hosts.
- Never allow users to specify arbitrary local file paths.

The backend must never become an unrestricted URL proxy.

---

# 7. MEDIA METADATA NORMALIZATION

All extractors must return a consistent internal response.

Create a Pydantic schema similar to:

MediaItem:
- id: string
- type: image | video
- title: optional string
- thumbnail: optional string
- width: optional integer
- height: optional integer
- extension: string
- filesize: optional integer
- duration: optional float
- formats: optional list
- source_index: integer

MediaFormat:
- format_id: string
- resolution: string
- width: optional integer
- height: optional integer
- filesize: optional integer
- extension: string
- has_audio: boolean
- has_video: boolean

ExtractionResult:
- job_id: string
- platform: string
- post_id: optional string
- title: optional string
- author: optional string
- media_count: integer
- media: list of MediaItem
- status: success | partial | failed
- warnings: list

Normalize metadata from yt-dlp and gallery-dl into these schemas.

Never make assumptions that every platform returns the same metadata structure.

Handle missing thumbnails, missing dimensions, unknown file sizes, and incomplete metadata.

---

# 8. VIDEO RESOLUTION SELECTION

Read actual available formats from yt-dlp.

Never invent available resolutions.

Requirements:

- Show available resolutions only.
- Show video dimensions.
- Show estimated file size when available.
- Prefer MP4 when compatible.
- Preserve original quality whenever possible.
- Support separate video/audio streams.
- Merge video and audio using FFmpeg when required.
- Offer best available quality.
- Offer lower resolutions when available.
- Handle unavailable formats gracefully.

Example selection:

- Best available
- 2160p / 4K, if available
- 1440p, if available
- 1080p, if available
- 720p, if available
- 480p, if available

Do not transcode unnecessarily.

Do not upscale low-resolution source media.

For images:
- Prefer original image.
- Preserve original dimensions.
- Avoid unnecessary compression.
- Avoid unnecessary format conversion.

---

# 9. DOWNLOAD SYSTEM

Implement two download strategies.

## Strategy A: Direct streaming

Use direct streaming when the media source supports it.

Requirements:
- Stream data to the browser.
- Avoid permanent disk writes.
- Use HTTP streaming responses.
- Set correct Content-Type.
- Set Content-Disposition attachment.
- Set a safe filename.
- Handle client disconnect.
- Cancel unnecessary background work.
- Handle network errors.

Use yt-dlp stdout or another supported streaming mechanism when appropriate.

Do not assume every extractor can stream safely or reliably.

## Strategy B: Temporary processing

Use temporary files only when required:

- FFmpeg audio/video merging.
- ZIP archive creation.
- Gallery downloads.
- Media processing requiring seekable files.

Directory:

/tmp/social-downloader/{job_id}/

Rules:
- Unique directory per job.
- Restrictive file permissions.
- Maximum temporary disk usage.
- Automatic expiration.
- Cleanup on successful response.
- Cleanup on failed response.
- Cleanup on client disconnect.
- Startup cleanup of abandoned jobs.
- Periodic cleanup as a fallback.
- Never serve arbitrary filesystem paths.

ZIP requirements:
- ZIP multiple images.
- ZIP multiple videos.
- ZIP mixed media.
- Use ordered filenames.
- Avoid filename collisions.
- Preserve sensible file extensions.
- Stream ZIP output where practical.

Example filenames:

instagram_ABC123_01.jpg
instagram_ABC123_02.jpg
instagram_ABC123_03.mp4

The browser should receive an attachment response.

The server must not retain downloaded media after processing.

---

# 10. FRONTEND USER EXPERIENCE

Create a polished, modern social media downloader interface.

Design direction:

- Minimal.
- Modern.
- Professional.
- Fast.
- Mobile-first.
- Clean typography.
- Light/dark mode support.
- Neutral background.
- Clear visual hierarchy.
- Use platform colors only as subtle accents.
- Avoid excessive gradients.
- Avoid excessive animations.

Suggested page structure:

## Header

- App logo/name.
- Navigation: Home, About, Supported Platforms.
- Theme toggle.
- No login button.
- No user profile.

## Hero section

Headline:

"Download Media From Your Favorite Platforms"

Description:

"Save publicly accessible videos and images from Instagram, Threads, X, Facebook, Reddit, and Discord."

URL input:
- Large input.
- Paste button.
- Clear button.
- Analyze button.
- Clipboard support.
- URL validation.
- Automatic platform detection.

## Platform indicators

Show:
- Instagram
- Threads
- X
- Facebook
- Reddit
- Discord

## Extraction loading state

Show:
- Detecting platform.
- Analyzing media.
- Fetching metadata.
- Preparing preview.

Do not show fake progress percentages.

Use actual processing status.

## Result interface

Display:
- Platform.
- Post title.
- Author if available.
- Media count.
- Thumbnail.
- Media type.
- Dimensions.
- Duration.
- Available formats.

## Media selection

For multiple media:
- Grid layout.
- Thumbnail previews.
- Individual selection.
- Select all.
- Deselect all.
- Selected counter.
- Image/video type indicator.

For Instagram carousel:
- Show slide numbering.
- Show all available slides.
- Allow individual slide download.
- Allow multiple slide download.
- Allow download all as ZIP.

## Resolution selector

Show available video qualities.

Display:
- Resolution.
- Format.
- Estimated size.
- Best available quality indicator.

## Download actions

- Download selected.
- Download all.
- Download as ZIP.
- Download individual item.

## Error states

Provide clear messages for:
- Unsupported URL.
- Invalid URL.
- Unsupported platform content.
- Private content.
- Login required.
- Rate limit reached.
- Media unavailable.
- Extraction timeout.
- Network failure.
- Server busy.
- Download interrupted.

Avoid exposing stack traces or sensitive backend details.

---

# 11. API DESIGN

Implement REST endpoints.

## POST /api/v1/analyze

Input:

{
  "url": "https://www.instagram.com/p/example/"
}

Response:

{
  "success": true,
  "job_id": "opaque-job-id",
  "platform": "instagram",
  "media_count": 3,
  "media": [],
  "expires_at": "ISO-8601"
}

This endpoint extracts metadata only. It must not automatically download the media.

## GET /api/v1/jobs/{job_id}

Returns:
- Job status.
- Processing stage.
- Expiration.
- Safe error details.

## POST /api/v1/download

Input:

{
  "job_id": "opaque-job-id",
  "selections": [
    {
      "media_id": "1",
      "format_id": "best"
    }
  ],
  "download_mode": "individual"
}

Supported modes:
- individual
- zip

For single media, return an attachment response.

For ZIP, return an archive attachment.

Validate job ownership using a secure short-lived job capability token or equivalent mechanism.

## GET /api/v1/health

Returns:
- API status.
- Redis status.
- PostgreSQL status.
- Extractor availability.
- FFmpeg availability.

Do not expose internal configuration or secrets.

## Error response

Use a consistent structure:

{
  "success": false,
  "error": {
    "code": "RATE_LIMITED",
    "message": "Too many requests. Please try again later."
  }
}

Use proper HTTP status codes.

---

# 12. RATE LIMITING & IP TRACKING

This application is public and does not require authentication.

IP-based rate limiting is mandatory.

Use Redis.

Suggested initial limits:

Analyze:
- 10 requests per minute per IP.

Download:
- 5 requests per 10 minutes per IP.

Concurrent jobs:
- 2 per IP.

Global concurrent extraction:
- 10 jobs initially.

Maximum media file size:
- 500 MB initially.

Maximum extraction duration:
- 120 seconds initially.

Make these configurable through environment variables.

Example:

RATE_LIMIT_ANALYZE=10
RATE_LIMIT_ANALYZE_WINDOW=60

RATE_LIMIT_DOWNLOAD=5
RATE_LIMIT_DOWNLOAD_WINDOW=600

MAX_CONCURRENT_PER_IP=2
MAX_GLOBAL_CONCURRENT=10

MAX_MEDIA_SIZE_MB=500
EXTRACTION_TIMEOUT=120

Do not hardcode these values throughout the application.

## IP detection

Only trust reverse proxy headers from explicitly trusted proxy addresses.

Do not blindly trust X-Forwarded-For supplied by arbitrary clients.

Handle:
- X-Forwarded-For.
- X-Real-IP.
- Direct connection IP.

## IP privacy

Do not store raw IP addresses in PostgreSQL.

Use HMAC-SHA256 with a server-side secret to generate a stable IP hash.

Example:

ip_hash = HMAC_SHA256(IP_HASH_SECRET, client_ip)

Use the hashed identity for activity logging.

Do not expose IP hashes publicly.

Do not store passwords, authentication tokens, or session cookies in logs.

---

# 13. DATABASE DESIGN

PostgreSQL is used only for activity logs and operational statistics.

Create:

download_logs

Fields:
- id: BIGSERIAL PRIMARY KEY
- ip_hash: VARCHAR(64)
- platform: VARCHAR(30)
- source_url: TEXT
- action: VARCHAR(20)
- media_type: VARCHAR(20)
- status: VARCHAR(20)
- duration_ms: INTEGER
- error_code: VARCHAR(50), nullable
- created_at: TIMESTAMPTZ

Add indexes:
- created_at
- ip_hash
- platform
- status

Normalize URLs before storing.

Remove sensitive query parameters, access tokens, signatures, and session data.

If a URL contains credentials or sensitive query strings, redact them before logging.

Retention:
- 30 days initially.
- Automated scheduled cleanup.
- Configurable retention period.

Create database migrations.

Do not create user tables.

Do not create permanent media tables.

Do not store download file contents in PostgreSQL.

---

# 14. SECURITY REQUIREMENTS

Security is mandatory because the application is publicly accessible.

Implement:

1. SSRF prevention.
2. Strict hostname validation.
3. DNS resolution validation.
4. Private IP blocking.
5. Localhost blocking.
6. Redirect validation.
7. DNS rebinding mitigation.
8. Shell command injection prevention.
9. Path traversal prevention.
10. Temporary directory isolation.
11. File size limits.
12. Extraction timeout.
13. Process termination on timeout.
14. Per-IP concurrency limits.
15. Global concurrency limits.
16. Rate limiting.
17. Safe filename generation.
18. MIME type validation.
19. Request body size limits.
20. Secure response headers.
21. CORS restrictions.
22. No exposed internal errors.
23. No secrets in source code.
24. No unnecessary privileged containers.

Use subprocess with argument arrays, not shell=True.

Run extraction workers as non-root users.

Restrict container capabilities.

Use read-only root filesystems where practical.

Never let user-supplied URLs access:
- 127.0.0.0/8
- 10.0.0.0/8
- 172.16.0.0/12
- 192.168.0.0/16
- 169.254.0.0/16
- IPv6 loopback
- IPv6 link-local
- IPv6 unique local addresses
- Cloud metadata endpoints
- Internal service networks

Validate every resolved address and redirect target.

Do not use the user's URL as a direct arbitrary proxy target.

---

# 15. REDIS JOB MANAGEMENT

Implement job states:

- pending
- analyzing
- ready
- downloading
- processing
- completed
- failed
- expired
- cancelled

Each job must have:
- Unique opaque ID.
- Creation timestamp.
- Expiration timestamp.
- Platform.
- Status.
- Safe metadata.
- Temporary directory reference.
- Ownership capability.

Use Redis TTL for job metadata.

Initial job expiration:
15 minutes.

Implement:
- Job cleanup.
- Failed job cleanup.
- Stale job recovery.
- Concurrent worker limits.
- Timeout handling.

Do not store media bytes in Redis.

Do not use Redis as permanent storage.

---

# 16. DOCKER & DEPLOYMENT

Create production-ready Docker configurations.

Expected services:

1. frontend
2. backend
3. worker
4. redis
5. postgres

Use separate containers for API and worker where practical.

Install:
- Python dependencies.
- yt-dlp.
- gallery-dl.
- FFmpeg.

Pin compatible dependency versions.

Use Docker health checks.

Use restart policies.

Use persistent volumes only for:
- PostgreSQL data.
- Redis data if required.

Temporary media must be stored in ephemeral storage.

Use tmpfs where practical, with suitable size limits.

Do not mount temporary media directories to permanent host storage.

Provide:
- Dockerfile for frontend.
- Dockerfile for backend/worker.
- docker-compose.yml.
- .dockerignore.
- .env.example.
- Health checks.
- Production configuration.
- Coolify deployment instructions.

Use environment variables for all secrets and configurable values.

Do not hardcode secrets.

The application should support deployment through a Coolify Docker Compose project.

Provide instructions for domain configuration, HTTPS, ports, and reverse proxy.

---

# 17. ENVIRONMENT VARIABLES

Create a comprehensive .env.example.

Include:

APP_ENV=production
APP_NAME=Social Downloader

FRONTEND_URL=
BACKEND_URL=

DATABASE_URL=

REDIS_URL=

IP_HASH_SECRET=

RATE_LIMIT_ANALYZE=10
RATE_LIMIT_ANALYZE_WINDOW=60

RATE_LIMIT_DOWNLOAD=5
RATE_LIMIT_DOWNLOAD_WINDOW=600

MAX_CONCURRENT_PER_IP=2
MAX_GLOBAL_CONCURRENT=10

MAX_MEDIA_SIZE_MB=500
EXTRACTION_TIMEOUT=120

JOB_TTL_SECONDS=900
LOG_RETENTION_DAYS=30

TEMP_DIR=/tmp/social-downloader
TEMP_STORAGE_LIMIT_MB=4096

CORS_ORIGINS=

TRUSTED_PROXY_IPS=

DISCORD_BOT_TOKEN=

Discord credentials must remain optional and must never be required for other platforms.

Never commit .env files.

---

# 18. OBSERVABILITY & MONITORING

Implement structured logging.

Log:
- Request ID.
- Platform.
- Extraction duration.
- Download duration.
- Job status.
- Error code.
- Media type.
- File size where available.
- IP hash.

Never log:
- Raw IP.
- Access tokens.
- Cookies.
- Authentication credentials.
- Sensitive URL query parameters.
- Media contents.

Add health monitoring.

Track:
- Total analyses.
- Successful analyses.
- Failed analyses.
- Download requests.
- Platform distribution.
- Rate-limited requests.
- Active jobs.
- Average extraction duration.
- Temporary storage usage.

These statistics may later be used to create an admin dashboard, but do not add an admin login system in the initial MVP.

---

# 19. TESTING

Create automated tests.

## URL detection tests

Test all supported platforms.

Test:
- Valid URLs.
- Invalid URLs.
- Short URLs.
- Unsupported domains.
- Malformed URLs.
- Dangerous URLs.
- Localhost.
- Private IP.
- Redirect attacks.

## Extraction tests

Use controlled fixtures and authorized public test URLs where possible.

Test:
- Image post.
- Video post.
- Carousel.
- Multiple images.
- Mixed media.
- Missing metadata.
- Unsupported content.
- Login-required content.

Do not make the automated test suite depend entirely on live social media services.

Use mocked extractor responses for deterministic tests.

## Download tests

Test:
- Single image.
- Single video.
- Multiple files.
- ZIP.
- Format selection.
- Streaming response.
- Client disconnect.
- Temporary cleanup.

## Security tests

Test:
- Rate limiting.
- SSRF.
- Path traversal.
- Invalid job IDs.
- Expired jobs.
- Oversized downloads.
- Command injection attempts.
- Unauthorized job access.
- Trusted proxy behavior.

## Integration tests

Verify:
- Frontend communicates with backend.
- Redis is operational.
- PostgreSQL logs work.
- Worker processes jobs.
- Docker services start correctly.
- Temporary files are removed.

---

# 20. PROJECT STRUCTURE

Use a clean monorepo structure:

social-downloader/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   ├── types/
│   └── public/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── models/
│   │   ├── services/
│   │   ├── extractors/
│   │   ├── workers/
│   │   ├── storage/
│   │   └── utils/
│   │
│   ├── tests/
│   └── requirements.txt
│
├── infrastructure/
│   ├── docker/
│   └── nginx/
│
├── scripts/
│   ├── cleanup.py
│   └── maintenance.py
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── SECURITY.md
│   ├── DEPLOYMENT.md
│   └── TROUBLESHOOTING.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md

You may adjust this structure if there is a clear architectural reason.

---

# 21. DEVELOPMENT WORKFLOW

Follow these implementation phases.

## PHASE 0 — Repository Inspection

Before coding:
- Inspect existing files.
- Check package managers.
- Check installed dependencies.
- Check current architecture.
- Identify existing code that can be reused.
- Create an implementation plan.

Do not overwrite working code unnecessarily.

## PHASE 1 — Project Foundation

Implement:
- Frontend setup.
- Backend setup.
- Docker configuration.
- Redis connection.
- PostgreSQL connection.
- Environment configuration.
- Health endpoints.

Verify all services start.

## PHASE 2 — Extraction Core

Implement:
- URL validator.
- Platform detector.
- Base extractor interface.
- yt-dlp integration.
- gallery-dl integration.
- Metadata normalization.
- Extraction result schema.

Test each engine independently.

## PHASE 3 — Frontend

Implement:
- Landing page.
- URL input.
- Paste clipboard.
- Platform indicators.
- Loading states.
- Error states.
- Media previews.
- Selection controls.
- Resolution picker.

Connect to real backend endpoints.

Do not use fake static data in production UI.

## PHASE 4 — Download Engine

Implement:
- Direct streaming.
- Temporary file processing.
- FFmpeg merging.
- ZIP generation.
- Download response.
- File cleanup.
- Client disconnect handling.

## PHASE 5 — Platform Support

Integrate and test all six platforms.

Prioritize:
1. Instagram
2. X
3. Reddit
4. Facebook
5. Threads
6. Discord

Implement graceful degradation for unsupported content.

Do not claim a platform is fully supported unless actual integration tests demonstrate it.

## PHASE 6 — Rate Limiting & Security

Implement:
- IP detection.
- Trusted proxy handling.
- Redis rate limiting.
- HMAC IP hashing.
- Activity logging.
- SSRF prevention.
- Resource limits.
- Temporary storage protection.

## PHASE 7 — Production Readiness

Implement:
- Docker health checks.
- Database migrations.
- Cleanup tasks.
- Structured logs.
- Monitoring.
- Automated tests.
- Deployment documentation.
- Coolify deployment configuration.

## PHASE 8 — Final Verification

Run:
- Frontend build.
- TypeScript checks.
- Python linting.
- Python type checks where practical.
- Backend tests.
- Frontend tests.
- Integration tests.
- Docker Compose validation.

Fix all critical errors.

Do not mark tasks completed when they have not been tested.

---

# 22. CODING STANDARDS

Use:
- TypeScript strict mode.
- Python type hints.
- Pydantic validation.
- Modular services.
- Dependency injection where useful.
- Clear exception handling.
- Structured logging.
- Consistent naming.
- Small reusable components.
- Centralized configuration.

Avoid:
- Monolithic files.
- Duplicated extraction logic.
- Hardcoded credentials.
- Shell command injection.
- Arbitrary URL proxying.
- Fake metadata.
- Fake download progress.
- Unnecessary dependencies.
- Permanent media storage.
- Overengineering.

Keep frontend and backend contracts synchronized.

---

# 23. IMPORTANT ACCEPTANCE CRITERIA

The project is considered complete only when:

1. User can open the website without login.
2. User can paste a supported social media URL.
3. Platform detection works.
4. Backend analyzes the URL.
5. Available media are displayed.
6. Image previews work.
7. Video previews work where supported.
8. Instagram carousel slides can be selected individually.
9. Multiple carousel slides can be selected.
10. Download all as ZIP works.
11. Available video resolutions are displayed accurately.
12. Video/audio merging works when required.
13. Single media download works.
14. Multiple media download works.
15. Media is delivered to the browser.
16. No permanent media files are stored.
17. Temporary files are cleaned automatically.
18. IP-based rate limiting works.
19. Activity logs work.
20. SSRF protections are tested.
21. All containers start correctly.
22. Deployment documentation is complete.
23. Frontend production build succeeds.
24. Backend automated tests pass.

Create a checklist in README.md and mark each criterion only after verification.

---

# 24. FINAL INSTRUCTIONS TO CODEX

Start by inspecting the current repository.

Then create a concise implementation plan and immediately begin implementation.

Do not stop at planning.

Do not ask for confirmation after every phase.

Make sensible technical decisions independently.

If an implementation choice is uncertain, choose the simplest secure and maintainable solution.

If an external platform changes its extraction behavior, isolate the issue inside its adapter and document it.

Prioritize a functional end-to-end MVP before adding optional features.

Do not sacrifice security for convenience.

Do not claim successful integration without testing.

At the end, provide:

1. Summary of implemented features.
2. Final project structure.
3. Technology and dependency list.
4. Environment variables required.
5. Commands to run locally.
6. Docker deployment instructions.
7. Coolify deployment instructions.
8. Test results.
9. Known platform limitations.
10. Remaining tasks.

**Your goal is to deliver a working, secure, modular, production-ready Social Downloader — not just a demo or a UI prototype.**

Note :
minimalis UI/UX
name project : qin-downloader