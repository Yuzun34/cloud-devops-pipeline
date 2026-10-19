"""FastAPI application for the Cloud Deployment Pipeline project."""

import os
import time
from datetime import datetime, timezone
from typing import Dict, List

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.models import (
    CloudRunInfoResponse,
    HealthResponse,
    ItemCreate,
    ItemResponse,
    ServiceStatus,
)

START_TIME = time.time()

app = FastAPI(
    title="Cloud DevOps Pipeline API",
    description=(
        "Production-ready Python FastAPI service containerized with Docker, "
        "tested and deployed via GitHub Actions to Google Cloud Run, "
        "and provisioned with Terraform (IaC)."
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store pre-populated with sample deployment items
_ITEMS_DB: Dict[int, ItemResponse] = {
    1: ItemResponse(
        id=1,
        name="Initial Cloud Run Deployment",
        description="First automated container release via GitHub Actions CI/CD pipeline",
        environment="production",
        priority=1,
        created_at=datetime.now(timezone.utc),
    ),
    2: ItemResponse(
        id=2,
        name="Terraform Infrastructure Sync",
        description="Provisioned Artifact Registry, IAM roles, and Cloud Run v2 service",
        environment="production",
        priority=2,
        created_at=datetime.now(timezone.utc),
    ),
}
_NEXT_ID = 3


@app.get("/", tags=["Root"])
def root() -> dict:
    """Root endpoint returning API overview and navigation links."""
    return {
        "service": "cloud-devops-pipeline",
        "message": "Welcome to the Cloud DevOps Pipeline API!",
        "version": __version__,
        "docs": "/docs",
        "health": "/health",
        "cloud_run_info": "/api/v1/info",
        "items_endpoint": "/api/v1/items",
    }


@app.get("/health", response_model=HealthResponse, tags=["Monitoring"])
def health_check() -> HealthResponse:
    """Health check endpoint used by Docker HEALTHCHECK and Cloud Run probes."""
    uptime = round(time.time() - START_TIME, 2)
    env = os.getenv("APP_ENV", "production")
    return HealthResponse(
        status=ServiceStatus.HEALTHY,
        version=__version__,
        environment=env,
        timestamp=datetime.now(timezone.utc),
        uptime_seconds=uptime,
    )


@app.get("/api/v1/info", response_model=CloudRunInfoResponse, tags=["Monitoring"])
def cloud_run_info() -> CloudRunInfoResponse:
    """Returns Google Cloud Run runtime metadata injected via environment variables."""
    return CloudRunInfoResponse(
        service=os.getenv("K_SERVICE", "local-dev-service"),
        revision=os.getenv("K_REVISION", "local-revision-001"),
        configuration=os.getenv("K_CONFIGURATION", "local-config"),
        region=os.getenv("GCP_REGION", "europe-west1"),
        environment=os.getenv("APP_ENV", "development"),
        version=__version__,
    )


@app.get("/api/v1/items", response_model=List[ItemResponse], tags=["Items"])
def list_items() -> List[ItemResponse]:
    """List all tracked deployment items."""
    return list(_ITEMS_DB.values())


@app.get("/api/v1/items/{item_id}", response_model=ItemResponse, tags=["Items"])
def get_item(item_id: int) -> ItemResponse:
    """Retrieve a single deployment item by its ID."""
    if item_id not in _ITEMS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found",
        )
    return _ITEMS_DB[item_id]


@app.post(
    "/api/v1/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Items"],
)
def create_item(payload: ItemCreate) -> ItemResponse:
    """Create a new deployment item."""
    global _NEXT_ID
    new_item = ItemResponse(
        id=_NEXT_ID,
        name=payload.name,
        description=payload.description,
        environment=payload.environment,
        priority=payload.priority,
        created_at=datetime.now(timezone.utc),
    )
    _ITEMS_DB[_NEXT_ID] = new_item
    _NEXT_ID += 1
    return new_item


@app.delete(
    "/api/v1/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Items"],
)
def delete_item(item_id: int) -> None:
    """Delete an existing deployment item by ID."""
    if item_id not in _ITEMS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found",
        )
    del _ITEMS_DB[item_id]
