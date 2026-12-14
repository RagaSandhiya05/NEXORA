from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore
from src.llm.llm_client import LLMClient

from src.rag.retriever import DocumentRetriever
from src.rag.prompt_builder import PromptBuilder
from src.rag.answer_generator import RAGAnswerGenerator
from src.rag.rag_pipeline import RAGPipeline


def main():
    print("\nNEXORA - COMPLETE RAG PIPELINE TEST")
    print("=" * 60)

    embedding_engine = EmbeddingEngine()
    vector_store = ChromaVectorStore()

    retriever = DocumentRetriever(
        embedding_engine=embedding_engine,
        vector_store=vector_store
    )

    llm_client = LLMClient()
    prompt_builder = PromptBuilder()

    answer_generator = RAGAnswerGenerator(
        llm_client=llm_client,
        prompt_builder=prompt_builder
    )

    pipeline = RAGPipeline(
        retriever=retriever,
        answer_generator=answer_generator
    )

    question = "How many annual leave days are provided?"

    print(f"\nQuestion: {question}")
    print("\nRunning complete RAG pipeline...")

    result = pipeline.ask(
        question=question,
        top_k=3
    )

    print("\nPIPELINE STATUS")
    print("-" * 60)
    print(result["status"])

    if result["status"] == "fallback":
        print("\nFALLBACK RESPONSE")
        print(result["answer"])
        print(f"\nReason: {result['fallback_reason']}")
        raise AssertionError(
            "The known answerable question unexpectedly triggered fallback."
        )

    print("\nGENERATED ANSWER")
    print("-" * 60)
    print(result["answer"])

    print("\nVALIDATED CITATIONS")
    print("-" * 60)

    for citation in result["citations"]:
        print(
            f"[{citation['source_id']}] "
            f"{citation['source']} | Page {citation['page']}"
        )

    if not result["has_citations"]:
        raise AssertionError(
            "The answer did not contain a valid citation."
        )

    print("\nCOMPLETE RAG PIPELINE TEST PASSED")


if __name__ == "__main__":
    main()
