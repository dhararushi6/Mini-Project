import unittest

from backend.app.services.document_intelligence.facts import extract_facts


class FactExtractionTests(unittest.TestCase):
    def test_extracts_labelled_fields_amount_date_and_issue(self):
        text = (
            "Receipt\nCustomer: Ananya Rao\nSeller: ABC Electronics\n"
            "Order ID: ORD-12345\nDate: 15/11/2026\nAmount: Rs. 20,000\n"
            "Product not delivered."
        )
        pages = [{"page_number": 1, "text": text}]
        facts = {item["field"]: item for item in extract_facts(text, pages)}

        self.assertEqual(facts["Customer / complainant"]["value"], "Ananya Rao")
        self.assertEqual(facts["Seller / opposite party"]["value"], "ABC Electronics")
        self.assertEqual(facts["Order / invoice ID"]["value"], "ORD-12345")
        self.assertEqual(facts["Amount(s)"]["value"], "20,000")
        self.assertIn("15/11/2026", facts["Dates mentioned"]["value"])
        self.assertIn("Non-delivery", facts["Possible issue (keyword-based)"]["value"])
        self.assertEqual(facts["Customer / complainant"]["source_page"], 1)

    def test_missing_fields_are_blank_not_guessed(self):
        facts = {item["field"]: item for item in extract_facts(
            "A document with no labelled details.",
            [{"page_number": 1, "text": "A document with no labelled details."}],
        )}
        self.assertEqual(facts["Customer / complainant"]["value"], "")
        self.assertIsNone(facts["Customer / complainant"]["source_page"])


if __name__ == "__main__":
    unittest.main()
