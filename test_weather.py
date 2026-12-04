import json
from datetime import date
import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from weather import describe, get_weather, latest_available


class Response:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def read(self, *_):
        return json.dumps(self.value).encode()


class WeatherTests(unittest.TestCase):
    def test_api_query_and_result(self):
        def opener(url, timeout):
            args = parse_qs(urlsplit(url).query)
            self.assertEqual(args["start_date"], ["1990-06-15"])
            self.assertEqual(args["end_date"], ["1990-06-15"])
            self.assertEqual(args["timezone"], ["Europe/Paris"])
            self.assertEqual(args["models"], ["era5"])
            self.assertEqual(timeout, 20)
            return Response({"daily": {"time": ["1990-06-15"], "weather_code": [3]}})
        result = get_weather(48.85, 2.35, date(1990, 6, 15), opener=opener)
        self.assertEqual(result["weather_code"], 3)
        self.assertIsNone(result["precipitation_sum"])
        self.assertEqual(describe(3), "Couvert")

    def test_old_and_future_dates(self):
        for day in (date(1939, 12, 31), date(2026, 12, 2)):
            with self.assertRaises(ValueError):
                get_weather(48, 2, day, today=date(2026, 12, 4))
        self.assertEqual(latest_available(date(2026, 12, 4)), date(2026, 11, 29))

    def test_outside_bounds(self):
        with self.assertRaises(ValueError):
            get_weather(52, 2, date(1990, 1, 1))

    def test_empty_day(self):
        with self.assertRaises(RuntimeError):
            get_weather(48, 2, date(1990, 1, 1), opener=lambda *_args, **_kw: Response({"daily": {"time": []}}))

    def test_api_error(self):
        with self.assertRaises(RuntimeError):
            get_weather(48, 2, date(1990, 1, 1), opener=lambda *_args, **_kw: Response({"error": True}))


if __name__ == "__main__":
    unittest.main()
