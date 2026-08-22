import asyncio

from app.services.rag_services import generate_answer


async def main():

    question = "What is this document about?"

    result = await generate_answer(question)

    print("\n========== ANSWER ==========")
    print(result["answer"])

    print("\n========== SOURCES ==========")
    for source in result["sources"]:
        print(source)


asyncio.run(main())