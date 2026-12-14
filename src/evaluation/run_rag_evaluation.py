import re

from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore
from src.llm.llm_client import LLMClient

from src.rag.retriever import DocumentRetriever
from src.rag.prompt_builder import PromptBuilder
from src.rag.answer_generator import RAGAnswerGenerator
from src.rag.rag_pipeline import RAGPipeline


TEST_CASES = [
    {
        "question": "How many annual leave days are provided?",
        "expected_status": "answered",
        "expected_answer": r"\b18\b|eighteen",
        "description": "Annual leave allocation"
    },
    {
        "question": "How many sick leave days are provided?",
        "expected_status": "answered",
        "expected_answer": r"\b8\b|eight",
        "description": "Sick leave allocation"
    },
    {
        "question": "What is Asterbyte's stock ticker symbol?",
        "expected_status": "fallback",
        "description": "Unavailable company information"
    },
    {
        "question": "What is the CEO's date of birth?",
        "expected_status": "fallback",
        "description": "Unavailable personal information"
    },
    {
        "question": "What is the molecular formula of glucose?",
        "expected_status": "fallback",
        "description": "Unrelated external knowledge"
    }
]


def main():
    print("\nNEXORA - RAG ANSWER QUALITY EVALUATION")
    print("=" * 65)

    # Initialize the complete RAG pipeline.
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

    passed = 0
    failed = 0

    for index, test_case in enumerate(TEST_CASES, start=1):

        question = test_case["question"]
        expected_status = test_case["expected_status"]

        print(f"\nTEST {index}: {test_case['description']}")
        print("-" * 65)
        print(f"Question: {question}")

        try:
            result = pipeline.ask(
                question=question,
                top_k=3
            )

            actual_status = result["status"]
            distance = result["retrieval_distance"]

            print(f"Expected status: {expected_status}")
            print(f"Actual status:   {actual_status}")
            print(f"Best distance:   {distance}")

            test_passed = actual_status == expected_status

            # For answerable questions, also inspect the generated answer.
            if expected_status == "answered":
                answer = result["answer"]

                print(f"Generated answer: {answer}")

                pattern = test_case["expected_answer"]

                answer_is_correct = bool(
                    re.search(pattern, answer, re.IGNORECASE)
                )

                citation_is_present = result["has_citations"]

                test_passed = (
                    test_passed
                    and answer_is_correct
                    and citation_is_present
                )

                print(f"Expected fact present: {answer_is_correct}")
                print(f"Valid citation present: {citation_is_present}")

            else:
                if actual_status == "fallback":
                    print("Fallback response:")
                    print(result["answer"])
                else:
                    print("WARNING: The pipeline answered an unsupported question.")
                    print(f"Generated answer: {result['answer']}")

            if test_passed:
                print("RESULT: PASS")
                passed += 1
            else:
                print("RESULT: FAIL")
                failed += 1

        except Exception as error:
            print(f"RESULT: ERROR - {error}")
            failed += 1

    total = passed + failed

    print("\n" + "=" * 65)
    print("EVALUATION SUMMARY")
    print("=" * 65)
    print(f"Total cases: {total}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")
    print(f"Pass rate:   {(passed / total) * 100:.2f}%")

    if failed:
        raise SystemExit(
            "\nEvaluation did not pass. Review the failed cases "
            "before considering Day 3 complete."
        )

    print("\nRAG ANSWER QUALITY EVALUATION PASSED")


if __name__ == "__main__":
    main()
