import hashlib
from pathlib import Path

import chromadb


class ChromaVectorStore:
    """
    Persistent vector storage for NEXORA document chunks.
    """

    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        collection_name: str = "nexora_documents",
    ):
        self.persist_directory = str(Path(persist_directory))

        Path(self.persist_directory).mkdir(
            parents=True,
            exist_ok=True,
        )

        self.client = chromadb.PersistentClient(
            path=self.persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        print(
            f"Connected to ChromaDB collection: {collection_name}"
        )

    @staticmethod
    def _generate_id(chunk: dict) -> str:
        """Generate a stable ID for each document chunk."""

        unique_text = (
            f"{chunk['source']}|"
            f"{chunk['page']}|"
            f"{chunk['chunk_index']}|"
            f"{chunk['text']}"
        )

        return hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

    def add_chunks(
        self,
        chunks: list[dict],
        embeddings: list[list[float]],
    ) -> int:
        """Store document chunks, vectors, and metadata."""

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings."
            )

        if not chunks:
            return 0

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            required_fields = {
                "text",
                "source",
                "page",
                "chunk_index",
                "word_count",
            }

            missing = required_fields - chunk.keys()

            if missing:
                raise ValueError(
                    f"Chunk is missing fields: {sorted(missing)}"
                )

            ids.append(self._generate_id(chunk))
            documents.append(chunk["text"])

            metadatas.append({
                "source": str(chunk["source"]),
                "page": int(chunk["page"]),
                "chunk_index": int(chunk["chunk_index"]),
                "word_count": int(chunk["word_count"]),
            })

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return len(ids)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[dict]:
        """Retrieve the most relevant chunks by vector similarity."""

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        # Return an empty list if the collection has no indexed chunks.
        if self.collection.count() == 0:
            return []

        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=[
                "documents",
                "metadatas",
                "distances",
            ],
        )

        matches = []

        for index, document in enumerate(result["documents"][0]):
            matches.append({
                "text": document,
                "metadata": result["metadatas"][0][index],
                "distance": result["distances"][0][index],
            })

        return matches

    def count(self) -> int:
        """Return the total number of indexed chunks."""

        return self.collection.count()

    def count_by_source(self, source: str) -> int:
        """Return the number of indexed chunks belonging to a PDF."""

        if not source or not source.strip():
            raise ValueError(
                "Source filename cannot be empty."
            )

        result = self.collection.get(
            where={"source": source},
            include=["metadatas"],
        )

        return len(result.get("ids", []))
