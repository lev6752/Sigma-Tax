import unittest
from app.calculations import simple_interest, monthly_capitalized_interest

class DepositCalculationTests(unittest.TestCase):
    def test_simple_interest(self):
        self.assertAlmostEqual(simple_interest(100000, 12, 6), 6000)

    def test_monthly_capitalization_exceeds_simple_interest(self):
        simple = simple_interest(100000, 12, 12)
        capitalized = monthly_capitalized_interest(100000, 12, 12)
        self.assertGreater(capitalized, simple)

    def test_rejects_non_positive_principal(self):
        with self.assertRaises(ValueError):
            simple_interest(0, 10, 6)

if __name__ == "__main__":
    unittest.main()
