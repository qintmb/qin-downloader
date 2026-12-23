import secrets
import time
from dataclasses import dataclass

from .schemas import ExtractionResult


@dataclass
class Job:
    result: ExtractionResult
    url: str
    capability: str
    created: float


class JobStore:
    def __init__(self, ttl: int):
        self.ttl = ttl
        self._jobs: dict[str, Job] = {}

    def create(self, url: str) -> tuple[str, str, float]:
        job_id = secrets.token_urlsafe(24)
        capability = secrets.token_urlsafe(24)
        expires = time.time() + self.ttl
        self._jobs[job_id] = Job(result=None, url=url, capability=capability, created=time.time())
        return job_id, capability, expires

    def set_result(self, job_id: str, result: ExtractionResult) -> None:
        if job_id in self._jobs: self._jobs[job_id].result = result

    def get(self, job_id: str, capability: str | None = None) -> Job | None:
        job = self._jobs.get(job_id)
        if not job or time.time() - job.created > self.ttl:
            self._jobs.pop(job_id, None)
            return None
        if capability is not None and not secrets.compare_digest(job.capability, capability): return None
        return job

    def cleanup(self) -> None:
        for job_id in list(self._jobs): self.get(job_id)
