#!/bin/bash
# Finish the remaining cases, then repeat the 3 runs that had a flaky test, one at a time.
cd "$(dirname "$0")/../.."
echo "=== resume $(date)" >> coverage/version_runs/batch.log
.venv/Scripts/python -I coverage/scripts/version_coverage.py . --cases all --workers 2 >> coverage/version_runs/batch.log 2>&1
echo "=== flaky reruns $(date)" >> coverage/version_runs/batch.log
for x in 9/FIXED 52/PRE 113/FIXED; do
  mkdir -p coverage/version_runs/flaky_first_try/case${x%/*}
  [ -d coverage/version_runs/case$x ] && mv coverage/version_runs/case$x coverage/version_runs/flaky_first_try/case${x%/*}/
done
.venv/Scripts/python -I coverage/scripts/version_coverage.py . --cases 9,52,113 --workers 1 >> coverage/version_runs/batch.log 2>&1
echo "=== ALL_FINISHED $(date)" >> coverage/version_runs/batch.log
