"""Smoke tests for TesseraCount -- stdlib unittest driving the real CLI.

Run: python3 -m unittest test_tesseracount
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("tesseracount.py")
sys.path.insert(0, str(SCRIPT.parent))

import tesseracount  # noqa: E402  (import after the path fix, single-file tool)


def run_cli(script_text: str) -> subprocess.CompletedProcess:
    """Feed a scripted stdin session to the real CLI and capture the result."""
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=script_text,
        capture_output=True,
        text=True,
        timeout=30,
        cwd=str(SCRIPT.parent),
    )


def session(*lines: str) -> str:
    """Join answer lines the way stdin delivers them: one value per line."""
    return "\n".join(lines) + "\n"


# Room 1: 12 x 10 ft, 10 x 10 in tile, no grout gap, 10% waste -> 120.0 sq ft,
#         173 tiles, 191 with waste, 20 boxes.
# Room 2: 10 x 10 ft, 10 x 10 in tile, defaults (0 in grout, 10% waste) -> 100.0
#         sq ft, 144 tiles, 159 with waste, 16 boxes.
TWO_ROOM = session(
    "Bathroom floor", "12", "10", "10", "10", "", "10", "y",
    "Kitchen floor", "10", "10", "10", "10", "", "", "n",
    "10",
)


class TwoRoomOrderTest(unittest.TestCase):
    """T5/T6: the smoke scenario that pins the printed numbers end to end."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.result = run_cli(TWO_ROOM)

    def test_exit_code_is_zero(self) -> None:
        self.assertEqual(self.result.returncode, 0, self.result.stderr)
        self.assertNotIn("Traceback", self.result.stdout + self.result.stderr)

    def test_room_one_lines(self) -> None:
        out = self.result.stdout
        self.assertIn("120.0 sq ft", out)
        self.assertIn("Tiles before waste    173", out)
        self.assertIn("191 (10% waste)", out)
        self.assertIn("20 boxes", out)

    def test_room_two_lines(self) -> None:
        out = self.result.stdout
        self.assertIn("100.0 sq ft", out)
        self.assertIn("Tiles before waste    144", out)
        self.assertIn("159 (10% waste)", out)
        self.assertIn("16 boxes", out)

    def test_order_total_row(self) -> None:
        out = self.result.stdout
        self.assertIn("ORDER TOTAL", out)
        self.assertIn("220.0 sq ft", out)
        self.assertIn("350", out)
        self.assertIn("36 boxes", out)

    def test_output_is_deterministic(self) -> None:
        self.assertEqual(self.result.stdout, run_cli(TWO_ROOM).stdout)


class AreaAndTileCountTest(unittest.TestCase):
    """T2: area in sq in / sq ft and ceil(area / coverage) tile counts."""

    def test_ten_by_twelve_room_ceils_172_8_to_173(self) -> None:
        out = run_cli(session("Bathroom floor", "12", "10", "10", "10", "", "")).stdout
        self.assertIn("17280 sq in (120.0 sq ft)", out)
        self.assertIn("Tiles before waste    173", out)

    def test_ten_by_ten_room_is_exactly_144_tiles(self) -> None:
        out = run_cli(session("Hallway", "10", "10", "10", "10", "", "")).stdout
        self.assertIn("14400 sq in (100.0 sq ft)", out)
        self.assertIn("Tiles before waste    144", out)

    def test_ratio_172_8_is_ceiled_not_truncated(self) -> None:
        self.assertEqual(tesseracount.ceiling(17280 / 100), 173)
        self.assertEqual(tesseracount.build_room("R", 12, 10, 10, 10, 0, 10).tiles_before_waste, 173)


class GroutAndWasteTest(unittest.TestCase):
    """T3: grout-inclusive coverage and the waste factor with its defaults."""

    def test_empty_grout_and_waste_use_the_documented_defaults(self) -> None:
        out = run_cli(session("Bathroom floor", "12", "10", "10", "10", "", "")).stdout
        self.assertIn("(10 x 10 in tile + 0 in grout)", out)
        self.assertIn("Tiles before waste    173", out)
        self.assertIn("191 (10% waste)", out)

    def test_default_waste_matches_typing_ten(self) -> None:
        defaulted = run_cli(session("Room", "12", "10", "10", "10", "", ""))
        typed = run_cli(session("Room", "12", "10", "10", "10", "", "10"))
        self.assertEqual(defaulted.stdout, typed.stdout)

    def test_zero_waste_keeps_the_base_count(self) -> None:
        out = run_cli(session("Room", "12", "10", "10", "10", "", "0")).stdout
        self.assertIn("173 (0% waste)", out)

    def test_grout_gap_widens_coverage_and_lowers_the_count(self) -> None:
        room = tesseracount.build_room("Room", 12, 10, 10, 10, 0.125, 10)
        self.assertEqual(room.coverage_sq_in, 102.515625)
        self.assertEqual(room.tiles_before_waste, 169)
        out = run_cli(session("Room", "12", "10", "10", "10", "0.125", "")).stdout
        self.assertIn("102.515625 sq in", out)
        self.assertIn("Tiles before waste    169", out)


class CutSheetTest(unittest.TestCase):
    """T4: straight-lay cut sheet -- full tiles, edge cuts, widest cut."""

    def test_ten_by_twelve_cut_sheet(self) -> None:
        out = run_cli(session("Room", "12", "10", "10", "10", "", "")).stdout
        self.assertIn("Full tiles per row    14", out)
        self.assertIn("Full rows             12", out)
        self.assertIn("168 (14 per row x 12 rows)", out)
        self.assertIn("12 (10 x 4 in)", out)
        self.assertIn("Widest edge cut       4 in", out)

    def test_exact_fit_has_no_edge_pieces(self) -> None:
        out = run_cli(session("Room", "10", "10", "10", "10", "", "")).stdout
        self.assertIn("144 (12 per row x 12 rows)", out)
        self.assertIn("0 (none)", out)
        self.assertIn("Widest edge cut       0 in", out)

    def test_grout_gap_changes_the_pitch_and_the_cut(self) -> None:
        out = run_cli(session("Room", "12", "10", "10", "10", "0.125", "")).stdout
        self.assertIn("10.125 in pitch", out)
        self.assertIn("Full tiles per row    14", out)
        self.assertIn("Edge cut (length)     2.25 in", out)


class BoxOrderTest(unittest.TestCase):
    """T5: boxes per room ceil and the order total sums them."""

    def test_191_tiles_at_ten_per_box_is_20_boxes(self) -> None:
        out = run_cli(session("Room", "12", "10", "10", "10", "", "", "n", "10")).stdout
        self.assertIn("20 boxes", out)
        self.assertNotIn("19 boxes", out)

    def test_single_room_total_row_matches_the_room(self) -> None:
        out = run_cli(session("Room", "12", "10", "10", "10", "", "", "n", "10")).stdout
        self.assertIn("ORDER TOTAL", out)
        self.assertIn("120.0 sq ft", out)
        self.assertIn("173", out)
        self.assertIn("191", out)

    def test_boxes_round_up_across_the_order(self) -> None:
        order = tesseracount.build_order(
            [tesseracount.build_room("A", 12, 10, 10, 10, 0, 10),
             tesseracount.build_room("B", 10, 10, 10, 10, 0, 10)],
            10,
        )
        self.assertEqual([room.boxes(order.tiles_per_box) for room in order.rooms], [20, 16])
        self.assertEqual(order.total_boxes, 36)
        self.assertEqual(order.total_tiles_with_waste, 350)


class ValidationTest(unittest.TestCase):
    """T1/F5: one clear message, exit code 2, never a traceback."""

    def assert_rejected(self, script_text: str, message: str) -> None:
        result = run_cli(script_text)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(message, result.stdout)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_non_numeric_length(self) -> None:
        self.assert_rejected(session("Room", "abc"), "Length must be a number.")

    def test_negative_length(self) -> None:
        self.assert_rejected(session("Room", "-3"), "Length must be greater than 0.")

    def test_zero_width(self) -> None:
        self.assert_rejected(session("Room", "10", "0"), "Width must be greater than 0.")

    def test_zero_tile_width(self) -> None:
        self.assert_rejected(
            session("Room", "10", "12", "0"), "Tile width must be greater than 0."
        )

    def test_zero_tile_height(self) -> None:
        self.assert_rejected(
            session("Room", "10", "12", "10", "0"), "Tile height must be greater than 0."
        )

    def test_negative_grout_gap(self) -> None:
        self.assert_rejected(
            session("Room", "10", "12", "10", "10", "-0.25"),
            "Grout gap must not be negative.",
        )

    def test_waste_above_one_hundred(self) -> None:
        self.assert_rejected(
            session("Room", "10", "12", "10", "10", "", "150"),
            "Waste percent must be between 0 and 100.",
        )

    def test_negative_waste(self) -> None:
        self.assert_rejected(
            session("Room", "10", "12", "10", "10", "", "-5"),
            "Waste percent must be between 0 and 100.",
        )

    def test_zero_tiles_per_box(self) -> None:
        self.assert_rejected(
            session("Room", "10", "10", "10", "10", "", "", "n", "0"),
            "Tiles per box must be 1 or more.",
        )

    def test_failed_value_prints_no_room_block(self) -> None:
        result = run_cli(session("Room", "10", "abc"))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Cut sheet", result.stdout)


class SessionFlowTest(unittest.TestCase):
    """T1/F5: repetition, the No default and the empty-session path."""

    def test_closed_stdin_prints_no_rooms_entered(self) -> None:
        result = run_cli("")
        self.assertEqual(result.returncode, 0)
        self.assertIn("No rooms entered.", result.stdout)

    def test_empty_add_another_room_defaults_to_no(self) -> None:
        # Empty answer to "Add another room?" means No, so the session ends and
        # the next answer is the tiles-per-box value.
        result = run_cli(session("Room", "10", "10", "10", "10", "", "", "", "10"))
        self.assertEqual(result.returncode, 0)
        self.assertIn("ORDER TOTAL", result.stdout)
        self.assertIn("16 boxes", result.stdout)

    def test_two_rooms_both_listed_in_the_summary(self) -> None:
        out = run_cli(
            session(
                "Bathroom floor", "12", "10", "10", "10", "", "", "y",
                "Kitchen floor", "10", "10", "10", "10", "", "", "n",
                "10",
            )
        ).stdout
        self.assertIn("Bathroom floor", out)
        self.assertIn("Kitchen floor", out)
        self.assertEqual(out.count("ORDER TOTAL"), 1)

    def test_room_name_defaults_when_left_empty(self) -> None:
        out = run_cli(session("", "10", "10", "10", "10", "", "")).stdout
        self.assertIn("Room 1: Room 1", out)

    def test_help_prints_the_prompt_order_without_a_session(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(SCRIPT.parent),
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Tiles per box", result.stdout)
        self.assertNotIn("Add another room? (y/N):", result.stdout)


if __name__ == "__main__":
    unittest.main()
