import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore


def main():
    embedder = EmbeddingEngine(
        model_name="BAAI/bge-small-en-v1.5"
    )

    store = ChromaVectorStore(
        persist_directory=str(PROJECT_ROOT / "chroma_db"),
        collection_name="nexora_documents",
    )

    query = "How many annual leave days are provided?"

    query_vector = embedder.embed_query(query)

    results = store.search(
        query_embedding=query_vector,
        top_k=3,
    )

    print("\nNEXORA - RETRIEVAL TEST")
    print("=" * 55)
    print(f"Query: {query}")

    if not results:
        print("No matching chunks found.")
        return

    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\nResult {rank}")
        print(f"Source   : {metadata['source']}")
        print(f"Page     : {metadata['page']}")
        print(f"Distance : {result['distance']:.4f}")
        print(f"Content  : {result['text'][:350]}")

    print("\nRetrieval smoke test completed.")


if __name__ == "__main__":
    main()
