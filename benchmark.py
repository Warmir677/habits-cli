"""Сравнение режимов без дискового ввода и вывода."""
import cProfile
import logging
import pstats
from datetime import date, timedelta
from timeit import repeat

from src.habits import Tracker
from src.habits.cli import arguments, process


def benchmark():
    """Проверить эквивалентность и измерить медианное время."""
    logging.disable(logging.INFO)
    end = date(2026, 12, 20)
    start = end - timedelta(days=6)
    days = [str(end - timedelta(days=i)) for i in range(365)]
    rows = [dict(name=str(i), goal=5, dates=days) for i in range(100)]
    tracker = Tracker(rows)
    week = {end - timedelta(days=i) for i in range(7)}
    history = [dates for _, _, dates in tracker]

    def scan():
        return [sum(start <= d <= end for d in dates) for dates in history]

    def intersect():
        return [len(week & dates) for dates in history]

    assert scan() == intersect()
    tasks = {"scan": scan, "intersect": intersect}
    for mode in ("stats", "summary", "mark"):
        args = arguments(["--mode", mode, "--input", "a", "--output", "b",
                          "--date", str(end), "--name", "0" if mode == "mark"
                          else ""])
        tasks[mode] = lambda a=args: process(tracker, a)
    for name, task in tasks.items():
        times = repeat(task, number=5, repeat=5)
        print(f"{name:10} {sorted(times)[2] * 200:.4f} ms")
    profiler = cProfile.Profile()
    for _ in range(100):
        profiler.runcall(tasks["stats"])
    pstats.Stats(profiler).strip_dirs().sort_stats("cumulative").print_stats(5)


if __name__ == "__main__":
    benchmark()
