# Трекер привычек

Пономарев Влад · ИТ-5-6 · ИКМ по Python, 1 семестр

Сколько раз за последние семь дней я выходил на прогулку? Сколько дней осталось до цели? Программа хранит отметки в локальном JSON и сравнивает каждую привычку с её недельной нормой.

## Быстрый старт

[Репозиторий проекта](https://github.com/Warmir677/habits-cli)

```sh
git clone https://github.com/Warmir677/habits-cli.git
cd habits-cli
```

Если вы получили ZIP, распакуйте его и откройте терминал в habits-cli. Нужен Python 3.11 или новее. Для самого трекера достаточно стандартной библиотеки. В Windows вместо python можно использовать py.

```sh
python main.py --help
python main.py --input data/input.json --output data/stats.json --mode stats --date 2026-12-20
python main.py --input data/input.json --output data/open.json --mode stats --status open --sort left --date 2026-12-20 --verbose
python main.py --input data/input.json --output data/next.json --mode mark --name Прогулка --date 2026-12-20
python main.py --input data/next.json --output data/summary.json --mode summary --date 2026-12-20
```

Первая команда анализа покажет три привычки. Вторая оставит зарядку и прогулку. Третья добавит прогулку в воскресенье. Последняя прочитает обновлённый дневник и покажет 2 достигнутые цели из 3. В Bash весь пример запускается командой `sh examples/demo_usage.sh`.

## Свой дневник

Создайте файл UTF-8 по образцу. Добавляйте привычки отдельными объектами внутри массива. У новой привычки можно оставить пустой массив dates.

```json
[
  {"name":"Прогулка","goal":4,"dates":["2026-12-15","2026-12-18","2026-12-19"]}
]
```

Названия уникальны без учёта регистра. Цель — целое число от 1 до 7. Повтор даты не увеличивает результат. Отчёт охватывает дату окончания и шесть предыдущих дней. Процент выполнения ограничен 100%, фактическое число дней сохраняется.

| Аргумент | Назначение |
|---|---|
| --input | Обязательный путь к дневнику |
| --output | Обязательный путь результата, отличный от входа. Существующий результат заменяется |
| --mode | Обязательный режим mark (дневник), stats (привычки), summary (сводка) |
| --date | ГГГГ-ММ-ДД, по умолчанию сегодня |
| --name | Для mark обязательно точное имя, для отчётов возможна часть названия |
| --status | В отчётах all, open или done. Сводка считается после фильтра |
| --sort | Для stats по убыванию percent, left или done |
| --verbose | Включить DEBUG в терминале и data/app.log |
| --help | Справка |

Для следующей отметки подавайте результат mark на вход и выбирайте другое имя выхода. Файлы stats и summary предназначены для просмотра. Коды завершения — 0 успех, 1 ошибка данных, чтения или журнала, 2 неверные аргументы, 3 ошибка записи результата.

## Структура и проверка

main.py запускает src/habits/cli.py. В пакете analyzers хранит модель, factories создаёт фильтры, pipeline связывает этапы, decorators измеряет вызовы, logger.py ведёт журнал. В data лежит образец, в tests проверки, в examples сценарий запуска. Результаты приведены в REPORT.md.

```sh
python -m unittest discover
python -m pip install -r requirements.txt
python -m coverage run -m unittest discover
python -m coverage report -m
python benchmark.py
git log --oneline --graph --all
```

Для измерения покрытия нужен coverage. Порог 70% задан в .coveragerc. Историю разработки и слияния веток feature/core и feature/cli показывает последняя команда.
