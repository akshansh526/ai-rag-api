


from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.database import AsyncSessionLocal
from app.models import Document, DocumentChunk, User
from app.schema import (
    DeleteDocumentResponse,
    DocumentDetail,
    DocumentListItem,
)
from app.services.chunk_service import chunk_text
from app.services.embedding_services import create_embedding
from app.services.pdf_service import extract_text


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def get_safe_upload_path(stored_filename: str) -> Path | None:
    uploads_root = UPLOAD_DIR.resolve()
    candidate = (UPLOAD_DIR / stored_filename).resolve()

    try:
        candidate.relative_to(uploads_root)
    except ValueError:
        return None

    return candidate


async def create_document_embeddings(document_id: int):
    try:
        async with AsyncSessionLocal() as session:
            document = await session.get(Document, document_id)

            if document is None:
                return

            result = await session.execute(
                select(DocumentChunk).where(
                    DocumentChunk.document_id == document_id,
                    DocumentChunk.embedding.is_(None),
                )
            )

            chunks = result.scalars().all()

            for chunk in chunks:
                chunk.embedding = await create_embedding(chunk.content)

            document.processing_status = "ready"
            await session.commit()

    except Exception:
        async with AsyncSessionLocal() as session:
            document = await session.get(Document, document_id)

            if document is not None:
                document.processing_status = "failed"
                await session.commit()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed",
        )

    original_filename = Path(file.filename or "document.pdf").name
    stored_filename = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / stored_filename

    file_size = 0
    file_too_large = False

    with open(file_path, "wb") as buffer:
        while chunk := await file.read(1024 * 1024):
            file_size += len(chunk)

            if file_size > MAX_FILE_SIZE:
                file_too_large = True
                break

            buffer.write(chunk)

    if file_too_large:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=413,
            detail="PDF size must be 10 MB or smaller",
        )

    text = extract_text(str(file_path))
    chunks = chunk_text(text)

    async with AsyncSessionLocal() as session:
        document = Document(
            filename=original_filename,
            stored_filename=stored_filename,
            content=text,
            user_id=current_user.id,
            processing_status="processing",
        )

        session.add(document)
        await session.flush()

        for chunk in chunks:
            session.add(
                DocumentChunk(
                    document_id=document.id,
                    content=chunk,
                )
            )

        await session.commit()

        document_id = document.id

    background_tasks.add_task(
        create_document_embeddings,
        document_id,
    )

    return {
        "document_id": document_id,
        "filename": original_filename,
        "chunks_created": len(chunks),
        "user_id": current_user.id,
        "status": "processing",
        "message": "Document uploaded. Embeddings are processing in the background.",
    }


@router.get("", response_model=list[DocumentListItem])
async def list_documents(
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(
                Document.id,
                Document.filename,
                Document.processing_status,
                func.count(DocumentChunk.id).label("chunk_count"),
            )
            .outerjoin(
                DocumentChunk,
                DocumentChunk.document_id == Document.id,
            )
            .where(Document.user_id == current_user.id)
            .group_by(
                Document.id,
                Document.filename,
                Document.processing_status,
            )
            .order_by(Document.id.desc())
        )

        return [
            DocumentListItem(
                id=row.id,
                filename=row.filename,
                chunk_count=row.chunk_count,
                processing_status=row.processing_status,
            )
            for row in result.all()
        ]


@router.get("/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Document)
            .options(selectinload(Document.chunks))
            .where(
                Document.id == document_id,
                Document.user_id == current_user.id,
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found",
            )

        return DocumentDetail(
            id=document.id,
            filename=document.filename,
            content=document.content,
            chunk_count=len(document.chunks),
            processing_status=document.processing_status,
        )


@router.delete(
    "/{document_id}",
    response_model=DeleteDocumentResponse,
)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id,
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found",
            )

        stored_filename = document.stored_filename

        await session.delete(document)
        await session.commit()

    if stored_filename:
        file_path = get_safe_upload_path(stored_filename)

        if file_path and file_path.exists():
            file_path.unlink()

    return DeleteDocumentResponse(
        message="Document and uploaded file deleted successfully",
        document_id=document_id,
    )