import asyncio

from app.services.embedding_services import create_embedding


async def main():
    text = "FastAPI is a Python framework for building APIs."

    embedding = await create_embedding(text)

    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])


asyncio.run(main())