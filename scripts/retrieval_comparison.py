from pathlib import Path
from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore

ROOT = Path(__file__).resolve().parent

embedder = EmbeddingEngine(
    model_name="BAAI/bge-small-en-v1.5"
)

store = ChromaVectorStore(
    persist_directory=str(ROOT / "chroma_db"),
    collection_name="nexora_documents",
)

queries = [
    "How many annual leave days are provided?",
    "What is the employee onboarding process?",
    "How should security incidents be reported?",
]

for query in queries:
    print("\n" + "=" * 75)
    print("QUERY:", query)

    vector = embedder.embed_query(query)

    for k in (3, 5, 7):
        results = store.search(vector, top_k=k)

        print(f"\nTOP-K = {k}")

        for rank, result in enumerate(results, start=1):
            metadata = result["metadata"]
            print(
                f"{rank}. {metadata.get('source')} | "
                f"Page {metadata.get('page')} | "
                f"Distance: {result['distance']:.4f}"
            )

            print("   ", result["text"][:180].replace("\n", " "))

