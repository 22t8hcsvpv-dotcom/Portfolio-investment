#!/bin/bash

# Navigate to the directory where the script is located
cd "$(dirname "$0")"

echo "========================================" >> daily_run.log
echo "Running Trading Bot Simulator: $(date)" >> daily_run.log
echo "========================================" >> daily_run.log

# Run the python script and append output to log
python main.py >> daily_run.log 2>&1

echo "Run finished: $(date)" >> daily_run.log
echo "" >> daily_run.log
