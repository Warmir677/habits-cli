"""Проверки замыканий."""
from datetime import date
from unittest import TestCase

from src.habits.factories import by_name, by_status, ranked, weekly


class FactoryTests(TestCase):
    """Окно, сортировка и фильтры."""

    def test_search(self):
        self.assertEqual(by_name("БЕ")([("Бег",), ("Сон",)]), [("Бег",)])

    def test_dates(self):
        days = {date(2026, 1, i) for i in [1, 2, 8, 9]}
        row = weekly(date(2026, 1, 8))([("А", 1, days)])[0]
        self.assertEqual((row["done"], row["percent"], row["left"]),
                         (2, 100, 0))

    def test_status(self):
        rows = [{"left": 0}, {"left": 1}]
        self.assertEqual(by_status("done")(rows), rows[:1])
        self.assertEqual(by_status("open")(rows), rows[1:])

    def test_sort(self):
        rows = [{"done": 1}, {"done": 3}]
        self.assertEqual(ranked("done")(rows), rows[::-1])
