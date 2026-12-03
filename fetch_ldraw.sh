#!/usr/bin/env bash
# Fetch only the LDraw files this robot uses (official library, library.ldraw.org) into ./ldraw (not committed).
set -euo pipefail
mkdir -p ldraw/parts
curl -fsSL https://library.ldraw.org/library/official/LDConfig.ldr -o ldraw/LDConfig.ldr
for p in $(python3 -c "import parts; print(' '.join(parts.PARTS))"); do
  [ -s ldraw/parts/$p.dat ] || curl -fsSL "https://library.ldraw.org/library/official/parts/$p.dat" -o ldraw/parts/$p.dat
done
ls ldraw/parts | wc -l
