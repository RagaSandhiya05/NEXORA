from src.llm.llm_client import LLMClient

def main():
    print("\nNEXORA - LOCAL LLM CONNECTION TEST")
    print("=" * 50)

    llm = LLMClient()

    print(f"Model: {llm.model}")
    print(f"Server: {llm.base_url}")

    if llm.test_connection():
        print("\nConnection successful!")

    print("\nGenerating test response...")

    answer = llm.generate(
        prompt="Explain what Retrieval-Augmented Generation (RAG) is in simple terms."
    )

    print("\nMODEL RESPONSE")
    print("-" * 50)
    print(answer)

    print("\nLLM CONNECTION TEST PASSED")


if __name__ == "__main__":
    main()
