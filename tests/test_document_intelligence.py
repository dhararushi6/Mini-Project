import unittest

from backend.app.services.document_intelligence.facts import extract_facts


class DocumentFactTests(unittest.TestCase):
    def get_facts(self, text):
        pages = [{"page_number": 1, "text": text}]
        return {
            item["field"]: item
            for item in extract_facts(text, pages)
        }

    def test_reads_the_main_details_from_a_receipt(self):
        text = (
            "Receipt\nCustomer: Ananya Rao\nSeller: ABC Electronics\n"
            "Order ID: ORD-12345\nDate: 15/11/2026\nAmount: Rs. 20,000\n"
            "Product not delivered."
        )
        facts = self.get_facts(text)

        self.assertEqual(facts["Customer / complainant"]["value"], "Ananya Rao")
        self.assertEqual(facts["Seller / opposite party"]["value"], "ABC Electronics")
        self.assertEqual(facts["Order / invoice ID"]["value"], "ORD-12345")
        self.assertEqual(facts["Amount(s)"]["value"], "20,000")
        self.assertIn("15/11/2026", facts["Dates mentioned"]["value"])
        self.assertIn("Non-delivery", facts["Possible issue (keyword-based)"]["value"])

    def test_finds_shop_name_even_when_receipt_has_no_seller_label(self):
        # This is the layout used in the sample PDF given for the project.
        text = (
            "[Page 1]\nSAMPLE RECEIPT\n"
            "DEMO DOCUMENT — All names, contact details and transaction details below are fictional.\n"
            "ABC Electronics\n"
            "12 Market Road, Bengaluru, Karnataka 560001\n"
            "Phone: 9876543210\nEmail: support@abcelectronics.example\n"
            "Invoice No: INV-2026-1048\nCustomer: Ananya Rao"
        )
        facts = self.get_facts(text)

        self.assertEqual(facts["Seller / opposite party"]["value"], "ABC Electronics")
        self.assertEqual(facts["Seller / opposite party"]["source_page"], 1)

    def test_explicit_seller_label_is_used_first(self):
        text = "ABC Electronics\nSeller: Different Vendor Ltd\nCustomer: Asha"
        facts = self.get_facts(text)

        self.assertEqual(facts["Seller / opposite party"]["value"], "Different Vendor Ltd")

    def test_does_not_make_up_a_seller_when_there_is_no_clue(self):
        text = "A document with no business name or labelled details."
        facts = self.get_facts(text)

        self.assertEqual(facts["Seller / opposite party"]["value"], "")
        self.assertIsNone(facts["Seller / opposite party"]["source_page"])

    def test_separates_item_delivery_subtotal_tax_and_total(self):
        text = (
            "Receipt\\nABC Electronics\\n"
            "Item Amount: Rs. 18,000.00\\n"
            "Delivery Charge: Rs. 2,000.00\\n"
            "Subtotal: Rs. 20,000.00\\n"
            "GST: Rs. 0.00\\n"
            "Total Paid: Rs. 20,000.00"
        )
        facts = self.get_facts(text)

        self.assertEqual(facts["Item amount"]["value"], "18,000.00")
        self.assertEqual(facts["Delivery charge"]["value"], "2,000.00")
        self.assertEqual(facts["Subtotal"]["value"], "20,000.00")
        self.assertEqual(facts["Tax amount"]["value"], "0.00")
        self.assertEqual(facts["Total paid"]["value"], "20,000.00")

    def test_amount_fields_remain_empty_when_no_amount_is_present(self):
        facts = self.get_facts("Receipt\\nCustomer: Ananya Rao")
        self.assertEqual(facts["Total paid"]["value"], "")
        self.assertEqual(facts["Amount(s)"]["value"], "")

    def test_page_number_is_returned_for_a_found_customer(self):
        text = "Customer: Ananya Rao"
        facts = self.get_facts(text)

        self.assertEqual(facts["Customer / complainant"]["source_page"], 1)


if __name__ == "__main__":
    unittest.main()
