#!/bin/sh
# all.sh: builds Grace sitting, into $WORK/emi/out. WORK and PY (the Python with bpy and xatlas) must be set. See README.md
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}
$PY turned.py; $PY join.py; $PY clothes.py; $PY make.py > /dev/null
(cd .. && node arms.cjs grace-sit); $PY make.py
