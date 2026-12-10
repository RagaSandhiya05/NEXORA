from fastembed import TextEmbedding


class EmbeddingEngine:
    """
    Generates local text embeddings using FastEmbed.
    """

    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
    ):
        self.model_name = model_name

        print(f"Loading embedding model: {model_name}")

        self.model = TextEmbedding(
            model_name=model_name
        )

        print("Embedding model loaded successfully.")

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate passage embeddings for document chunks."""

        if not texts:
            return []

        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("All document texts must be non-empty strings.")

        embeddings = self.model.passage_embed(texts)

        return [
            embedding.tolist()
            for embedding in embeddings
        ]

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a user search query."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        embeddings = self.model.query_embed(query)

        return next(embeddings).tolist()
