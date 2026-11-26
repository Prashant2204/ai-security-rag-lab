"""Small validated records shared by the CLI and PDF worker."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MIB = 1024 * 1024


@dataclass(frozen=True)
class PublicationResult:
    """Returned only after the pointer replacement has committed a complete run."""

    run: Path
    durability: Literal["confirmed", "uncertain"]


class ExtractionError(Exception):
    """A safe error code, never a parser message or document excerpt."""

    def __init__(self, code: str, page: int | None = None):
        self.code = code
        self.page = page
        super().__init__(code)


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    file_bytes: int = Field(default=25 * MIB, gt=0, le=25 * MIB)
    pages: int = Field(default=200, gt=0, le=200)
    output_bytes: int = Field(default=16 * MIB, gt=0, le=16 * MIB)
    page_characters: int = Field(default=500_000, gt=0, le=500_000)
    stream_bytes: int = Field(default=8 * MIB, gt=0, le=8 * MIB)
    wall_seconds: float = Field(default=60, gt=0, le=60)
    cpu_seconds: int = Field(default=60, gt=0, le=60)
    memory_bytes: int = Field(default=512 * MIB, gt=0, le=512 * MIB)


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=64)
    version: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
    title: str = Field(min_length=1, max_length=512)
    canonical_url: str = Field(max_length=2048)
    language: str = Field(max_length=16)
    publication_date: str | None
    attribution_project: str = Field(max_length=512)
    publisher: str = Field(default="", max_length=512)
    copyright_notice: str | None = Field(default=None, max_length=1024)
    license: dict
    redistribution: str = Field(max_length=128)
    input_relative_path: str = Field(max_length=1024)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    page_count: int = Field(gt=0, le=200)

    @field_validator("version")
    @classmethod
    def safe_version(cls, value: str) -> str:
        if ".." in value:
            raise ValueError("Unsafe version")
        return value

    @field_validator("input_relative_path")
    @classmethod
    def safe_relative_path(cls, value: str) -> str:
        path = Path(value)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".pdf":
            raise ValueError("Expected a relative PDF path")
        return value

    @field_validator("canonical_url")
    @classmethod
    def public_url(cls, value: str) -> str:
        url = urlsplit(value)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("Expected a credential-free HTTPS URL")
        return value


class PageRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    version: str
    document_sha256: str
    pdf_page_number: int = Field(gt=0)
    page_label: str | None = None
    original_text: str
    text: str
    status: Literal["ok", "no_text"]
    warnings: dict[str, int]


class ChunkConfig(BaseModel):
    """Character budgets; these are not embedding-token limits."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    algorithm: Literal["hybrid-v1"] = "hybrid-v1"
    max_characters: int = Field(default=1600, ge=256, le=1600)
    overlap_characters: int = Field(default=200, ge=0, le=200)


class PageSpan(BaseModel):
    """Half-open Python character offsets into PageRecord.text, not PDF bytes."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    pdf_page_number: int = Field(gt=0)
    start: int = Field(ge=0)
    end: int = Field(gt=0)

    @model_validator(mode="after")
    def nonempty_range(self):
        if self.end <= self.start:
            raise ValueError("Expected a nonempty source span")
        return self


class ChunkSpan(PageSpan):
    body_start: int = Field(ge=0)
    body_end: int = Field(gt=0)

    @model_validator(mode="after")
    def matching_lengths(self):
        if self.body_end - self.body_start != self.end - self.start:
            raise ValueError("Source and body span lengths must match")
        return self


class HeadingContext(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str
    source_spans: list[PageSpan]


class ChunkRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: str = Field(pattern=r"^[0-9a-f]{64}$")
    source: Source
    extraction_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    config: ChunkConfig
    text: str
    body: str
    headings: list[HeadingContext]
    risk_id: str | None
    control_ids: list[str]
    source_spans: list[ChunkSpan]
    pdf_pages: list[int]
    page_labels: dict[int, str | None]
    page_warnings: dict[int, dict[str, int]]
    source_warnings: dict[str, int]
