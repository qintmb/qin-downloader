from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class MediaType(StrEnum):
    image = "image"
    video = "video"


class MediaFormat(BaseModel):
    format_id: str
    resolution: str = "original"
    width: int | None = None
    height: int | None = None
    filesize: int | None = None
    extension: str = "bin"
    has_audio: bool = False
    has_video: bool = False


class MediaItem(BaseModel):
    id: str
    type: MediaType
    title: str | None = None
    thumbnail: str | None = None
    width: int | None = None
    height: int | None = None
    extension: str = "bin"
    filesize: int | None = None
    duration: float | None = None
    formats: list[MediaFormat] = Field(default_factory=list)
    source_index: int


class ExtractionResult(BaseModel):
    job_id: str
    platform: str
    post_id: str | None = None
    title: str | None = None
    author: str | None = None
    media_count: int
    media: list[MediaItem]
    status: str
    warnings: list[str] = Field(default_factory=list)
    expires_at: datetime
    capability: str | None = None


class AnalyzeRequest(BaseModel):
    url: HttpUrl


class Selection(BaseModel):
    media_id: str
    format_id: str = "best"


class DownloadRequest(BaseModel):
    job_id: str = Field(min_length=16, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    selections: list[Selection] = Field(min_length=1, max_length=50)
    download_mode: str = Field(default="individual", pattern=r"^(individual|zip)$")


class ErrorBody(BaseModel):
    success: bool = False
    error: dict[str, str]
