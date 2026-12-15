#!/bin/bash
# Harness v2.3 self-test; images are downloaded first (fetch_image.py copes with frozen connections) and removed at the end.
cd "$(dirname "$0")/../.."; export PYTHON="$PWD/.venv/Scripts/python.exe"
IMGS=$("$PYTHON" -I -c "import json;print(' '.join('ghcr.io/chains-project/breaking-updates:'+c['id']+'-breaking' for c in json.load(open('fix_mining/cases.json',encoding='utf8')) if c['case'] in (2,13,163,168)))" | tr -d '\r')
for i in $IMGS; do "$PYTHON" -I coverage/scripts/fetch_image.py $i; done
sh harness/scripts/run_selftest.sh "$PWD"
docker rmi $IMGS
"$PYTHON" -I -c "import sys;sys.path.insert(0,'coverage/scripts');import fetch_image;fetch_image.clear()"
echo SELFTEST_SCRIPT_DONE
