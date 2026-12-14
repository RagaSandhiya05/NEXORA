import unittest

from src.rag.prompt_builder import PromptBuilder


class TestPromptBuilder(unittest.TestCase):

    def setUp(self):
        self.builder = PromptBuilder()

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
            },
            {
                "text": (
                    "The synthetic example provides 8 working days "
                    "of sick leave."
                ),
                "metadata": {
                    "source": "04_Leave_Attendance_Policy.pdf",
                    "page": 2
                },
                "distance": 0.30
            }
        ]

    def test_prompt_contains_question(self):
        result = self.builder.build(
            self.question,
            self.documents
        )

        self.assertIn(
            self.question,
            result["user_prompt"]
        )

    def test_prompt_contains_retrieved_context(self):
        result = self.builder.build(
            self.question,
            self.documents
        )

        self.assertIn(
            "18 working days",
            result["user_prompt"]
        )

    def test_source_citations_are_generated(self):
        result = self.builder.build(
            self.question,
            self.documents
        )

        self.assertIn("[S1]", result["user_prompt"])
        self.assertIn("[S2]", result["user_prompt"])

        self.assertEqual(len(result["sources"]), 2)

    def test_source_metadata_is_preserved(self):
        result = self.builder.build(
            self.question,
            self.documents
        )

        self.assertEqual(
            result["sources"][0]["source"],
            "04_Leave_Attendance_Policy.pdf"
        )

        self.assertEqual(
            result["sources"][0]["page"],
            1
        )

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            self.builder.build("", self.documents)

    def test_empty_documents_are_rejected(self):
        with self.assertRaises(ValueError):
            self.builder.build(self.question, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
