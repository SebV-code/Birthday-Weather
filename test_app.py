"""Date selection: year, month, day without a calendar widget."""

import unittest
from streamlit.testing.v1 import AppTest
from weather import latest_available


class DateSelectionTests(unittest.TestCase):
    def app(self):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox), 3)
        self.assertEqual(len(app.date_input), 0)
        self.assertEqual([x.label for x in app.selectbox],
                         ["Année de naissance", "Mois de naissance", "Jour de naissance"])
        return app

    def test_1940_and_leap_day(self):
        app = self.app()
        self.assertIn("1940", app.selectbox[0].options)
        app = app.selectbox[0].set_value(1940).run()
        app = app.selectbox[1].set_value(2).run()
        self.assertFalse(app.exception)
        self.assertIn("29", app.selectbox[2].options)
        app = app.selectbox[2].set_value(29).run()
        self.assertEqual([x.value for x in app.selectbox], [1940, 2, 29])

    def test_non_leap_february(self):
        app = self.app()
        app = app.selectbox[0].set_value(1941).run()
        app = app.selectbox[1].set_value(2).run()
        self.assertNotIn("29", app.selectbox[2].options)

    def test_recent_data_cutoff(self):
        app = self.app()
        cutoff = latest_available()
        app = app.selectbox[0].set_value(cutoff.year).run()
        if cutoff.month < 12:
            self.assertNotIn(str(cutoff.month + 1), app.selectbox[1].options)
        app = app.selectbox[1].set_value(cutoff.month).run()
        self.assertEqual(int(app.selectbox[2].options[-1]), cutoff.day)


if __name__ == "__main__":
    unittest.main()
