import unittest

from src.rag.fallback_handler import FallbackHandler


class TestFallbackHandler(unittest.TestCase):

    def setUp(self):
        self.handler = FallbackHandler(max_distance=0.65)

    def test_empty_documents_trigger_fallback(self):
        result = self.handler.evaluate([])

        self.assertFalse(result["can_answer"])
        self.assertIsNone(result["best_distance"])

    def test_relevant_documents_are_accepted(self):
        documents = [
            {"text": "Relevant passage", "distance": 0.2869},
            {"text": "Another passage", "distance": 0.4320}
        ]

        result = self.handler.evaluate(documents)

        self.assertTrue(result["can_answer"])
        self.assertAlmostEqual(result["best_distance"], 0.2869)

    def test_irrelevant_documents_trigger_fallback(self):
        documents = [
            {"text": "Unrelated passage", "distance": 0.82},
            {"text": "Another unrelated passage", "distance": 0.91}
        ]

        result = self.handler.evaluate(documents)

        self.assertFalse(result["can_answer"])
        self.assertEqual(
            result["reason"],
            "Retrieved passages did not meet the relevance threshold."
        )

    def test_nearest_relevant_passage_is_used(self):
        documents = [
            {"distance": 0.70},
            {"distance": 0.40},
            {"distance": 0.90}
        ]

        result = self.handler.evaluate(documents)

        self.assertTrue(result["can_answer"])
        self.assertAlmostEqual(result["best_distance"], 0.40)

    def test_missing_distances_trigger_fallback(self):
        documents = [
            {"text": "Passage without distance"}
        ]

        result = self.handler.evaluate(documents)

        self.assertFalse(result["can_answer"])
        self.assertIsNone(result["best_distance"])

    def test_fallback_response_is_available(self):
        message = self.handler.create_response()

        self.assertIn("could not find sufficiently relevant", message)

    def test_invalid_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            FallbackHandler(max_distance=-1)

    def test_non_finite_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            FallbackHandler(max_distance=float("nan"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
