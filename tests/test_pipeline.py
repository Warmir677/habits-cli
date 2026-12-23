"""Проверки интеграции."""
import json
import logging
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from src.habits import Pipeline
from main import main


class IntegrationTests(TestCase):
    """Проверка команд в отдельной временной папке."""

    def setUp(self):
        text = Path("data/input.json").read_text(encoding="utf-8")
        self.enterContext(chdir(self.enterContext(TemporaryDirectory())))
        Path("in").write_text(text, encoding="utf-8")
        self.args = "--input in --output out --date 2026-12-20 --mode".split()

    def tearDown(self):
        logger = logging.getLogger("habits")
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()

    def invoke(self, command):
        """Запустить команду и прочитать результат."""
        self.assertEqual(main(self.args + command.split()), 0)
        return json.loads(Path("out").read_text(encoding="utf-8"))

    def test_pipeline(self):
        before = Pipeline.__call__.calls
        self.assertEqual(Pipeline(lambda x: x + 1, lambda x: x * 2)(3), 8)
        self.assertEqual(Pipeline.__call__.calls, before + 1)

    def test_stats(self):
        self.assertEqual(self.invoke("stats --verbose")[1]["left"], 1)
        self.assertIn("DEBUG",
                      Path("data/app.log").read_text(encoding="utf-8"))

    def test_summary(self):
        self.assertEqual(self.invoke("summary")["share"], 33.3)

    def test_empty(self):
        Path("in").write_text("[]")
        self.assertEqual(self.invoke("summary")["share"], 0)

    def test_mark(self):
        rows = self.invoke("mark --name Прогулка")
        self.assertIn("2026-12-20", rows[1]["dates"])

    def test_bad_json(self):
        Path("in").write_text("{")
        self.assertEqual(main(self.args + ["stats"]), 1)

    def test_bad_path(self):
        Path("out").mkdir()
        self.assertEqual(main(self.args + ["summary"]), 3)

    def test_overwrite(self):
        with self.assertRaises(SystemExit) as exc:
            main(self.args + ["stats", "--output", "in"])
        self.assertEqual(exc.exception.code, 2)
