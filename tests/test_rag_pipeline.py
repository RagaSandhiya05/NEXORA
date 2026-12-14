import unittest

from src.rag.rag_pipeline import RAGPipeline

class FakeAnswerabilityLLM:
    def __init__(self, verdict="SUPPORTED"):
        self.verdict = verdict
        self.received_prompt = None

    def generate(
        self,
        prompt,
        system_prompt,
        temperature=0.0,
        max_tokens=16
    ):
        self.received_prompt = prompt
        return self.verdict


class FakeRetriever:
    def __init__(self, documents):
        self.documents = documents
        self.last_question = None

    def retrieve(self, question, top_k=5):
        self.last_question = question
        return self.documents


class FakeAnswerGenerator:
    def __init__(self, verdict="SUPPORTED"):
        self.called = False
        self.llm_client = FakeAnswerabilityLLM(verdict)

    def generate(self, question, documents):
        self.called = True

        return {
            "answer": "Annual leave is 18 working days [S1].",
            "sources": [
                {
                    "source_id": "S1",
                    "source": "04_Leave_Attendance_Policy.pdf",
                    "page": 1
                }
            ],
            "citations": [
                {
                    "source_id": "S1",
                    "source": "04_Leave_Attendance_Policy.pdf",
                    "page": 1
                }
            ],
            "cited_source_ids": ["S1"],
            "invalid_citations": [],
            "has_citations": True,
            "missing_citations": False
        }


class TestRAGPipeline(unittest.TestCase):

    def test_empty_retrieval_returns_fallback(self):
        generator = FakeAnswerGenerator()

        pipeline = RAGPipeline(
            FakeRetriever([]),
            generator
        )

        result = pipeline.ask("What is the leave policy?")

        self.assertEqual(result["status"], "fallback")
        self.assertFalse(generator.called)

    def test_irrelevant_results_return_fallback(self):
        documents = [
            {
                "text": "Unrelated passage",
                "distance": 0.90
            }
        ]

        generator = FakeAnswerGenerator()

        pipeline = RAGPipeline(
            FakeRetriever(documents),
            generator
        )

        result = pipeline.ask("What is the leave policy?")

        self.assertEqual(result["status"], "fallback")
        self.assertFalse(generator.called)

    def test_relevant_results_generate_answer(self):
        documents = [
            {
                "text": "Annual leave is 18 working days.",
                "metadata": {
                    "source": "04_Leave_Attendance_Policy.pdf",
                    "page": 1
                },
                "distance": 0.28
            }
        ]

        generator = FakeAnswerGenerator("SUPPORTED")

        pipeline = RAGPipeline(
            FakeRetriever(documents),
            generator
        )

        result = pipeline.ask(
            "How many annual leave days are provided?"
        )

        self.assertEqual(result["status"], "answered")
        self.assertTrue(generator.called)
        self.assertTrue(result["has_citations"])

    def test_relevant_but_unsupported_context_returns_fallback(self):
        documents = [
            {
                "text": "Asterbyte Technologies provides software services.",
                "metadata": {
                    "source": "01_Company_Overview.pdf",
                    "page": 1
                },
                "distance": 0.29
            }
        ]

        generator = FakeAnswerGenerator("NOT_SUPPORTED")

        pipeline = RAGPipeline(
            FakeRetriever(documents),
            generator
        )

        result = pipeline.ask(
            "What is Asterbyte's stock ticker symbol?"
        )

        self.assertEqual(result["status"], "fallback")
        self.assertFalse(generator.called)
        self.assertFalse(result["has_citations"])

    def test_invalid_verdict_returns_fallback(self):
        documents = [
            {
                "text": "Asterbyte Technologies provides software services.",
                "metadata": {
                    "source": "01_Company_Overview.pdf",
                    "page": 1
                },
                "distance": 0.29
            }
        ]

        generator = FakeAnswerGenerator(
            "I am not completely sure."
        )

        pipeline = RAGPipeline(
            FakeRetriever(documents),
            generator
        )

        result = pipeline.ask(
            "What is the company stock ticker?"
        )

        self.assertEqual(result["status"], "fallback")
        self.assertFalse(generator.called)

    def test_question_is_trimmed(self):
        retriever = FakeRetriever([])
        generator = FakeAnswerGenerator()

        pipeline = RAGPipeline(
            retriever,
            generator
        )

        pipeline.ask("  What is the leave policy?  ")

        self.assertEqual(
            retriever.last_question,
            "What is the leave policy?"
        )

    def test_empty_question_is_rejected(self):
        pipeline = RAGPipeline(
            FakeRetriever([]),
            FakeAnswerGenerator()
        )

        with self.assertRaises(ValueError):
            pipeline.ask("   ")


if __name__ == "__main__":
    unittest.main(verbosity=2)
