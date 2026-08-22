from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.database import AsyncSessionLocal
from app.models import Chat, User
from app.schema import (
    ChatCreate,
    ChatDetail,
    ChatListItem,
    ChatMessageResponse,
)


router = APIRouter(
    prefix="/chats",
    tags=["Chats"],
)


@router.post(
    "",
    response_model=ChatListItem,
    status_code=status.HTTP_201_CREATED,
)
async def create_chat(
    request: ChatCreate,
    current_user: User = Depends(get_current_user),
):
    title = request.title.strip() or "New chat"

    async with AsyncSessionLocal() as session:
        chat = Chat(
            title=title,
            user_id=current_user.id,
        )

        session.add(chat)
        await session.commit()
        await session.refresh(chat)

        return ChatListItem(
            id=chat.id,
            title=chat.title,
            created_at=chat.created_at,
        )


@router.get("", response_model=list[ChatListItem])
async def list_chats(
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Chat)
            .where(Chat.user_id == current_user.id)
            .order_by(Chat.created_at.desc())
        )

        chats = result.scalars().all()

        return [
            ChatListItem(
                id=chat.id,
                title=chat.title,
                created_at=chat.created_at,
            )
            for chat in chats
        ]


@router.get("/{chat_id}", response_model=ChatDetail)
async def get_chat(
    chat_id: int,
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Chat)
            .options(selectinload(Chat.messages))
            .where(
                Chat.id == chat_id,
                Chat.user_id == current_user.id,
            )
        )

        chat = result.scalar_one_or_none()

        if chat is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat not found",
            )

        messages = sorted(
            chat.messages,
            key=lambda message: message.created_at,
        )

        return ChatDetail(
            id=chat.id,
            title=chat.title,
            created_at=chat.created_at,
            messages=[
                ChatMessageResponse(
                    id=message.id,
                    role=message.role,
                    content=message.content,
                    document_id=message.document_id,
                    sources=message.sources,
                    created_at=message.created_at,
                )
                for message in messages
            ],
        )


@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: int,
    current_user: User = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Chat).where(
                Chat.id == chat_id,
                Chat.user_id == current_user.id,
            )
        )

        chat = result.scalar_one_or_none()

        if chat is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat not found",
            )

        await session.delete(chat)
        await session.commit()

        return {
            "message": "Chat deleted successfully",
            "chat_id": chat_id,
        }