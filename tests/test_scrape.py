import unittest

from scrape import normalize


class NormalizeTests(unittest.TestCase):
    def test_sorts_and_limits_alerts(self):
        payload = {
            "features": [
                {"id": "older", "properties": {"id": "older", "sent": "2026-01-01"}},
                {"id": "newer", "properties": {"id": "newer", "sent": "2026-02-01", "event": "Wind"}},
            ]
        }
        result = normalize(payload)
        self.assertEqual([item["id"] for item in result["alerts"]], ["newer", "older"])
        self.assertEqual(result["alerts"][0]["event"], "Wind")

    def test_rejects_unexpected_response(self):
        with self.assertRaisesRegex(ValueError, "features list"):
            normalize({})


if __name__ == "__main__":
    unittest.main()
