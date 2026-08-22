


from datetime import datetime
from typing import Optional

from pydantic import BaseModel

class AskRequest(BaseModel):
    question: str
    document_id: Optional[int] = None
    chat_id: Optional[int] = None


class Source(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    distance: float


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


class DocumentListItem(BaseModel):
    id: int
    filename: str
    chunk_count: int
    processing_status: str


class DocumentDetail(DocumentListItem):
    content: str


class DeleteDocumentResponse(BaseModel):
    message: str
    document_id: int


class ChatCreate(BaseModel):
    title: str = "New chat"


class ChatListItem(BaseModel):
    id: int
    title: str
    created_at: datetime


class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    document_id: int | None
    sources: list[dict] | None
    created_at: datetime


class ChatDetail(BaseModel):
    id: int
    title: str
    created_at: datetime
    messages: list[ChatMessageResponse]