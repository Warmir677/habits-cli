"""Независимые этапы обработки списка."""


def by_name(query):
    """Искать часть названия без учёта регистра."""
    key = query.casefold()
    return lambda rows: [r for r in rows if key in r[0].casefold()]


def weekly(end):
    """Подсчитать дни выполнения за неделю включительно."""
    if end.toordinal() < 7:
        raise ValueError("До выбранной даты меньше семи дней")
    week = {end.fromordinal(end.toordinal() - i) for i in range(7)}

    def compute(rows):
        result = []
        for name, goal, dates in rows:
            done = len(week & dates)
            result.append(dict(name=name, goal=goal, done=done,
                               left=max(0, goal - done),
                               percent=min(100, round(100 * done / goal, 1))))
        return result

    return compute


def by_status(status):
    """Отобрать достигнутые или открытые цели."""
    def select(rows):
        if status == "all":
            return rows
        return [r for r in rows if (r["left"] == 0) == (status == "done")]

    return select


def ranked(field):
    """Упорядочить по убыванию выбранного показателя."""
    return lambda rows: sorted(rows, key=lambda r: r[field], reverse=True)
