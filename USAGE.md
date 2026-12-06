# Using TesseraCount

Every walkthrough below is a real, runnable session from this project. Input is
one value per line on stdin; output is plain ASCII on stdout.

## 1. One room, straight lay, no grout line

```bash
printf 'Bathroom floor\n12\n10\n10\n10\n\n10\nn\n10\n' | python3 tesseracount.py
```

The answers in order: name, length 12 ft, width 10 ft, tile 10 x 10 in, grout
gap empty (0), waste 10%, no second room, 10 tiles per box.

```
  Room 1: Bathroom floor
  Area                  17280 sq in (120.0 sq ft)
  Tile coverage         100 sq in (10 x 10 in tile + 0 in grout)
  Tiles before waste    173
  Tiles with waste      191 (10% waste)

  Cut sheet             straight lay, 10 in pitch
    Full tiles per row    14
    Full rows             12
    Edge cut (length)     4 in
    Edge cut (width)      0 in
    Full tiles total      168 (14 per row x 12 rows)
    Edge pieces           12 (10 x 4 in)
    Widest edge cut       4 in
```

Read it as: 172.8 tiles of coverage rounded up to 173, plus 10% waste makes 191,
which is 20 boxes at 10 per box. The 12 ft side holds 14 full tiles and needs one
4 in cut per row; the 10 ft side is 12 clean rows.

## 2. Two rooms in one order

```bash
python3 tesseracount.py < examples/two-room-session.txt
```

```
+---+----------------+-------------+-------+------------+----------+
| # | Room           | Area        | Tiles | With waste | Boxes    |
+---+----------------+-------------+-------+------------+----------+
| 1 | Bathroom floor | 120.0 sq ft | 173   | 191        | 20 boxes |
| 2 | Kitchen floor  | 100.0 sq ft | 144   | 159        | 16 boxes |
+---+----------------+-------------+-------+------------+----------+
|   | ORDER TOTAL    | 220.0 sq ft | 317   | 350        | 36 boxes |
+---+----------------+-------------+-------+------------+----------+
```

Each room keeps its own cut sheet above the summary. Boxes are summed per room
(20 + 16), never re-divided from the order total, so a room that needs a part box
still gets a whole box in the order.

## 3. A grout gap changes the pitch and the cuts

```bash
python3 tesseracount.py < examples/single-room-session.txt
```

12 x 12 in tile with a 0.25 in grout gap:

```
  Room 1: Utility room
  Area                  11520 sq in (80.0 sq ft)
  Tile coverage         150.0625 sq in (12 x 12 in tile + 0.25 in grout)
  Tiles before waste    77
  Tiles with waste      89 (15% waste)

  Cut sheet             straight lay, 12.25 in pitch
    Full tiles per row    9
    Full rows             7
    Edge cut (length)     9.75 in
    Edge cut (width)      10.25 in
    Full tiles total      63 (9 per row x 7 rows)
    Edge pieces           16 (12 x 9.75 in and 10.25 x 12 in)
    Widest edge cut       10.25 in
```

The same pitch (tile + gap) is used by the tile count and the cut sheet, so the
two never disagree about the same room.

## 4. A rejected value

```bash
python3 tesseracount.py < examples/invalid-length-session.txt
```

```
Room length in feet (e.g. 10x12 ft):
Length must be a number.
```

The process exits with code 2. Exactly one message, no traceback, and no room
block is printed for a room whose value failed. The same single-message contract
covers `Length must be greater than 0.`, `Tile width must be greater than 0.`,
`Grout gap must not be negative.`, `Waste percent must be between 0 and 100.`
and `Tiles per box must be 1 or more.`

## 5. An empty session

```bash
printf '' | python3 tesseracount.py
```

```
No rooms entered.
```

Exit code 0 — nothing was asked for, so nothing is an error.

## 6. Ctrl-C and reference

- Ctrl-C prints `Cancelled.` and exits 130.
- `python3 tesseracount.py --help` prints the prompt order, the defaults, the
  scripted example and the exit codes without starting a session.

## Limits worth knowing

- Imperial only: room sizes in feet, tile and grout in inches.
- Rectangular rooms and straight lay only. No diagonal, herringbone or
  brick-offset layout, no grout volume or bag counts, no prices.
- Nothing is saved: re-running always starts a fresh estimate.
