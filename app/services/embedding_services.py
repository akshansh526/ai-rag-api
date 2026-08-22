import ollama


async def create_embedding(text: str) -> list[float]:
    response = ollama.embed(
        model="embeddinggemma",
        input=text,
    )

    return response["embeddings"][0]