"""Unit tests for the QuadPE / large knock-in design scorer.

Design-stage only. These tests verify the scoring code and JSON plumbing; they do
not validate any biological design.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from quadpe_design_scorer import (  # noqa: E402
    FlapDesign,
    calculate_gc,
    format_json,
    format_markdown,
    format_table,
    load_designs,
    main,
    rank_designs,
    score_design,
    secondary_structure_penalty,
    validate_design,
)


def design(**overrides) -> FlapDesign:
    base = dict(
        name="test_design",
        sequence="GCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTA",
        orientation="PAM-out",
        cargo_kb=4.2,
        donor_type="circular",
        notes="test",
    )
    base.update(overrides)
    return FlapDesign(**base)


class TestScoring(unittest.TestCase):
    def test_gc_fraction(self) -> None:
        self.assertEqual(calculate_gc("GGCC"), 1.0)
        self.assertEqual(calculate_gc("ATAT"), 0.0)
        self.assertEqual(calculate_gc("ACGT"), 0.5)
        self.assertEqual(calculate_gc(""), 0.0)

    def test_pam_out_preferred(self) -> None:
        out = design(name="out", orientation="PAM-out")
        inn = design(name="in", orientation="PAM-in")
        self.assertEqual(score_design(out) - score_design(inn), 15.0)

    def test_circular_preferred(self) -> None:
        circ = design(name="circ", donor_type="circular")
        lin = design(name="lin", donor_type="linear")
        self.assertEqual(score_design(circ) - score_design(lin), 15.0)

    def test_large_cargo_penalty(self) -> None:
        small = design(name="small", cargo_kb=4.2)
        large = design(name="large", cargo_kb=26.0)
        self.assertEqual(score_design(small) - score_design(large), 24.0)

    def test_length_heuristic(self) -> None:
        ideal = design(name="ideal", sequence="GCTAG" * 12)  # 60 nt
        short = design(name="short", sequence="GCTAG" * 3)   # 15 nt
        self.assertEqual(score_design(ideal) - score_design(short), 20.0)

    def test_homopolymer_penalty(self) -> None:
        seq = "AAAAAACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT"
        self.assertGreaterEqual(secondary_structure_penalty(seq), 10.0)

    def test_extreme_gc_penalty(self) -> None:
        self.assertGreaterEqual(
            secondary_structure_penalty("GGGGGGGGGGCCCCCCCCCCGGGGGGGGGGCCCCCCCCCC"),
            15.0,
        )

    def test_tie_break_prefers_gc_near_half(self) -> None:
        # Both sequences are 60 nt, PAM-out, circular, and GC 0.50/0.60, so both
        # score 110. The tie-break should put GC 0.50 first.
        near = design(name="near", sequence="ACGT" * 15)    # GC 0.50
        far = design(name="far", sequence="GCTAG" * 12)     # GC 0.60
        ranked = rank_designs([far, near])
        self.assertEqual(ranked[0].name, "near")
        self.assertEqual(ranked[0].score, ranked[1].score)

    def test_validate_rejects_bad_sequence(self) -> None:
        with self.assertRaises(ValueError):
            validate_design(design(sequence="ACGTX"))

    def test_validate_rejects_bad_orientation(self) -> None:
        with self.assertRaises(ValueError):
            validate_design(design(orientation="sideways"))

    def test_validate_rejects_bad_donor(self) -> None:
        with self.assertRaises(ValueError):
            validate_design(design(donor_type="plasmid"))

    def test_validate_rejects_zero_cargo(self) -> None:
        with self.assertRaises(ValueError):
            validate_design(design(cargo_kb=0))


class TestJsonLoading(unittest.TestCase):
    def test_load_demo_aavs1(self) -> None:
        designs = load_designs(ROOT / "demos" / "aavs1_designs.json")
        self.assertEqual(len(designs), 6)
        ranked = rank_designs(designs)
        self.assertEqual(len(ranked), 6)
        self.assertGreater(ranked[0].score, 0)
        self.assertEqual(len({d.name for d in ranked}), 6)

    def test_load_demo_cftr(self) -> None:
        designs = load_designs(ROOT / "demos" / "cftr_designs.json")
        self.assertEqual(len(designs), 6)
        ranked = rank_designs(designs)
        self.assertEqual(len(ranked), 6)
        self.assertGreater(ranked[0].score, 0)

    def test_load_top_level_list(self) -> None:
        record = {
            "name": "list_design",
            "sequence": "ACGT" * 15,
            "orientation": "PAM-out",
            "cargo_kb": 4.0,
            "donor_type": "circular",
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "designs.json"
            path.write_text(json.dumps([record]))
            designs = load_designs(path)
        self.assertEqual(len(designs), 1)
        self.assertEqual(designs[0].name, "list_design")

    def test_load_object_with_designs(self) -> None:
        record = {
            "name": "object_design",
            "left_flap": "ACGT" * 15,
            "orientation": "PAM-out",
            "cargo_kb": 4.0,
            "donor_type": "circular",
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "designs.json"
            path.write_text(json.dumps({"locus": "X", "designs": [record]}))
            designs = load_designs(path)
        self.assertEqual(designs[0].sequence, "ACGT" * 15)

    def test_load_missing_designs_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "designs.json"
            path.write_text(json.dumps({"locus": "X"}))
            with self.assertRaises(ValueError):
                load_designs(path)


class TestOutputFormats(unittest.TestCase):
    def setUp(self) -> None:
        self.ranked = rank_designs(
            [
                design(name="a", sequence="ACGT" * 15),
                design(name="b", sequence="GCGC" * 15, orientation="PAM-in"),
            ]
        )

    def test_table(self) -> None:
        text = format_table(self.ranked)
        self.assertIn("QuadPE Design Scorer Output", text)
        self.assertIn("Design-stage candidates only", text)

    def test_markdown(self) -> None:
        text = format_markdown(self.ranked)
        self.assertIn("| Rank | Design |", text)
        self.assertIn("`a`", text)

    def test_json(self) -> None:
        text = format_json(self.ranked)
        payload = json.loads(text)
        self.assertEqual(payload[0]["rank"], 1)
        self.assertIn("score", payload[0])
        self.assertIn("secondary_structure_penalty", payload[0])

    def test_cli_json(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(
                [
                    str(ROOT / "demos" / "aavs1_designs.json"),
                    "--format",
                    "json",
                ]
            )
        self.assertEqual(code, 0)
        payload = json.loads(buffer.getvalue())
        self.assertEqual(len(payload), 6)

    def test_cli_bad_file_returns_2(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            code = main(["/nonexistent/designs.json"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
