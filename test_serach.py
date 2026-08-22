import asyncio

from app.services.search_service import search_chunks


async def main():

    query = "What is this document about?"

    results = await search_chunks(query)

    for chunk, distance in results:

        print("\n--- CHUNK ---")
        print("ID:", chunk.id)
        print("Distance:", distance)
        print("Content:")
        print(chunk.content)


asyncio.run(main())