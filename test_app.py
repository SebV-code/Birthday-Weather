"""Tablet-friendly date entry and validation."""

import unittest
from datetime import date, timedelta
from streamlit.testing.v1 import AppTest
from weather import latest_available, parse_birthdate


class DateEntryTests(unittest.TestCase):
    def test_leap_day_and_boundaries(self):
        self.assertEqual(parse_birthdate("29/02/1940"), date(1940, 2, 29))
        self.assertEqual(parse_birthdate(" 01/01/1940 "), date(1940, 1, 1))
        self.assertEqual(parse_birthdate(latest_available().strftime("%d/%m/%Y")), latest_available())

    def test_reject_invalid_dates(self):
        for value in ("31/02/1980", "29/02/1941", "12-05-1980", "abc", "1/1/1980",
                      "31/12/1939", (latest_available() + timedelta(days=1)).strftime("%d/%m/%Y")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_birthdate(value)

    def test_single_text_field_replaces_three_menus(self):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.text_input), 1)
        self.assertEqual(app.text_input[0].label, "Date de naissance")
        self.assertEqual(len(app.selectbox), 0)
        self.assertTrue(app.button[0].disabled)
        app = app.text_input[0].set_value("29/02/1940").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input[0].value, "29/02/1940")
        self.assertTrue(app.button[0].disabled)  # pas encore de lieu choisi

    def test_invalid_date_is_explained(self):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        app = app.text_input[0].set_value("31/02/1980").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.error)
        self.assertTrue(app.button[0].disabled)


if __name__ == "__main__":
    unittest.main()
