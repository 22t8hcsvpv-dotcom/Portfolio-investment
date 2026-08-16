#!/bin/bash

# Navigate to the directory where the script is located
cd "$(dirname "$0")"

echo "========================================" >> weekly_report.log
echo "Generating Weekly Performance Report: $(date)" >> weekly_report.log
echo "========================================" >> weekly_report.log

# Run the analyzer script
python analyzer.py >> weekly_report.log 2>&1

echo "Report generated successfully: $(date)" >> weekly_report.log
echo "Check 'historical_performance_report.md' and 'expected_performance_report.md'." >> weekly_report.log
echo "" >> weekly_report.log
