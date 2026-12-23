import pytest
from fastapi import HTTPException

from app.extractors import detect_platform
from app.security import normalize_url


@pytest.mark.parametrize(("url", "platform"), [
    ("https://www.instagram.com/p/abc/", "instagram"),
    ("https://x.com/user/status/1", "x"),
    ("https://www.reddit.com/r/test/comments/abc/post/", "reddit"),
    ("https://www.facebook.com/watch?v=1", "facebook"),
    ("https://www.threads.net/@user/post/abc", "threads"),
    ("https://cdn.discordapp.com/attachments/a/b/file.mp4", "discord"),
    ("https://www.tiktok.com/@user/video/123", "tiktok"),
])
def test_platform_detection(url, platform):
    assert detect_platform(url) == platform


def test_rejects_unsupported_domain():
    with pytest.raises(HTTPException): normalize_url("https://example.com/file")


def test_rejects_non_http():
    with pytest.raises(HTTPException): normalize_url("file:///etc/passwd")
