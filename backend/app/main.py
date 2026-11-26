"""Minimal API foundation. No external services are called."""

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(title=os.getenv("APP_NAME", "AI Security & Trust Platform"))


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report process health; dependency readiness is outside Phase 0."""
    return HealthResponse()
