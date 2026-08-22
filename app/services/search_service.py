
# 1.0
# import time

# import ollama
# from sqlalchemy import select

# from app.database import AsyncSessionLocal
# from app.models import Document, DocumentChunk


# async def search_chunks(
#     query: str,
#     user_id: int,
#     document_id: int | None = None,
#     limit: int = 3,
# ):
#     total_start = time.time()

#     response = ollama.embed(
#         model="embeddinggemma",
#         input=query,
#     )

#     print(f"Embedding time: {time.time() - total_start:.2f}s")

#     query_embedding = response["embeddings"][0]

#     db_start = time.time()

#     async with AsyncSessionLocal() as session:
#         distance = DocumentChunk.embedding.cosine_distance(
#             query_embedding
#         )

#         filters = [
#             DocumentChunk.embedding.is_not(None),
#             Document.user_id == user_id,
#         ]

#         if document_id is not None:
#             filters.append(Document.id == document_id)

#         result = await session.execute(
#             select(
#                 DocumentChunk,
#                 distance.label("distance"),
#             )
#             .join(
#                 Document,
#                 DocumentChunk.document_id == Document.id,
#             )
#             .where(*filters)
#             .order_by(distance)
#             .limit(limit)
#         )

#         results = result.all()

#     print(f"Database search time: {time.time() - db_start:.2f}s")

#     return results


import time

import ollama
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Document, DocumentChunk


async def search_chunks(
    query: str,
    user_id: int,
    document_id: int | None = None,
    limit: int = 3,
):
    total_start = time.time()

    response = ollama.embed(
        model="embeddinggemma",
        input=query,
    )

    print(f"Embedding time: {time.time() - total_start:.2f}s")

    query_embedding = response["embeddings"][0]
    db_start = time.time()

    async with AsyncSessionLocal() as session:
        distance = DocumentChunk.embedding.cosine_distance(
            query_embedding
        )

        filters = [
            DocumentChunk.embedding.is_not(None),
            Document.user_id == user_id,
        ]

        if document_id is not None:
            filters.append(Document.id == document_id)

        result = await session.execute(
            select(
                DocumentChunk,
                Document,
                distance.label("distance"),
            )
            .join(
                Document,
                DocumentChunk.document_id == Document.id,
            )
            .where(*filters)
            .order_by(distance)
            .limit(limit)
        )

        results = result.all()

    print(f"Database search time: {time.time() - db_start:.2f}s")

    return results