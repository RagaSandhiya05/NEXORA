import unittest

from src.rag.answer_generator import RAGAnswerGenerator
from src.rag.prompt_builder import PromptBuilder


class FakeLLMClient:
    """Mock LLM client for testing without running the model."""

    def __init__(self, response="Annual leave is 18 working days. [S1]"):
        self.response = response
        self.received_prompt = None
        self.received_system_prompt = None

    def generate(
        self,
        prompt,
        system_prompt,
        temperature=0.2,
        max_tokens=800
    ):
        self.received_prompt = prompt
        self.received_system_prompt = system_prompt
        return self.response


class TestRAGAnswerGenerator(unittest.TestCase):

    def setUp(self):
        self.llm = FakeLLMClient()
        self.prompt_builder = PromptBuilder()

        self.generator = RAGAnswerGenerator(
            llm_client=self.llm,
            prompt_builder=self.prompt_builder
        )

        self.question = "How many annual leave days are provided?"

        self.documents = [
            {
                "text": (
                    "The synthetic example provides 18 working days "
                    "of annual leave."
                ),
                "metadata": {
                    "source": "04_Leave_Attendance_Policy.pdf",
                    "page": 1
                },
                "distance": 0.28
            }
        ]

    def test_answer_is_generated(self):
        result = self.generator.generate(
            self.question,
            self.documents
        )

        self.assertEqual(
            result["answer"],
            "Annual leave is 18 working days. [S1]"
        )

    def test_sources_are_returned(self):
        result = self.generator.generate(
            self.question,
            self.documents
        )

        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(
            result["sources"][0]["source"],
            "04_Leave_Attendance_Policy.pdf"
        )

    def test_retrieved_context_is_sent_to_llm(self):
        self.generator.generate(
            self.question,
            self.documents
        )

        self.assertIn(
            "18 working days",
            self.llm.received_prompt
        )

    def test_system_prompt_is_sent_to_llm(self):
        self.generator.generate(
            self.question,
            self.documents
        )

        self.assertIn(
            "retrieved document passages",
            self.llm.received_system_prompt
        )

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            self.generator.generate(
                "",
                self.documents
            )

    def test_empty_llm_response_is_rejected(self):
        empty_llm = FakeLLMClient(response="   ")

        generator = RAGAnswerGenerator(
            llm_client=empty_llm,
            prompt_builder=self.prompt_builder
        )

        with self.assertRaises(RuntimeError):
            generator.generate(
                self.question,
                self.documents
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
