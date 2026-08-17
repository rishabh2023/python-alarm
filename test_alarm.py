#!/usr/bin/env python3
"""Unit tests for the pure alarm logic (parse_time, next_occurrence)."""

import unittest
from datetime import datetime

from alarm import parse_time, next_occurrence, due_alarms


class TestParseTime(unittest.TestCase):
    def test_valid_times(self):
        self.assertEqual(parse_time("07:30"), (7, 30))
        self.assertEqual(parse_time("15:45"), (15, 45))
        self.assertEqual(parse_time("23:45"), (23, 45))

    def test_boundary_midnight(self):
        self.assertEqual(parse_time("00:00"), (0, 0))

    def test_boundary_last_minute(self):
        self.assertEqual(parse_time("23:59"), (23, 59))

    def test_invalid_minute_60(self):
        with self.assertRaises(ValueError):
            parse_time("15:60")

    def test_invalid_minute_61(self):
        with self.assertRaises(ValueError):
            parse_time("15:61")

    def test_invalid_hour_24(self):
        with self.assertRaises(ValueError):
            parse_time("24:00")

    def test_invalid_format_no_colon(self):
        with self.assertRaises(ValueError):
            parse_time("0730")

    def test_invalid_format_non_digit(self):
        with self.assertRaises(ValueError):
            parse_time("ab:cd")

    def test_invalid_negative(self):
        with self.assertRaises(ValueError):
            parse_time("-1:00")


class TestNextOccurrence(unittest.TestCase):
    def test_time_later_today(self):
        now = datetime(2026, 8, 17, 10, 0)
        result = next_occurrence(15, 45, now)
        self.assertEqual(result, datetime(2026, 8, 17, 15, 45))

    def test_time_already_passed_rolls_to_tomorrow(self):
        now = datetime(2026, 8, 17, 16, 0)
        result = next_occurrence(15, 45, now)
        self.assertEqual(result, datetime(2026, 8, 18, 15, 45))

    def test_exact_now_rolls_to_tomorrow(self):
        # A time equal to now has effectively passed -> tomorrow.
        now = datetime(2026, 8, 17, 9, 30)
        result = next_occurrence(9, 30, now)
        self.assertEqual(result, datetime(2026, 8, 18, 9, 30))

    def test_midnight_rollover(self):
        now = datetime(2026, 8, 17, 23, 59)
        result = next_occurrence(0, 0, now)
        self.assertEqual(result, datetime(2026, 8, 18, 0, 0))

    def test_boundary_2359_later_today(self):
        now = datetime(2026, 8, 17, 8, 0)
        result = next_occurrence(23, 59, now)
        self.assertEqual(result, datetime(2026, 8, 17, 23, 59))


class TestDueAlarms(unittest.TestCase):
    def _alarm(self, id, fire_at):
        return {"id": id, "time": "07:30", "label": "", "fire_at": fire_at.isoformat()}

    def test_returns_only_past_or_now(self):
        now = datetime(2026, 8, 17, 10, 0)
        past = self._alarm(1, datetime(2026, 8, 17, 9, 0))
        exactly_now = self._alarm(2, now)
        future = self._alarm(3, datetime(2026, 8, 17, 11, 0))
        due = due_alarms([past, exactly_now, future], now)
        self.assertEqual([a["id"] for a in due], [1, 2])

    def test_none_due(self):
        now = datetime(2026, 8, 17, 8, 0)
        future = self._alarm(1, datetime(2026, 8, 17, 9, 0))
        self.assertEqual(due_alarms([future], now), [])


if __name__ == "__main__":
    unittest.main()
