#!/usr/bin/env bash
set -euo pipefail

python3 main.py --help
python3 main.py --input data/input.json --output data/output.json --mode process --day Mon -v
python3 main.py --input data/input.json --output data/output.json --mode analyze --room 101
python3 main.py --input data/input.json --output data/output.json --mode stats --min-duration 60
