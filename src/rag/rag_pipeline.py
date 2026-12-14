from src.rag.fallback_handler import FallbackHandler


class RAGPipeline:
    """Coordinates retrieval, answerability, generation, and citations."""

    def __init__(
        self,
        retriever,
        answer_generator,
        fallback_handler=None
    ):
        self.retriever = retriever
        self.answer_generator = answer_generator

        self.fallback_handler = (
            fallback_handler or FallbackHandler()
        )

    def ask(self, question: str, top_k: int = 5) -> dict:
        """Answer a question only when retrieved evidence is sufficient."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        # STEP 1: Retrieve relevant document passages.
        documents = self.retriever.retrieve(
            question=question.strip(),
            top_k=top_k
        )

        # STEP 2: Perform initial distance-based filtering.
        relevance = self.fallback_handler.evaluate(documents)

        if not relevance["can_answer"]:
            return self._fallback_result(
                relevance["reason"],
                relevance["best_distance"]
            )

        # STEP 3: Verify that retrieved passages contain an answer.
        answerability = self.fallback_handler.evaluate_answerability(
            question=question.strip(),
            documents=documents,
            llm_client=self.answer_generator.llm_client
        )

        if not answerability["can_answer"]:
            return self._fallback_result(
                answerability["reason"],
                relevance["best_distance"]
            )

        # STEP 4: Generate an answer and validate its citations.
        result = self.answer_generator.generate(
            question=question.strip(),
            documents=documents
        )

        return {
            **result,
            "status": "answered",
            "fallback_reason": None,
            "retrieval_distance": relevance["best_distance"]
        }

    def _fallback_result(self, reason: str, distance) -> dict:
        """Build a consistent fallback response."""

        return {
            "answer": self.fallback_handler.create_response(reason),
            "sources": [],
            "citations": [],
            "cited_source_ids": [],
            "invalid_citations": [],
            "has_citations": False,
            "missing_citations": True,
            "status": "fallback",
            "fallback_reason": reason,
            "retrieval_distance": distance
        }
