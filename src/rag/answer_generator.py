from src.rag.citation_manager import CitationManager


class RAGAnswerGenerator:
    """Generates grounded answers with validated PDF citations."""

    def __init__(
        self,
        llm_client,
        prompt_builder,
        citation_manager=None
    ):
        self.llm_client = llm_client
        self.prompt_builder = prompt_builder
        self.citation_manager = (
            citation_manager or CitationManager()
        )

    def generate(
        self,
        question: str,
        documents: list[dict],
        temperature: float = 0.2,
        max_tokens: int = 800
    ) -> dict:
        """Retrieve prompt context, generate an answer, and validate citations."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Construct the grounded prompt.
        prompt_data = self.prompt_builder.build(
            question=question,
            documents=documents
        )

        # Step 2: Generate the response using the local LLM.
        answer = self.llm_client.generate(
            prompt=prompt_data["user_prompt"],
            system_prompt=prompt_data["system_prompt"],
            temperature=temperature,
            max_tokens=max_tokens
        )

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError(
                "The language model returned an empty answer."
            )

        # Step 3: Validate citations against retrieved sources.
        citation_data = self.citation_manager.process(
            answer=answer,
            sources=prompt_data["sources"]
        )

        # Step 4: Return answer and validated citation information.
        return {
            "answer": citation_data["answer"],
            "sources": prompt_data["sources"],
            "citations": citation_data["citations"],
            "cited_source_ids": citation_data["cited_source_ids"],
            "invalid_citations": citation_data["invalid_citations"],
            "has_citations": citation_data["has_citations"],
            "missing_citations": citation_data["missing_citations"]
        }
