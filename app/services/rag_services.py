# import time

# import ollama

# from app.services.search_service import search_chunks


# async def generate_answer(
#     question: str,
#     user_id: int,
#     document_id: int | None = None,
# ):
#     total_start = time.time()

#     results = await search_chunks(
#         query=question,
#         user_id=user_id,
#         document_id=document_id,
#         limit=3,
#     )

#     print(f"Search total time: {time.time() - total_start:.2f}s")

#     if not results:
#         return {
#             "answer": "No relevant information found.",
#             "sources": [],
#         }

#     context = "\n\n".join(
#         f"CHUNK {chunk.id}:\n{chunk.content}"
#         for chunk, document, distance in results
#     )

#     prompt = f"""
# You are a RAG assistant.

# Answer ONLY using the context below.
# Do not make up information.

# Context:
# {context}

# Question:
# {question}

# Answer:
# """

#     llm_start = time.time()

#     response = ollama.chat(
#         model="qwen2.5:1.5b",
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt,
#             }
#         ],
#     )

#     print(f"LLM generation time: {time.time() - llm_start:.2f}s")
#     print(f"TOTAL time: {time.time() - total_start:.2f}s")

#     return {
#         "answer": response["message"]["content"],
#         "sources": [
#             {
#                 "chunk_id": chunk.id,
#                 "document_id": document.id,
#                 "filename": document.filename,
#                 "distance": float(distance),
#             }
#             for chunk, document, distance in results
#         ],
#     }


# 


# import time

# from ollama import AsyncClient

# from app.services.search_service import search_chunks


# client = AsyncClient()


# def build_sources(results):
#     return [
#         {
#             "chunk_id": chunk.id,
#             "document_id": document.id,
#             "filename": document.filename,
#             "distance": float(distance),
#         }
#         for chunk, document, distance in results
#     ]


# async def get_results(
#     question: str,
#     user_id: int,
#     document_id: int | None,
# ):
#     return await search_chunks(
#         query=question,
#         user_id=user_id,
#         document_id=document_id,
#         limit=2,
#     )


# async def generate_answer(
#     question: str,
#     user_id: int,
#     document_id: int | None = None,
# ):
#     total_start = time.time()
#     results = await get_results(question, user_id, document_id)

#     if not results:
#         return {
#             "answer": "No relevant information found.",
#             "sources": [],
#         }

#     context = "\n\n".join(
#         f"CHUNK {chunk.id}:\n{chunk.content[:1500]}"
#         for chunk, document, distance in results
#     )

#     prompt = f"""Answer using only this context.
# If the answer is not in the context, say so.
# Give a short, direct answer.

# Context:
# {context}

# Question: {question}
# Answer:"""

#     response = await client.chat(
#         model="qwen2.5:1.5b",
#         messages=[{"role": "user", "content": prompt}],
#         options={
#             "temperature": 0.2,
#             "num_predict": 150,
#         },
#         keep_alive="10m",
#     )

#     print(f"TOTAL time: {time.time() - total_start:.2f}s")

#     return {
#         "answer": response["message"]["content"],
#         "sources": build_sources(results),
#     }


# async def stream_answer(
#     question: str,
#     user_id: int,
#     document_id: int | None = None,
# ):
#     results = await get_results(question, user_id, document_id)

#     if not results:
#         yield {
#             "type": "answer",
#             "content": "No relevant information found.",
#         }
#         yield {
#             "type": "sources",
#             "sources": [],
#         }
#         return

#     context = "\n\n".join(
#         f"CHUNK {chunk.id}:\n{chunk.content[:1500]}"
#         for chunk, document, distance in results
#     )

#     prompt = f"""Answer using only this context.
# If the answer is not in the context, say so.
# Give a short, direct answer.

# Context:
# {context}

# Question: {question}
# Answer:"""

#     stream = await client.chat(
#         model="qwen2.5:1.5b",
#         messages=[{"role": "user", "content": prompt}],
#         options={
#             "temperature": 0.2,
#             "num_predict": 150,
#         },
#         keep_alive="10m",
#         stream=True,
#     )

#     async for part in stream:
#         content = part["message"]["content"]

#         if content:
#             yield {
#                 "type": "token",
#                 "content": content,
#             }

#     yield {
#         "type": "sources",
#         "sources": build_sources(results),
#     }

#     yield {
#         "type": "done",
#     }



import time

from ollama import AsyncClient
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Chat, ChatMessage
from app.services.search_service import search_chunks


client = AsyncClient()


def build_sources(results):
    return [
        {
            "chunk_id": chunk.id,
            "document_id": document.id,
            "filename": document.filename,
            "distance": float(distance),
        }
        for chunk, document, distance in results
    ]


async def get_chat_history(
    chat_id: int | None,
    user_id: int,
) -> str:
    if chat_id is None:
        return ""

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ChatMessage)
            .join(Chat, ChatMessage.chat_id == Chat.id)
            .where(
                ChatMessage.chat_id == chat_id,
                Chat.user_id == user_id,
            )
            .order_by(ChatMessage.created_at.desc())
            .limit(6)
        )

        messages = list(reversed(result.scalars().all()))

    return "\n".join(
        f"{'User' if message.role == 'user' else 'Assistant'}: "
        f"{message.content[:600]}"
        for message in messages
    )


async def get_results(
    question: str,
    user_id: int,
    document_id: int | None,
):
    return await search_chunks(
        query=question,
        user_id=user_id,
        document_id=document_id,
        limit=2,
    )


def build_prompt(
    context: str,
    question: str,
    chat_history: str,
) -> str:
    history_section = chat_history or "No previous conversation."

    return f"""Answer using only the document context below.
Use chat history only to understand follow-up questions.
If the answer is not in the document context, say so.
Give a short, direct answer.

Document context:
{context}

Chat history:
{history_section}

Current question: {question}
Answer:"""


async def generate_answer(
    question: str,
    user_id: int,
    document_id: int | None = None,
    chat_id: int | None = None,
):
    total_start = time.time()

    results = await get_results(question, user_id, document_id)

    if not results:
        return {
            "answer": "No relevant information found.",
            "sources": [],
        }

    chat_history = await get_chat_history(
        chat_id=chat_id,
        user_id=user_id,
    )

    context = "\n\n".join(
        f"CHUNK {chunk.id}:\n{chunk.content[:1500]}"
        for chunk, document, distance in results
    )

    response = await client.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "user",
                "content": build_prompt(
                    context=context,
                    question=question,
                    chat_history=chat_history,
                ),
            }
        ],
        options={
            "temperature": 0.2,
            "num_predict": 150,
        },
        keep_alive="10m",
    )

    print(f"TOTAL time: {time.time() - total_start:.2f}s")

    return {
        "answer": response["message"]["content"],
        "sources": build_sources(results),
    }


async def stream_answer(
    question: str,
    user_id: int,
    document_id: int | None = None,
    chat_id: int | None = None,
):
    results = await get_results(question, user_id, document_id)

    if not results:
        yield {
            "type": "answer",
            "content": "No relevant information found.",
        }
        yield {
            "type": "sources",
            "sources": [],
        }
        yield {
            "type": "done",
        }
        return

    chat_history = await get_chat_history(
        chat_id=chat_id,
        user_id=user_id,
    )

    context = "\n\n".join(
        f"CHUNK {chunk.id}:\n{chunk.content[:1500]}"
        for chunk, document, distance in results
    )

    stream = await client.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "user",
                "content": build_prompt(
                    context=context,
                    question=question,
                    chat_history=chat_history,
                ),
            }
        ],
        options={
            "temperature": 0.2,
            "num_predict": 150,
        },
        keep_alive="10m",
        stream=True,
    )

    async for part in stream:
        content = part["message"]["content"]

        if content:
            yield {
                "type": "token",
                "content": content,
            }

    yield {
        "type": "sources",
        "sources": build_sources(results),
    }

    yield {
        "type": "done",
    }