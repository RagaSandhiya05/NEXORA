from pathlib import Path

import chromadb
from fastembed import TextEmbedding


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_PATH = PROJECT_ROOT / "chroma_db"

MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "nexora_phase1_smoke"


def main():
    print("\n[1/4] Loading local embedding model...")

    embedder = TextEmbedding(model_name=MODEL_NAME)

    print("[SUCCESS] BGE-small loaded.")

    print("\n[2/4] Creating document embeddings...")

    documents = [
        "NEXORA stores document embeddings in ChromaDB.",
        "LM Studio serves the local language model.",
        "FastEmbed generates semantic vectors using ONNX Runtime."
    ]

    vectors = [
        vector.tolist()
        for vector in embedder.passage_embed(documents)
    ]

    print("Number of documents:", len(vectors))
    print("Embedding dimensions:", len(vectors[0]))

    assert len(vectors[0]) == 384

    print("[SUCCESS] Embeddings generated.")

    print("\n[3/4] Connecting to persistent ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    collection.upsert(
        ids=["test-001", "test-002", "test-003"],
        documents=documents,
        embeddings=vectors,
        metadatas=[
            {"source": "test_document.pdf", "page": 1},
            {"source": "test_document.pdf", "page": 2},
            {"source": "test_document.pdf", "page": 3}
        ]
    )

    print("[SUCCESS] Vectors stored in ChromaDB.")

    print("\n[4/4] Testing semantic retrieval...")

    query = "Which database stores the document vectors?"

    query_vector = list(
        embedder.query_embed(query)
    )[0].tolist()

    results = collection.query(
        query_embeddings=[query_vector],
        n_results=2,
        include=["documents", "metadatas", "distances"]
    )

    for index, document in enumerate(
        results["documents"][0], start=1
    ):
        print(f"\nResult {index}:")
        print("Document:", document)
        print("Metadata:", results["metadatas"][0][index - 1])
        print("Distance:", results["distances"][0][index - 1])

    assert results["documents"][0]

    print("\n===================================")
    print(" NEXORA EMBEDDING TEST PASSED")
    print("===================================")
    print("Database location:", CHROMA_PATH)


if __name__ == "__main__":
    main()
