"""Конвейер анализа привычек."""
from ..decorators import count_calls, log_calls, measure_time


class Pipeline:
    """Передаёт результат одного этапа следующему."""

    def __init__(self, *steps):
        self._steps = steps

    @count_calls
    @log_calls
    @measure_time
    def __call__(self, rows):
        for step in self._steps:
            rows = step(rows)
        return rows
