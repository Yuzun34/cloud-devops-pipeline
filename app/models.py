"""Pydantic schemas and data models for the Cloud DevOps Pipeline API."""

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ServiceStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Production Release v1.2"])
    description: Optional[str] = Field(
        default=None,
        max_length=500,
        examples=["Automated deployment via GitHub Actions to Cloud Run"],
    )
    environment: str = Field(
        default="production",
        examples=["production", "staging", "development"],
    )
    priority: int = Field(default=1, ge=1, le=5, examples=[1])


class ItemResponse(ItemCreate):
    id: int = Field(..., examples=[1])
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class HealthResponse(BaseModel):
    status: ServiceStatus = Field(default=ServiceStatus.HEALTHY)
    version: str = Field(..., examples=["1.0.0"])
    environment: str = Field(..., examples=["production"])
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    uptime_seconds: float = Field(..., examples=[124.5])


class CloudRunInfoResponse(BaseModel):
    service: str
    revision: str
    configuration: str
    region: str
    environment: str
    version: str
