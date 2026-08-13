from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid

from services.document_services import DocumentService
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
)

from auth.dependencies import get_current_user

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

service = DocumentService()


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(
    exist_ok=True
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user=Depends(get_current_user)
):

    # -------------------------
    # Validate filename
    # -------------------------

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    extension = Path(
        file.filename
    ).suffix.lower()

    allowed_extensions = {
        ".pdf",
        ".docx",
        ".pptx",
        ".txt",
        ".md",
        ".html",
        ".htm"
    }

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {extension}"
        )

    # -------------------------
    # Create unique filename
    # -------------------------

    # file_id = str(uuid.uuid4())

    # file_path = (
    #     UPLOAD_DIR /
    #     f"{file_id}{extension}"
    # )
    file_path=UPLOAD_DIR/file.filename

    # -------------------------
    # Save uploaded file
    # -------------------------

    try:

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        # -------------------------
        # Ingest document
        # -------------------------

        result = service.ingest_document(
            file_path=str(file_path),
            user_id=user.id,
            original_filename=file.filename
        )

        return {
            "status": "success",
            "filename": file.filename,
            "result": result
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )