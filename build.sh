#!/usr/bin/env bash
# Regenerate models, run the independent checks, and write the outputs to docs/.
set -uo pipefail
PY=${PYTHON:-python3}; mkdir -p docs
[ -d ldraw/parts ] || bash fetch_ldraw.sh
$PY robot.py
echo "== prototype audit (expected to FAIL: floating antenna, lifted foot, unstable)"; $PY validate.py prototype.ldr && exit 1
echo "== final"; $PY validate.py desk-buddy-final.ldr --wanted docs/bricklink-wanted-list.xml --bom docs/bom.csv || exit 1
$PY validate.py desk-buddy-final-sleepy.ldr >/dev/null || exit 1
echo "== secret mission"; $PY face_swap.py desk-buddy-final.ldr desk-buddy-final-sleepy.ldr || exit 1
$PY render.py prototype.ldr docs/prototype.svg && $PY render.py desk-buddy-final.ldr docs/desk-buddy-final.svg --booklet docs/instructions.html && $PY render.py desk-buddy-final-sleepy.ldr docs/desk-buddy-sleepy.svg
$PY -m pytest -q -p no:cacheprovider test_lego.py
