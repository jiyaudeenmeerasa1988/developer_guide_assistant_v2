from __future__ import annotations

import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.app.container import AppContainer
from backend.app.dependencies import get_container, verify_api_key
from backend.app.schemas import IngestResponse
from backend.app.services.document_loader import SUPPORTED_EXTENSIONS

router = APIRouter(
    prefix="/ingest",
    tags=["ingestion"],
    dependencies=[Depends(verify_api_key)],
)


def _safe_filename(filename: str) -> str:
    base = Path(filename).name
    clean = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    return clean or "upload.pdf"


@router.post("/rebuild", response_model=IngestResponse)
def rebuild(container: AppContainer = Depends(get_container)) -> IngestResponse:
    files, chunks = container.ingestion.rebuild()
    return IngestResponse(
        message="Index rebuilt successfully",
        files_processed=files,
        chunks_indexed=chunks,
    )


@router.post("/upload", response_model=IngestResponse)
async def upload(
    file: UploadFile = File(...),
    container: AppContainer = Depends(get_container),
) -> IngestResponse:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {sorted(SUPPORTED_EXTENSIONS)}",
        )

    content = await file.read()
    if suffix == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded .pdf file does not have a valid PDF signature",
        )

    max_bytes = container.settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {container.settings.max_upload_mb} MB limit",
        )

    filename = f"{uuid.uuid4().hex[:8]}_{_safe_filename(file.filename or 'upload')}"
    destination = container.settings.docs_dir / filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)

    files, chunks = container.ingestion.rebuild()
    return IngestResponse(
        message=f"Uploaded {filename} and rebuilt index",
        files_processed=files,
        chunks_indexed=chunks,
    )
