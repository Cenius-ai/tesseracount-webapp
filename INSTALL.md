# Installing TesseraCount

TesseraCount is one Python file that uses the standard library only. There is
no dependency to install, no database, no migration step and no seed step, and
there is no server to start.

## 1. Prerequisites (installed on your machine, not by this project)

| Requirement | Version | Check |
|---|---|---|
| Python interpreter | 3.8 or newer | `python3 --version` |

Nothing else. No package manager, no compiler, no system library.

## 2. Get the files

Unpack the project anywhere. The tree you need is:

```
tesseracount.py            the whole tool
test_tesseracount.py       stdlib unittest suite
install.sh                 setup + verification (exits when done)
demo.sh                    recorded, non-interactive demo
examples/                  scripted stdin sessions used by demo.sh and the docs
README.md  INSTALL.md  USAGE.md
```

## 3. Run setup

```bash
bash install.sh
```

It checks the interpreter version, imports `tesseracount`, runs the test suite
and exits. It is idempotent, needs no network, installs no packages and never
starts a long-running process.

Expected output:

```
TesseraCount setup
------------------
1/3 interpreter  OK
2/3 module import OK (standard library only, nothing to install)
OK
3/3 test suite   OK
```

## 4. No seed step

TesseraCount stores nothing between runs, so there is nothing to seed or
migrate. The demo input that would otherwise be "seed data" ships as scripted
stdin files in `examples/`:

- `examples/two-room-session.txt` — the two-room order from the README
- `examples/single-room-session.txt` — a room with a 0.25 in grout gap
- `examples/invalid-length-session.txt` — a rejected value (exit code 2)

## 5. Run it

```bash
python3 tesseracount.py                                   # guided prompts
python3 tesseracount.py < examples/two-room-session.txt   # scripted session
python3 tesseracount.py --help                            # prompt reference
```

One value per line on stdin, results on stdout. Exit code `0` means the estimate
completed (or that no rooms were entered), `2` means a value was rejected, `130`
means Ctrl-C.

## 6. Verify the install

```bash
python3 -m unittest test_tesseracount
bash demo.sh
```

Both must finish cleanly. `demo.sh` ends with `Demo complete.` and exit code 0;
its third scenario prints `Length must be a number.` with `exit code: 2`.

## Troubleshooting

- `python3: command not found` — install Python 3.8+ and re-run; use
  `PYTHON=python3.11 bash install.sh` to point at a specific interpreter.
- A rejected value stops the tool by design (exit code 2). Re-run and type a
  valid number; nothing is saved, so there is nothing to clean up.
- Piped output: `python3 tesseracount.py < examples/two-room-session.txt > order.txt`
  captures the same bytes the terminal shows — the output is plain ASCII.
