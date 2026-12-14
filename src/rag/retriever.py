from typing import Any


class DocumentRetriever:
    """Retrieves relevant document passages using semantic search."""

    def __init__(self, embedding_engine: Any, vector_store: Any):
        self.embedding_engine = embedding_engine
        self.vector_store = vector_store

    def retrieve(self, question: str, top_k: int = 5) -> list[dict]:
        """
        Convert the question into an embedding and retrieve
        the most relevant document passages from ChromaDB.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise ValueError("top_k must be a positive integer.")

        # Step 1: Generate the query embedding.
        query_embedding = self.embedding_engine.embed_query(
            question.strip()
        )

        # Step 2: Search the existing ChromaDB collection.
        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        if not results:
            return []

        # Step 3: Validate and return retrieved passages.
        documents = []

        for result in results:
            if not isinstance(result, dict):
                continue

            text = result.get("text")
            metadata = result.get("metadata", {})

            if not text or not isinstance(metadata, dict):
                continue

            documents.append({
                "text": text,
                "metadata": metadata,
                "distance": result.get("distance")
            })

        return documents
