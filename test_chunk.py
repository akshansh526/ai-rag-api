from app.services.chunk_service import chunk_text

text = "This is a test document. " * 200

chunks = chunk_text(text)

print("Number of chunks:", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print(f"\nChunk {i + 1}:")
    print(chunk)