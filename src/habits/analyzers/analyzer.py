"""Проверка и хранение дневника."""
import json
from datetime import date
from pathlib import Path


def parse_day(value):
    """Проверить дату и строгое написание YYYY-MM-DD."""
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Ожидается дата ГГГГ-ММ-ДД")
    return date.fromisoformat(value)


class Tracker:
    """Хранит уникальные даты каждой привычки."""

    def __init__(self, rows):
        if not isinstance(rows, list):
            raise ValueError("Нужен массив JSON")
        self._items = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Каждая привычка должна быть объектом")
            name, goal, days = map(row.get, ("name", "goal", "dates"))
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Укажите название привычки")
            name = name.strip()
            if name.casefold() in self._items:
                raise ValueError(f"Повтор названия: {name}")
            if type(goal) is not int or not 1 <= goal <= 7:
                raise ValueError("Цель должна быть целым числом от 1 до 7")
            if not isinstance(days, list):
                raise ValueError("Нужен список дат")
            self._items[name.casefold()] = (name, goal,
                                           frozenset(map(parse_day, days)))

    @classmethod
    def from_json(cls, text):
        """Создать трекер из строки JSON."""
        return cls(json.loads(text))

    @classmethod
    def from_file(cls, path):
        """Загрузить дневник из файла UTF-8."""
        return cls(json.loads(Path(path).read_text(encoding="utf-8-sig")))

    def __len__(self):
        return len(self._items)

    def __str__(self):
        return f"Привычек: {len(self)}"

    def __iter__(self):
        for name, goal, days in self._items.values():
            yield name, goal, days

    def mark(self, name, day):
        """Добавить отметку. Повтор возвращает False."""
        item = self._items.get(name.strip().casefold())
        if item is None:
            raise ValueError(f"Привычка не найдена: {name}")
        if day in item[2]:
            return False
        self._items[item[0].casefold()] = (item[0], item[1], item[2] | {day})
        return True

    def export(self):
        """Вернуть записи для сохранения в JSON."""
        return [dict(name=n, goal=g, dates=sorted(map(str, days)))
                for n, g, days in self]
