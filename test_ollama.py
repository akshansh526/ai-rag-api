import ollama

response = ollama.embed(
    model="embeddinggemma:latest",
    input="FastAPI is used for backend development."
)
embedding = response["embeddings"][0]

print("Embedding dimensions:", len(embedding))
print("First 5 values:", embedding[:5])