import asyncio
import ollama

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import DocumentChunk


async def embed_existing_chunks():

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(DocumentChunk).where(
                DocumentChunk.embedding.is_(None)
            )
        )

        chunks = result.scalars().all()

        print(f"Found {len(chunks)} chunks")

        for chunk in chunks:

            response = ollama.embed(
                model="embeddinggemma",
                input=chunk.content,
            )

            chunk.embedding = response["embeddings"][0]

            print(f"Embedded chunk {chunk.id}")

        await session.commit()

        print("All embeddings saved successfully.")


if __name__ == "__main__":
    asyncio.run(embed_existing_chunks())