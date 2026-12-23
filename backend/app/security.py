import ipaddress
import socket
from urllib.parse import urlparse, urlunparse

from fastapi import HTTPException, Request

ALLOWED_HOSTS = {
    "instagram.com", "www.instagram.com", "threads.net", "www.threads.net",
    "x.com", "www.x.com", "twitter.com", "www.twitter.com", "facebook.com",
    "www.facebook.com", "m.facebook.com", "fb.watch", "reddit.com",
    "www.reddit.com", "old.reddit.com", "redd.it", "v.redd.it", "discord.com",
    "media.discordapp.net", "cdn.discordapp.com", "tiktok.com", "www.tiktok.com", "m.tiktok.com",
}


def normalize_url(value: str) -> str:
    parsed = urlparse(value.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise HTTPException(400, detail={"success": False, "error": {"code": "INVALID_URL", "message": "Masukkan URL HTTP/HTTPS yang valid."}})
    hostname = parsed.hostname.lower().rstrip(".")
    if hostname not in ALLOWED_HOSTS:
        raise HTTPException(400, detail={"success": False, "error": {"code": "UNSUPPORTED_DOMAIN", "message": "Domain ini belum didukung."}})
    try:
        addresses = socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise HTTPException(400, detail={"success": False, "error": {"code": "HOST_UNAVAILABLE", "message": "Host tidak dapat dijangkau."}}) from exc
    for _, _, _, _, sockaddr in addresses:
        address = ipaddress.ip_address(sockaddr[0])
        if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
            raise HTTPException(400, detail={"success": False, "error": {"code": "BLOCKED_HOST", "message": "Alamat tujuan tidak diizinkan."}})
    clean = parsed._replace(netloc=hostname, fragment="")
    return urlunparse(clean)


def client_ip(request: Request, trusted_proxy_ips: str) -> str:
    direct = request.client.host if request.client else "0.0.0.0"
    trusted = {item.strip() for item in trusted_proxy_ips.split(",") if item.strip()}
    if direct in trusted:
        return request.headers.get("x-real-ip", direct).split(",")[0].strip()
    return direct
