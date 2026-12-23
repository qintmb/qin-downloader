# Deployment

Coolify: buat resource Docker Compose dari repository ini, isi `.env` dari `.env.example`, expose frontend port 3000, backend port 8000 hanya internal bila reverse proxy tersedia. Set `NEXT_PUBLIC_API_URL` ke URL API publik dan `CORS_ORIGINS` ke URL frontend.

Production wajib memakai secret acak untuk `IP_HASH_SECRET`, password PostgreSQL non-default, HTTPS, Redis persistence sesuai kebutuhan, dan observability eksternal.
