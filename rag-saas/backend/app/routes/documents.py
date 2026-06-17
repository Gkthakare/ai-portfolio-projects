import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from openai import APIError as OpenAIAPIError

from app.dependencies import get_ingestion
from app.services.ingestion import IngestionService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/{user_id}/upload")
async def upload_pdf(
    user_id: str,
    ingestion: Annotated[IngestionService, Depends(get_ingestion)],
    file: UploadFile = File(...),
) -> dict[str, str | int]:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file")
    doc_id = str(uuid.uuid4())
    try:
        chunks = ingestion.ingest_pdf_bytes(user_id=user_id, doc_id=doc_id, data=data)
    except OpenAIAPIError as e:
        logger.exception("OpenAI error during ingest")
        raise HTTPException(status_code=502, detail=f"Embedding API error: {e}") from e
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.exception("Ingest failed")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}") from e
    return {"document_id": doc_id, "chunks_indexed": chunks, "filename": file.filename}
