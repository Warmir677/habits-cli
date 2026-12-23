"""Проверки дневника."""
from datetime import date
from unittest import TestCase

from src.habits import Tracker


class DiaryTests(TestCase):
    """Входные данные и отметки."""

    def setUp(self):
        self.row = dict(name="Бег", goal=2, dates=["2024-02-29"] * 2)

    def test_json(self):
        self.assertEqual(len(Tracker.from_json("[]")), 0)

    def test_file(self):
        self.assertEqual(len(Tracker.from_file("data/input.json")), 3)

    def test_missing(self):
        with self.assertRaises(FileNotFoundError):
            Tracker.from_file("data/missing-file.json")

    def test_duplicates(self):
        tracker = Tracker([self.row])
        self.assertFalse(tracker.mark("бег", date(2024, 2, 29)))
        self.assertEqual(tracker.export()[0]["dates"], ["2024-02-29"])

    def test_new(self):
        tracker = Tracker([self.row])
        self.assertTrue(tracker.mark("Бег", date(2024, 3, 1)))
        self.assertEqual(len(tracker.export()[0]["dates"]), 2)

    def test_invalid(self):
        for rows in ({}, [1], [{}], [self.row] * 2,
                     [dict(self.row, dates=None)],
                     [dict(self.row, dates=["2023-02-29"])]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                Tracker(rows)

    def test_goal(self):
        for value in (0, 8, True, 2.5):
            with self.assertRaises(ValueError):
                Tracker([dict(self.row, goal=value)])
