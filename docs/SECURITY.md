# Security

URL hanya boleh memakai hostname platform yang diizinkan. Resolver memeriksa alamat hasil DNS dan menolak private, loopback, link-local, serta reserved IP. Header proxy hanya dipercaya bila koneksi langsung berasal dari `TRUSTED_PROXY_IPS`.

Extraction berjalan melalui library yt-dlp tanpa `shell=True`. Job ID opaque memiliki TTL. Media tidak ditulis ke persistent volume oleh compose. Untuk production, set `IP_HASH_SECRET` acak, letakkan TLS reverse proxy di depan API, aktifkan Redis-backed limits, dan jalankan live security tests.
