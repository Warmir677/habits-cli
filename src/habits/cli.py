"""Команды трекера."""
import argparse
import json
import logging
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from . import Pipeline, Tracker
from .analyzers import parse_day
from .factories import by_name, by_status, ranked, weekly
from .logger import LOG, setup_logging

log = logging.getLogger("habits")


def arguments(argv):
    """Разобрать параметры командной строки."""
    p = argparse.ArgumentParser(description="Трекер привычек за семь дней")
    p.add_argument("--input", type=Path, required=True, help="Дневник JSON")
    p.add_argument("--output", type=Path, required=True, help="Выходной JSON")
    p.add_argument("--mode", required=True,
                   choices=["mark", "stats", "summary"],
                   help="Отметка, цели или итог")
    p.add_argument("--date", type=parse_day, default=date.today(),
                   help="Дата отметки или конец периода (ГГГГ-ММ-ДД)")
    p.add_argument("--name", default="", help="Название или часть для поиска")
    p.add_argument("--status", choices=["all", "done", "open"], default="all",
                   help="Все цели, достигнутые или открытые")
    p.add_argument("--sort", choices=["percent", "left", "done"],
                   default="percent", help="Сортировка stats по убыванию")
    p.add_argument("--verbose", action="store_true", help="Подробный журнал")
    a = p.parse_args(argv)
    if a.mode == "mark" and not a.name.strip():
        p.error("Для отметки нужно --name")
    if a.input.resolve() == a.output.resolve():
        p.error("Укажите другой путь для результата")
    if LOG.resolve() in (a.input.resolve(), a.output.resolve()):
        p.error("Путь журнала зарезервирован")
    return a


def process(tracker, args):
    """Вернуть обновлённый дневник, таблицу или сводку."""
    if args.mode == "mark":
        if not tracker.mark(args.name, args.date):
            log.warning("Этот день уже отмечен")
        return tracker.export()
    rows = Pipeline(by_name(args.name), weekly(args.date),
                    by_status(args.status), ranked(args.sort))(tracker)
    if not rows:
        log.warning("Нет подходящих привычек")
    if args.mode == "stats":
        for row in rows:
            log.info("%s: %d из %d, осталось %d", row["name"], row["done"],
                     row["goal"], row["left"])
        return rows
    reached = sum(r["left"] == 0 for r in rows)
    log.info("Достигнуто целей: %d из %d", reached, len(rows))
    return dict(total=len(rows), reached=reached,
                share=round(100 * reached / len(rows), 1) if rows else 0)


def save(path, result):
    """Заменить результат только после успешной записи."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        tmp = Path(temp.name)
    try:
        tmp.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def main(argv=None):
    """Вернуть код завершения для командной строки."""
    try:
        args = arguments(argv)
        setup_logging(args.verbose)
        tracker = Tracker.from_file(args.input)
        log.debug("%s", tracker)
        result = process(tracker, args)
    except (ValueError, OSError, RecursionError) as error:
        log.error("Ошибка чтения или данных: %s", error)
        return 1
    try:
        save(args.output, result)
    except OSError as error:
        log.error("Ошибка записи: %s", error)
        return 3
    log.info("Записано: %s", args.output)
    return 0
