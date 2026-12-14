from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore
from src.rag.retriever import DocumentRetriever


def main():
    print("\nNEXORA - RAG RETRIEVAL INTEGRATION TEST")
    print("=" * 55)

    # Initialize existing components.
    embedding_engine = EmbeddingEngine()
    vector_store = ChromaVectorStore()

    # Initialize the retrieval service.
    retriever = DocumentRetriever(
        embedding_engine=embedding_engine,
        vector_store=vector_store
    )

    question = "How many annual leave days are provided?"

    print(f"\nQuestion: {question}")
    print("\nRetrieving relevant passages...")

    results = retriever.retrieve(question, top_k=3)

    if not results:
        raise AssertionError("No relevant passages were retrieved.")

    print(f"\nRetrieved {len(results)} passages successfully.")

    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nRESULT {index}")
        print("-" * 55)
        print(f"Source: {metadata.get('source', 'Unknown')}")
        print(f"Page: {metadata.get('page', 'Unknown')}")
        print(f"Distance: {result.get('distance')}")
        print(f"Content: {result['text'][:500]}")

    print("\nRAG RETRIEVAL INTEGRATION TEST PASSED")


if __name__ == "__main__":
    main()
