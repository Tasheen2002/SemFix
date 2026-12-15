#!/bin/bash
# Rebuild the comparison and the Word/Excel report after a change in judgements or wording (no Docker).
cd "$(dirname "$0")/../.."; PY=.venv/Scripts/python
ALL=$("$PY" -I -c "import json;print(','.join(str(x) for x in sorted(int(k) for k in json.load(open('coverage/version_diff.json',encoding='utf8')))))" | tr -d '\r')
"$PY" -I coverage/scripts/version_diff.py . --cases "$ALL" > /dev/null && "$PY" -I coverage/scripts/make_coverage_report.py . --cases "$ALL"
echo REBUILD_DONE $?
