#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  FleetFlow Test Runner
#  Usage:
#    ./run_tests.sh              → run all tests
#    ./run_tests.sh vehicles     → run only vehicle tests
#    ./run_tests.sh drivers      → run only driver tests
#    ./run_tests.sh customers    → run only customer tests
#    ./run_tests.sh deliveries   → run only delivery tests
#    ./run_tests.sh notifications → run only notification tests
# ─────────────────────────────────────────────────────────────

set -e

echo ""
echo "======================================"
echo "  FleetFlow API Test Suite"
echo "======================================"
echo ""

# Install dependencies quietly if not already present
pip install -r requirements.txt -q

RESOURCE=$1

if [ -z "$RESOURCE" ]; then
    echo "Running ALL tests..."
    echo ""
    pytest tests/ -v --tb=short
else
    echo "Running tests for: $RESOURCE"
    echo ""
    pytest tests/test_${RESOURCE}.py -v --tb=short
fi
