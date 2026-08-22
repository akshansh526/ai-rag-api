

import json

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from app.api.chats import router as chats_router
from app.api.documents import router as documents_router
from app.auth import get_current_user
from app.database import AsyncSessionLocal
from app.models import Chat, ChatMessage, User
from app.routers.auth import router as auth_router
from app.schema import AskRequest, AskResponse
from app.services.rag_services import generate_answer, stream_answer


app = FastAPI(
    title="AI RAG API",
    description="Local RAG API using Ollama, PostgreSQL and pgvector",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def verify_chat_access(
    chat_id: int,
    user_id: int,
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Chat.id).where(
                Chat.id == chat_id,
                Chat.user_id == user_id,
            )
        )

        if result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=404,
                detail="Chat not found",
            )


async def save_chat_message(
    chat_id: int,
    role: str,
    content: str,
    document_id: int | None = None,
    sources: list[dict] | None = None,
):
    async with AsyncSessionLocal() as session:
        message = ChatMessage(
            chat_id=chat_id,
            role=role,
            content=content,
            document_id=document_id,
            sources=sources,
        )

        session.add(message)
        await session.commit()


@app.post("/ask", response_model=AskResponse)
async def ask(
    request: AskRequest,
    current_user: User = Depends(get_current_user),
):
    if request.chat_id is not None:
        await verify_chat_access(
            chat_id=request.chat_id,
            user_id=current_user.id,
        )

        await save_chat_message(
            chat_id=request.chat_id,
            role="user",
            content=request.question,
            document_id=request.document_id,
        )

    response = await generate_answer(
        question=request.question,
        user_id=current_user.id,
        document_id=request.document_id,
        chat_id=request.chat_id,
    )

    if request.chat_id is not None:
        await save_chat_message(
            chat_id=request.chat_id,
            role="assistant",
            content=response["answer"],
            document_id=request.document_id,
            sources=response["sources"],
        )

    return response


@app.post("/ask/stream")
async def ask_stream(
    request: AskRequest,
    current_user: User = Depends(get_current_user),
):
    if request.chat_id is not None:
        await verify_chat_access(
            chat_id=request.chat_id,
            user_id=current_user.id,
        )

        await save_chat_message(
            chat_id=request.chat_id,
            role="user",
            content=request.question,
            document_id=request.document_id,
        )

    async def event_generator():
        answer_parts = []
        sources = []

        async for event in stream_answer(
            question=request.question,
            user_id=current_user.id,
            document_id=request.document_id,
            chat_id=request.chat_id,
        ):
            if event["type"] == "token":
                answer_parts.append(event["content"])

            elif event["type"] == "answer":
                answer_parts.append(event["content"])

            elif event["type"] == "sources":
                sources = event["sources"]

            yield f"data: {json.dumps(event)}\n\n"

        if request.chat_id is not None:
            await save_chat_message(
                chat_id=request.chat_id,
                role="assistant",
                content="".join(answer_parts),
                document_id=request.document_id,
                sources=sources,
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )


app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(chats_router)
