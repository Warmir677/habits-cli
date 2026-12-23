#!/bin/sh
set -eu
python main.py --input data/input.json --output data/stats.json --mode stats --date 2026-12-20
python main.py --input data/input.json --output data/open.json --mode stats --status open --sort left --date 2026-12-20 --verbose
python main.py --input data/input.json --output data/next.json --mode mark --name Прогулка --date 2026-12-20
python main.py --input data/next.json --output data/summary.json --mode summary --date 2026-12-20
