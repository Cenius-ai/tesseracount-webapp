"""TesseraCount -- mosaic tile order estimator (standard library only).

Run ``python3 tesseracount.py`` and answer the prompts: room length and width
in feet, tile width and height in inches, a grout gap and a waste percent.
TesseraCount prints one block per room (area, tile count, straight-lay cut
sheet) and closes with a box-order summary across every room.

Exit codes: 0 for a finished or empty session, 2 for a rejected value.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Sequence

PROGRAM = "TesseraCount"
VERSION = "1.0.0"

# Floating-point dust (e.g. 187.00000000000003) must not add a phantom tile.
ROUND_PLACES = 9
# Below this, an "edge cut" is rounding noise, not a piece the user has to cut.
EDGE_EPSILON = 1e-6


# --------------------------------------------------------------------------
# Design tokens -- committed direction: calm-precise, monospace, terminal.
# Aligned label columns and ASCII rules carry the hierarchy; there is one
# accent (#b4603a, oklch(0.58 0.12 44)) and no colour-only signal, so the
# output stays plain ASCII and byte-identical for identical input.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Theme:
    """The single source of truth for TesseraCount's terminal surface."""

    name: str = "calm-precise"
    accent_hex: str = "#b4603a"
    accent_oklch: str = "oklch(0.58 0.12 44)"
    heading_char: str = "="
    divider_char: str = "-"
    table_joint: str = "+"
    table_bar: str = "|"
    indent: str = "  "
    sub_indent: str = "    "
    label_width: int = 22
    line_width: int = 74


THEME = Theme()


# --------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class CutSheet:
    """How the straight lay breaks down for one room."""

    pitch_length_in: float
    pitch_width_in: float
    full_tiles_per_row: int
    full_rows: int
    full_tiles_total: int
    edge_cut_length_in: float
    edge_cut_width_in: float
    edge_piece_count: int
    widest_edge_cut_in: float

    @property
    def pitch_in(self) -> float:
        """The pitch along the row axis (equal to the width pitch for square tile)."""
        return self.pitch_length_in


@dataclass(frozen=True)
class Room:
    """One rectangular room and everything TesseraCount derived from it."""

    name: str
    length_ft: float
    width_ft: float
    tile_w_in: float
    tile_h_in: float
    grout_gap_in: float
    waste_percent: float
    area_sq_in: float
    area_sq_ft: float
    tiles_before_waste: int
    tiles_with_waste: int
    cut_sheet: CutSheet

    @property
    def coverage_sq_in(self) -> float:
        """Grout-inclusive area covered by one tile."""
        return clean((self.tile_w_in + self.grout_gap_in) * (self.tile_h_in + self.grout_gap_in))

    def tiles_after_waste(self) -> float:
        """Unrounded tile count with the waste allowance applied."""
        return tiles_with_waste_count(self.tiles_before_waste, self.waste_percent)

    def boxes(self, tiles_per_box: int) -> int:
        """Boxes needed for this room at the order's tiles-per-box."""
        return ceiling(self.tiles_with_waste / tiles_per_box)


@dataclass(frozen=True)
class Order:
    """Every room in the session plus the box totals for the whole order."""

    rooms: list
    tiles_per_box: int
    total_area_sq_ft: float
    total_tiles_before_waste: int
    total_tiles_with_waste: int
    total_boxes: int


# --------------------------------------------------------------------------
# Rounding helpers -- an order estimator never under-orders.
# --------------------------------------------------------------------------
def clean(value: float) -> float:
    """Round a computed measurement so display and comparisons see 2.25, not 2.2499999."""
    return round(value, ROUND_PLACES)


def ceiling(ratio: float) -> int:
    """Ceil a ratio, ignoring binary floating-point dust."""
    return math.ceil(round(ratio, ROUND_PLACES))


def floor_ratio(ratio: float) -> int:
    """Floor a ratio, ignoring binary floating-point dust."""
    return math.floor(round(ratio, ROUND_PLACES))


def tiles_with_waste_count(tiles_before_waste: int, waste_percent: float) -> float:
    """Tiles needed once the waste allowance is added."""
    return round(tiles_before_waste * (1.0 + waste_percent / 100.0), ROUND_PLACES)


def format_number(value: float, places: int = 4) -> str:
    """Render a measurement the short way: 4.0 -> '4', 2.25 -> '2.25'."""
    rounded = round(float(value), places)
    if rounded == 0:
        rounded = 0.0
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.{places}f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------
# Calculations
# --------------------------------------------------------------------------
def build_cut_sheet(
    length_ft: float,
    width_ft: float,
    tile_w_in: float,
    tile_h_in: float,
    grout_gap_in: float,
) -> CutSheet:
    """Lay tile in straight rows and report full tiles plus the edge cuts.

    The row axis runs along the room length (pitch = tile width + gap) and the
    row count runs along the room width (pitch = tile height + gap), so the
    tile estimate and the cut sheet always share one grout-inclusive pitch.
    """
    pitch_length = tile_w_in + grout_gap_in
    pitch_width = tile_h_in + grout_gap_in
    length_in = length_ft * 12.0
    width_in = width_ft * 12.0

    full_tiles_per_row = floor_ratio(length_in / pitch_length)
    full_rows = floor_ratio(width_in / pitch_width)
    edge_cut_length = clean(max(0.0, length_in - full_tiles_per_row * pitch_length))
    edge_cut_width = clean(max(0.0, width_in - full_rows * pitch_width))

    edge_pieces = 0
    if edge_cut_length > EDGE_EPSILON:
        edge_pieces += full_rows
    if edge_cut_width > EDGE_EPSILON:
        edge_pieces += full_tiles_per_row

    return CutSheet(
        pitch_length_in=clean(pitch_length),
        pitch_width_in=clean(pitch_width),
        full_tiles_per_row=full_tiles_per_row,
        full_rows=full_rows,
        full_tiles_total=full_tiles_per_row * full_rows,
        edge_cut_length_in=edge_cut_length,
        edge_cut_width_in=edge_cut_width,
        edge_piece_count=edge_pieces,
        widest_edge_cut_in=max(edge_cut_length, edge_cut_width),
    )


def build_room(
    name: str,
    length_ft: float,
    width_ft: float,
    tile_w_in: float,
    tile_h_in: float,
    grout_gap_in: float,
    waste_percent: float,
) -> Room:
    """Turn validated room inputs into area, tile counts and a cut sheet."""
    coverage = (tile_w_in + grout_gap_in) * (tile_h_in + grout_gap_in)
    area_sq_in = clean(length_ft * 12.0 * width_ft * 12.0)
    area_sq_ft = clean(area_sq_in / 144.0)
    tiles_before_waste = ceiling(area_sq_in / coverage)
    tiles_with_waste = ceiling(tiles_with_waste_count(tiles_before_waste, waste_percent))

    return Room(
        name=name,
        length_ft=length_ft,
        width_ft=width_ft,
        tile_w_in=tile_w_in,
        tile_h_in=tile_h_in,
        grout_gap_in=grout_gap_in,
        waste_percent=waste_percent,
        area_sq_in=area_sq_in,
        area_sq_ft=area_sq_ft,
        tiles_before_waste=tiles_before_waste,
        tiles_with_waste=tiles_with_waste,
        cut_sheet=build_cut_sheet(length_ft, width_ft, tile_w_in, tile_h_in, grout_gap_in),
    )


def build_order(rooms: Sequence[Room], tiles_per_box: int) -> Order:
    """Total the session into one purchasable box order."""
    return Order(
        rooms=list(rooms),
        tiles_per_box=tiles_per_box,
        total_area_sq_ft=clean(sum(room.area_sq_ft for room in rooms)),
        total_tiles_before_waste=sum(room.tiles_before_waste for room in rooms),
        total_tiles_with_waste=sum(room.tiles_with_waste for room in rooms),
        total_boxes=sum(room.boxes(tiles_per_box) for room in rooms),
    )


# --------------------------------------------------------------------------
# Prompting and validation -- one message, exit code 2, never a traceback.
# --------------------------------------------------------------------------
class InputClosed(Exception):
    """stdin ended before the session finished."""


class InvalidInput(Exception):
    """A single user-facing validation message; the session stops with code 2."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def ask(prompt: str) -> str:
    """Show a prompt on its own line and return the trimmed answer.

    Raises InputClosed when stdin ends. Every prompt is echoed with a newline
    so a scripted session reads as a filled-in form.
    """
    print(prompt, end="", flush=True)
    line = sys.stdin.readline()
    print("")
    if line == "":
        raise InputClosed()
    return line.strip()


def parse_number(text: str, label: str) -> float:
    """Parse a finite number or raise the value-specific message."""
    try:
        value = float(text)
    except ValueError:
        raise InvalidInput(f"{label} must be a number.") from None
    if not math.isfinite(value):
        raise InvalidInput(f"{label} must be a number.")
    return value


def ask_positive(prompt: str, label: str) -> float:
    value = parse_number(ask(prompt), label)
    if value <= 0:
        raise InvalidInput(f"{label} must be greater than 0.")
    return value


def ask_grout_gap() -> float:
    text = ask("Grout gap in inches (Enter for 0): ")
    if text == "":
        return 0.0
    value = parse_number(text, "Grout gap")
    if value < 0:
        raise InvalidInput("Grout gap must not be negative.")
    return value


def ask_waste_percent() -> float:
    text = ask("Waste percent (Enter for 10): ")
    if text == "":
        return 10.0
    value = parse_number(text, "Waste percent")
    if value < 0 or value > 100:
        raise InvalidInput("Waste percent must be between 0 and 100.")
    return value


def ask_tiles_per_box() -> int:
    value = parse_number(ask("Tiles per box (e.g. 10): "), "Tiles per box")
    if value < 1:
        raise InvalidInput("Tiles per box must be 1 or more.")
    if value != int(value):
        raise InvalidInput("Tiles per box must be a whole number.")
    return int(value)


def ask_another_room() -> bool:
    """'Add another room?' -- an empty answer means No."""
    return ask("Add another room? (y/N): ").lower() in ("y", "yes")


def ask_room(index: int) -> Room:
    """Walk one room's prompts in the fixed order."""
    default_name = f"Room {index}"
    name = ask(f"Room name (Enter for '{default_name}'): ") or default_name
    length_ft = ask_positive("Room length in feet (e.g. 10x12 ft): ", "Length")
    width_ft = ask_positive("Room width in feet: ", "Width")
    tile_w_in = ask_positive("Tile width in inches: ", "Tile width")
    tile_h_in = ask_positive("Tile height in inches: ", "Tile height")
    grout_gap_in = ask_grout_gap()
    waste_percent = ask_waste_percent()
    return build_room(name, length_ft, width_ft, tile_w_in, tile_h_in, grout_gap_in, waste_percent)


# --------------------------------------------------------------------------
# Rendering -- aligned columns, ASCII rules, no colour, no remote assets.
# --------------------------------------------------------------------------
def rule(char: str | None = None, width: int | None = None) -> str:
    return (char or THEME.divider_char) * (width or THEME.line_width)


def label_line(label: str, value: str, indent: str | None = None) -> str:
    pad = " " * max(1, THEME.label_width - len(label))
    return f"{indent if indent is not None else THEME.indent}{label}{pad}{value}"


def edge_piece_description(room: Room) -> str:
    """Name the edge piece sizes this room's layout produces."""
    sheet = room.cut_sheet
    pieces = []
    if sheet.edge_cut_length_in > EDGE_EPSILON:
        pieces.append(f"{format_number(room.tile_h_in)} x {format_number(sheet.edge_cut_length_in)} in")
    if sheet.edge_cut_width_in > EDGE_EPSILON:
        pieces.append(f"{format_number(sheet.edge_cut_width_in)} x {format_number(room.tile_w_in)} in")
    return " and ".join(pieces) if pieces else "none"


def pitch_description(sheet: CutSheet) -> str:
    if abs(sheet.pitch_length_in - sheet.pitch_width_in) <= EDGE_EPSILON:
        return f"straight lay, {format_number(sheet.pitch_length_in)} in pitch"
    return (
        f"straight lay, {format_number(sheet.pitch_length_in)} in along the length"
        f" x {format_number(sheet.pitch_width_in)} in along the width"
    )


def render_room_block(room: Room, number: int) -> list:
    """One room's estimate and cut sheet."""
    sheet = room.cut_sheet
    coverage = (
        f"{format_number(room.coverage_sq_in, 6)} sq in"
        f" ({format_number(room.tile_w_in)} x {format_number(room.tile_h_in)} in tile"
        f" + {format_number(room.grout_gap_in)} in grout)"
    )
    area = f"{format_number(room.area_sq_in)} sq in ({room.area_sq_ft:.1f} sq ft)"
    sub = THEME.sub_indent
    return [
        "",
        rule(),
        f"{THEME.indent}Room {number}: {room.name}",
        rule(),
        label_line("Area", area),
        label_line("Tile coverage", coverage),
        label_line("Tiles before waste", str(room.tiles_before_waste)),
        label_line(
            "Tiles with waste",
            f"{room.tiles_with_waste} ({format_number(room.waste_percent)}% waste)",
        ),
        "",
        label_line("Cut sheet", pitch_description(sheet)),
        label_line("Full tiles per row", str(sheet.full_tiles_per_row), sub),
        label_line("Full rows", str(sheet.full_rows), sub),
        label_line("Edge cut (length)", f"{format_number(sheet.edge_cut_length_in)} in", sub),
        label_line("Edge cut (width)", f"{format_number(sheet.edge_cut_width_in)} in", sub),
        label_line(
            "Full tiles total",
            f"{sheet.full_tiles_total}"
            f" ({sheet.full_tiles_per_row} per row x {sheet.full_rows} rows)",
            sub,
        ),
        label_line(
            "Edge pieces",
            f"{sheet.edge_piece_count} ({edge_piece_description(room)})",
            sub,
        ),
        label_line("Widest edge cut", f"{format_number(sheet.widest_edge_cut_in)} in", sub),
        rule(),
    ]


def render_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    footer: Sequence[str] | None = None,
) -> list:
    """Render an aligned ASCII table; every value left-aligned in its column."""
    widths = [len(header) for header in headers]
    for row in list(rows) + ([list(footer)] if footer is not None else []):
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    separator = THEME.table_joint + THEME.table_joint.join(
        THEME.divider_char * (width + 2) for width in widths
    ) + THEME.table_joint

    def render_row(cells: Sequence[str]) -> str:
        padded = (f" {cell:<{widths[index]}} " for index, cell in enumerate(cells))
        return THEME.table_bar + THEME.table_bar.join(padded) + THEME.table_bar

    lines = [separator, render_row(headers), separator]
    lines.extend(render_row(row) for row in rows)
    lines.append(separator)
    if footer is not None:
        lines.append(render_row(footer))
        lines.append(separator)
    return lines


def render_order_summary(order: Order) -> list:
    """The closing box-order table across every room."""
    headers = ["#", "Room", "Area", "Tiles", "With waste", "Boxes"]
    rows = [
        [
            str(index),
            room.name,
            f"{room.area_sq_ft:.1f} sq ft",
            str(room.tiles_before_waste),
            str(room.tiles_with_waste),
            f"{room.boxes(order.tiles_per_box)} boxes",
        ]
        for index, room in enumerate(order.rooms, start=1)
    ]
    footer = [
        "",
        "ORDER TOTAL",
        f"{order.total_area_sq_ft:.1f} sq ft",
        str(order.total_tiles_before_waste),
        str(order.total_tiles_with_waste),
        f"{order.total_boxes} boxes",
    ]
    return [
        "",
        rule(THEME.heading_char),
        label_line("Order summary", f"{order.tiles_per_box} tiles per box"),
        rule(THEME.heading_char),
        *render_table(headers, rows, footer),
        "",
        "Buy the box totals above: the cut sheet counts layout pieces, and the tile",
        "counts already carry the waste allowance for cuts and breakage.",
        "",
    ]


def print_block(lines: Sequence[str]) -> None:
    for line in lines:
        print(line)


# --------------------------------------------------------------------------
# Session
# --------------------------------------------------------------------------
def run_session() -> int:
    """Drive the whole estimate from one stdin session. Returns the exit code."""
    print(f"{PROGRAM} - mosaic tile order estimator.")
    print("Name each room, then its length in feet (e.g. 10x12 ft); tile sizes are in inches.")

    rooms: list = []
    try:
        while True:
            room = ask_room(len(rooms) + 1)
            rooms.append(room)
            print_block(render_room_block(room, len(rooms)))
            if not ask_another_room():
                break
        tiles_per_box = ask_tiles_per_box()
    except InputClosed:
        if not rooms:
            print("No rooms entered.")
            return 0
        print("Input ended before the order was complete; no summary was printed.")
        return 0
    except InvalidInput as error:
        print(error.message)
        return 2

    print_block(render_order_summary(build_order(rooms, tiles_per_box)))
    return 0


HELP_TEXT = f"""\
{PROGRAM} {VERSION} - mosaic tile order estimator (standard library only).

Usage:
  python3 tesseracount.py            guided estimate on stdin
  python3 tesseracount.py --help     this reference, no session
  python3 tesseracount.py --version  print the version

Prompt order, one value per line (rooms in feet, tile and grout in inches):
  1. Room name                 Enter for 'Room 1', 'Room 2', ...
  2. Room length in feet       e.g. 12 for a 10x12 ft room
  3. Room width in feet        e.g. 10 for a 10x12 ft room
  4. Tile width in inches      e.g. 10
  5. Tile height in inches     e.g. 10
  6. Grout gap in inches       Enter for 0
  7. Waste percent             Enter for 10
  8. Add another room? (y/N)   Enter for No
  9. Tiles per box             asked once, after the last room

What you get: per-room area in sq in and sq ft, tiles before and after the
waste allowance, a straight-lay cut sheet (full tiles per row, full rows,
edge-cut piece sizes, widest edge cut) and an order summary with boxes.

Scripted example:
  printf 'Bathroom floor\\n12\\n10\\n10\\n10\\n\\n\\n' | python3 tesseracount.py

Exit codes: 0 finished or empty session, 2 rejected value, 130 cancelled.
No network, no files, no database, no accounts.
"""


def main(argv: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    for argument in arguments:
        if argument in ("-h", "--help"):
            print(HELP_TEXT, end="")
            return 0
        if argument in ("-V", "--version"):
            print(f"{PROGRAM} {VERSION}")
            return 0
    if arguments:
        print(f"{PROGRAM} takes no arguments. Run 'python3 tesseracount.py --help' for the prompt order.")
        return 2
    try:
        return run_session()
    except KeyboardInterrupt:
        print("")
        print("Cancelled.")
        return 130
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
