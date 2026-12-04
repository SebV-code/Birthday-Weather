"""Regression: choosing 1940 must not require scrolling the calendar decades."""

from datetime import date
import unittest
from streamlit.testing.v1 import AppTest


class DateSelectionTests(unittest.TestCase):
    def test_year_1940_is_explicitly_selectable(self):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        self.assertFalse(app.exception)
        years = app.selectbox[0]
        self.assertIn("1940", years.options)
        app = years.set_value(1940).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.date_input[0].value, date(1940, 1, 1))


if __name__ == "__main__":
    unittest.main()
