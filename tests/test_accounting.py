import unittest

from app import build_summary, load_records


class AccountingSummaryTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"entity": "JDG", "kind": "receivable", "currency": "PLN", "amount": 100},
            {"entity": "JDG", "kind": "payable", "currency": "PLN", "amount": 25},
            {"entity": "Co Ltd", "kind": "receivable", "currency": "THB", "amount": 500},
            {"entity": "Co Ltd", "kind": "missing_material", "currency": "THB", "amount": 0},
        ]

    def test_entities_are_isolated(self):
        summary = build_summary(self.records)
        self.assertEqual([entity["entity"] for entity in summary["entities"]], ["JDG", "Co Ltd"])
        self.assertEqual(summary["entities"][0]["currency_totals"]["PLN"]["receivable"], 100)
        self.assertNotIn("THB", summary["entities"][0]["currency_totals"])

    def test_currencies_are_not_combined(self):
        summary = build_summary(self.records)
        self.assertEqual(summary["entities"][1]["currency_totals"]["THB"]["receivable"], 500)
        self.assertEqual(summary["entities"][1]["currency_totals"]["THB"]["missing_materials"], 1)
        self.assertIn("explicit FX rate and date", summary["currency_note"])


    def test_synthetic_fixture_contains_all_three_legal_entities(self):
        records = load_records()
        by_entity = {item["entity"]: item for item in build_summary(records)["entities"]}
        self.assertEqual(set(by_entity), {
            "Feigin Electric Andrii Charnosh - JDG Polska",
            "Feigin Electric Sp. z o.o.",
            "Feigin Electric Co Ltd - Tajlandia",
        })
        self.assertTrue(all(record["source"] == "synthetic_demo_data" for record in records))
        self.assertTrue(all(record["verification_status"] != "verified" for record in records))

    def test_jdg_and_sp_zoo_totals_remain_separate_in_pln(self):
        records = load_records()
        by_entity = {item["entity"]: item for item in build_summary(records)["entities"]}
        jdg = by_entity["Feigin Electric Andrii Charnosh - JDG Polska"]
        sp = by_entity["Feigin Electric Sp. z o.o."]
        thailand = by_entity["Feigin Electric Co Ltd - Tajlandia"]
        self.assertEqual(jdg["currency_totals"]["PLN"]["receivable"], 12000)
        self.assertEqual(jdg["currency_totals"]["PLN"]["payable"], 3000)
        self.assertEqual(sp["currency_totals"]["PLN"]["receivable"], 4200)
        self.assertEqual(sp["currency_totals"]["PLN"]["payable"], 1300)
        self.assertEqual(sp["currency_totals"]["PLN"]["missing_materials"], 1)
        self.assertNotIn("THB", sp["currency_totals"])
        self.assertEqual(thailand["currency_totals"]["THB"]["receivable"], 85000)
        self.assertNotIn("PLN", thailand["currency_totals"])



if __name__ == "__main__":
    unittest.main()