#!/usr/bin/env bash
# TesseraCount demo -- runs the estimator end to end, non-interactively.
# Usage: bash demo.sh
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

printf '%s\n' \
  'TesseraCount demo' \
  '=================' \
  '' \
  '1) Two rooms, 10 x 10 in mosaic tile, no grout gap, 10% waste, 10 tiles per box.' \
  '   Bathroom floor: 12 x 10 ft          Kitchen floor: 10 x 10 ft' \
  ''

"$PYTHON" tesseracount.py < examples/two-room-session.txt

printf '%s\n' \
  '' \
  '2) One room with a 0.25 in grout gap and 15% waste: the pitch widens to 12.25 in' \
  '   and the cut sheet reports the narrower edge pieces that follow from it.' \
  ''

"$PYTHON" tesseracount.py < examples/single-room-session.txt

printf '%s\n' \
  '' \
  '3) Validation: a non-numeric room length stops the session with one message' \
  '   and exit code 2 (no traceback).' \
  ''

set +e
"$PYTHON" tesseracount.py < examples/invalid-length-session.txt
status=$?
set -e

printf '%s\n' "   exit code: ${status}" '' 'Demo complete.' ''
