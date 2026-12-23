"""Наблюдение за работой конвейера."""
import logging
from functools import wraps
from time import perf_counter

log = logging.getLogger("habits")


def log_calls(func):
    """Записать имя вызываемой функции."""
    @wraps(func)
    def wrapped(*args, **kwargs):
        log.debug("Вызов %s", func.__qualname__)
        return func(*args, **kwargs)
    return wrapped


def count_calls(func):
    """Считать запуски с момента импорта модуля."""
    @wraps(func)
    def wrapped(*args, **kwargs):
        wrapped.calls += 1
        return func(*args, **kwargs)
    wrapped.calls = 0
    return wrapped


def measure_time(func):
    """Записать время выполнения даже при исключении."""
    @wraps(func)
    def wrapped(*args, **kwargs):
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            log.debug("Время %.6f с", perf_counter() - start)
    return wrapped
