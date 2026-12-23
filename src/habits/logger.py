"""Журнал приложения."""
import logging
from pathlib import Path

LOG = Path("data/app.log")


def setup_logging(verbose=False):
    """Настроить консоль и дозапись журнала."""
    logger = logging.getLogger("habits")
    logger.propagate = False
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()
    logger.addHandler(logging.StreamHandler())
    LOG.parent.mkdir(exist_ok=True)
    file = logging.FileHandler(LOG, mode="a", encoding="utf-8")
    file.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(file)
