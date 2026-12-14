import unittest

from src.rag.citation_manager import CitationManager


class TestCitationManager(unittest.TestCase):

    def setUp(self):
        self.manager = CitationManager()

        self.sources = [
            {
                "source_id": "S1",
                "source": "04_Leave_Attendance_Policy.pdf",
                "page": 1
            },
            {
                "source_id": "S2",
                "source": "04_Leave_Attendance_Policy.pdf",
                "page": 2
            }
        ]

    def test_valid_citation_is_mapped(self):
        result = self.manager.process(
            "Annual leave is 18 days [S1].",
            self.sources
        )

        self.assertEqual(len(result["citations"]), 1)
        self.assertEqual(
            result["citations"][0]["source_id"],
            "S1"
        )
        self.assertEqual(
            result["citations"][0]["page"],
            1
        )

    def test_multiple_citations_are_mapped(self):
        result = self.manager.process(
            "Annual leave is 18 days [S1]. Sick leave is 8 days [S2].",
            self.sources
        )

        self.assertEqual(
            result["cited_source_ids"],
            ["S1", "S2"]
        )
        self.assertEqual(len(result["citations"]), 2)

    def test_duplicate_citations_are_deduplicated(self):
        result = self.manager.process(
            "The policy states 18 days [S1]. This is confirmed [S1].",
            self.sources
        )

        self.assertEqual(
            result["cited_source_ids"],
            ["S1"]
        )
        self.assertEqual(len(result["citations"]), 1)

    def test_unknown_citation_is_flagged(self):
        result = self.manager.process(
            "The policy provides 18 days [S9].",
            self.sources
        )

        self.assertEqual(result["invalid_citations"], ["S9"])
        self.assertFalse(result["has_citations"])

    def test_missing_citation_is_flagged(self):
        result = self.manager.process(
            "The policy provides 18 working days.",
            self.sources
        )

        self.assertTrue(result["missing_citations"])
        self.assertEqual(result["citations"], [])

    def test_original_answer_is_preserved(self):
        answer = "Annual leave is 18 days [S1]."

        result = self.manager.process(answer, self.sources)

        self.assertEqual(result["answer"], answer)

    def test_empty_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.process("", self.sources)

    def test_invalid_source_metadata_is_ignored(self):
        sources = [
            {
                "source_id": "INVALID",
                "source": "unknown.pdf",
                "page": 1
            },
            {
                "source_id": "S1",
                "source": "04_Leave_Attendance_Policy.pdf",
                "page": 1
            }
        ]

        result = self.manager.process(
            "Annual leave is 18 days [S1].",
            sources
        )

        self.assertEqual(len(result["citations"]), 1)
        self.assertEqual(
            result["citations"][0]["source"],
            "04_Leave_Attendance_Policy.pdf"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
