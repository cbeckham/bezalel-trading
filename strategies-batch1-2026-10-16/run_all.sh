#!/bin/bash
set -e; cd "$(dirname "$0")/code"; python3 data.py; python3 run_all.py; python3 make_cards.py
