import unittest

import helpers  # noqa: F401  (sets import path)

import factcheck

BANK = """## S-001: Scheduling automation
- what: Automated cleaning schedules for 12 properties.
- result: Cut admin from 5 hours to 30 minutes a week, a 10x drop, saving £1,200 a month and 40% of errors.
- when: 2025-06
- where: Cleaning business
"""


def keys(draft):
    return [f.raw for f in factcheck.unbacked(draft, BANK)]


class Backed(unittest.TestCase):
    def test_all_backed(self):
        self.assertEqual(keys("I automated 12 properties and cut admin from 5 hours to 30 minutes."), [])

    def test_money_formats_match(self):
        self.assertEqual(keys("Saved £1,200 monthly."), [])
        self.assertEqual(keys("Saved 1200 monthly."), [])  # same figure without currency/comma

    def test_suffixes(self):
        self.assertEqual(keys("A 10x improvement and 40% fewer errors."), [])

    def test_year_from_when_field(self):
        self.assertEqual(keys("Since 2025 I have built automations."), [])

    def test_list_numbering_ignored(self):
        self.assertEqual(keys("1. Faster\n2) Cheaper\n"), [])

    def test_ids_and_versions_ignored(self):
        self.assertEqual(keys("See S-001, built on Python3 and H2 notes."), [])

    def test_decimal_trailing_zero(self):
        bank_value = factcheck.figures("2.50x")[0].key
        self.assertEqual(bank_value, factcheck.figures("2.5x")[0].key)


class Unbacked(unittest.TestCase):
    def test_invented_percentage(self):
        self.assertEqual(keys("Grew revenue by 45%."), ["45%"])

    def test_different_suffix_is_different_claim(self):
        # The bank says "40%"; a bare "40 hours" is a different claim.
        self.assertEqual(keys("Saved 40 hours."), ["40"])
        self.assertEqual(keys("Saved 41%."), ["41%"])

    def test_invented_money(self):
        self.assertEqual(keys("Won a £50,000 contract."), ["£50,000"])

    def test_invented_multiplier(self):
        self.assertEqual(keys("Delivered 3x ROI."), ["3x"])

    def test_indian_units(self):
        self.assertEqual(keys("Offered 12 LPA."), ["12 LPA"])

    def test_line_numbers(self):
        found = factcheck.unbacked("fine line\nGrew 99% overnight", BANK)
        self.assertEqual(found[0].line, 2)


if __name__ == "__main__":
    unittest.main()
