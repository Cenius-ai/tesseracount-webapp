#!/usr/bin/env bash
# TesseraCount setup. TesseraCount is a single standard-library Python file, so
# there is nothing to download and nothing to migrate: this script checks the
# interpreter, verifies the module imports and runs the test suite, then EXITS.
# It never starts a server (TesseraCount has no server) and never prompts.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

printf '%s\n' 'TesseraCount setup' '------------------'

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  printf 'error: %s not found. Install Python 3.8 or newer and re-run.\n' "$PYTHON" >&2
  exit 1
fi

"$PYTHON" -c 'import sys; sys.exit(0) if sys.version_info >= (3, 8) else sys.exit("error: Python 3.8 or newer is required, found " + sys.version.split()[0])'

printf '%s\n' '1/3 interpreter  OK'
"$PYTHON" -c 'import tesseracount'
printf '%s\n' '2/3 module import OK (standard library only, nothing to install)'
"$PYTHON" -m unittest -q test_tesseracount
printf '%s\n' '3/3 test suite   OK'

printf '%s\n' '' 'Setup complete. Next steps:' \
  '  Estimate (guided prompts):  python3 tesseracount.py' \
  '  Scripted session:           python3 tesseracount.py < examples/two-room-session.txt' \
  '  Recorded demo:              bash demo.sh' \
  '  Prompt reference:           python3 tesseracount.py --help' \
  '  Tests:                      python3 -m unittest test_tesseracount'
