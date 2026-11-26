#!/usr/bin/env python3
"""
QuadPE / Large DNA Knock-in Design Scorer
=========================================

Heuristic ranking of pegRNA / flap designs for multi-kb DNA knock-ins, based on
published 2025-2026 literature (QuadPE, Prime Assembly, circular donors).

This is a **design-stage filter and prioritization tool**, not a validated
predictor of editing efficiency. Every candidate requires wet-lab validation,
off-target analysis, and locus-specific QC before ordering or use.

The scoring model is intentionally simple and transparent:

    base score                                      50
    PAM-out orientation                            +20
    PAM-in orientation                              +5
    circular donor                                 +15
    cargo > 10 kb                     -1.5 per kb above 10
    flap GC 0.40-0.60                              +15
    flap GC 0.30-0.70                               +5
    flap GC < 0.30 or > 0.70                       -10
    flap length 30-80 nt                           +10
    flap length < 20 or > 120 nt                   -10
    homopolymer run >= 6                -10 per base type (A/T/G/C)

Ties are broken by GC closeness to 0.50, then by design name. The score is
unchanged by the tie-break.

Usage
-----
    python3 quadpe_design_scorer.py
    python3 quadpe_design_scorer.py demos/aavs1_designs.json
    python3 quadpe_design_scorer.py demos/cftr_designs.json --format markdown
    python3 quadpe_design_scorer.py designs/*.json --format json -o ranked.json

JSON input may be either a top-level list of design objects or an object with a
"designs" array. Each design must provide "name", "orientation", "cargo_kb",
"donor_type", and one of "sequence", "left_flap", or "right_flap". Extra
metadata (locus, guides, coordinates) is ignored by the scorer but preserved in
the source JSON for human review.

No third-party dependencies. Python 3.11+.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Sequence

__version__ = "0.2.0"

DISCLAIMER = (
    "Design-stage candidates only. Scores are heuristic prioritization aids, "
    "not predictions of editing efficiency. All designs require wet-lab "
    "validation and off-target analysis."
)


@dataclass
class FlapDesign:
    """One donor/flap design to be scored."""

    name: str
    sequence: str          # 3' flap sequence used for scoring
    orientation: str       # "PAM-out" or "PAM-in"
    cargo_kb: float
    donor_type: str        # "circular" or "linear"
    gc_content: float = 0.0
    secondary_structure_penalty: float = 0.0
    score: float = 0.0
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "sequence": self.sequence,
            "orientation": self.orientation,
            "cargo_kb": self.cargo_kb,
            "donor_type": self.donor_type,
            "gc_content": self.gc_content,
            "secondary_structure_penalty": self.secondary_structure_penalty,
            "score": self.score,
            "notes": self.notes,
        }


def calculate_gc(seq: str) -> float:
    """Return GC fraction rounded to three decimals."""
    if not seq:
        return 0.0
    seq = seq.upper()
    gc = (seq.count("G") + seq.count("C")) / len(seq)
    return round(gc, 3)


def secondary_structure_penalty(seq: str) -> float:
    """Crude heuristic: penalize extreme GC and long homopolymer runs.

    This is deliberately simple. It is not a folding prediction. For real
    designs, run a secondary-structure tool (e.g. RNAfold / NUPACK) on the
    full epegRNA and donor junction context.
    """
    seq = seq.upper()
    penalty = 0.0
    gc = calculate_gc(seq)
    if gc < 0.3 or gc > 0.7:
        penalty += 15
    for base in "ATGC":
        if base * 6 in seq:
            penalty += 10
    return penalty


def validate_design(d: FlapDesign) -> None:
    """Raise ValueError if a design cannot be scored meaningfully."""
    if not d.name or not str(d.name).strip():
        raise ValueError("design is missing a non-empty 'name'")
    if not d.sequence:
        raise ValueError(f"{d.name}: missing 'sequence' (or left_flap/right_flap)")
    seq = d.sequence.upper()
    if set(seq) - set("ACGT"):
        bad = sorted(set(seq) - set("ACGT"))
        raise ValueError(f"{d.name}: sequence contains non-ACGT characters: {bad}")
    if d.orientation not in ("PAM-out", "PAM-in"):
        raise ValueError(
            f"{d.name}: orientation must be 'PAM-out' or 'PAM-in', "
            f"got {d.orientation!r}"
        )
    if d.donor_type not in ("circular", "linear"):
        raise ValueError(
            f"{d.name}: donor_type must be 'circular' or 'linear', "
            f"got {d.donor_type!r}"
        )
    if d.cargo_kb <= 0:
        raise ValueError(f"{d.name}: cargo_kb must be > 0, got {d.cargo_kb!r}")


def score_design(d: FlapDesign) -> float:
    """Score one design in place and return the score."""
    validate_design(d)
    d.sequence = d.sequence.upper()

    score = 50.0  # base

    # Orientation preference from QuadPE: PAM-out is preferred for large cargo.
    if d.orientation == "PAM-out":
        score += 20
    elif d.orientation == "PAM-in":
        score += 5

    # Circular donors retain large-cargo efficiency better than linear donors.
    if d.donor_type == "circular":
        score += 15

    # Soft cargo-size penalty above 10 kb.
    if d.cargo_kb > 10:
        score -= (d.cargo_kb - 10) * 1.5

    # GC window for 30-80 nt flaps.
    gc = calculate_gc(d.sequence)
    d.gc_content = gc
    if 0.4 <= gc <= 0.6:
        score += 15
    elif 0.3 <= gc <= 0.7:
        score += 5
    else:
        score -= 10

    # Secondary-structure / homopolymer penalty.
    pen = secondary_structure_penalty(d.sequence)
    d.secondary_structure_penalty = pen
    score -= pen

    # Length heuristic.
    length = len(d.sequence)
    if 30 <= length <= 80:
        score += 10
    elif length < 20 or length > 120:
        score -= 10

    d.score = round(max(0.0, score), 1)
    return d.score


def rank_designs(designs: Iterable[FlapDesign]) -> List[FlapDesign]:
    """Score and rank designs high-to-low.

    Ties are broken by GC closeness to 0.50 and then by name. This makes the
    output deterministic without changing any score.
    """
    ranked = list(designs)
    for d in ranked:
        score_design(d)
    return sorted(
        ranked,
        key=lambda d: (-d.score, abs(d.gc_content - 0.5), d.name.lower()),
    )


def _design_from_record(record: dict, fallback_name: str) -> FlapDesign:
    if not isinstance(record, dict):
        raise ValueError(f"{fallback_name}: each design must be a JSON object")
    seq = (
        record.get("sequence")
        or record.get("left_flap")
        or record.get("right_flap")
        or ""
    )
    return FlapDesign(
        name=str(record.get("name") or fallback_name),
        sequence=str(seq).upper(),
        orientation=str(record.get("orientation", "PAM-out")),
        cargo_kb=float(record.get("cargo_kb", 0)),
        donor_type=str(record.get("donor_type", "circular")),
        notes=str(record.get("notes", "")),
    )


def load_designs(path: str | Path) -> List[FlapDesign]:
    """Load designs from a JSON file.

    Accepts a top-level list or an object with a "designs" array. Metadata
    keys at the top level (locus, genome_build, guides, ...) are ignored.
    """
    path = Path(path)
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)

    if isinstance(data, dict):
        records = data.get("designs")
        if records is None:
            raise ValueError(f"{path}: expected a 'designs' array")
    elif isinstance(data, list):
        records = data
    else:
        raise ValueError(f"{path}: expected a JSON object or array")

    if not isinstance(records, list) or not records:
        raise ValueError(f"{path}: 'designs' must be a non-empty array")

    designs = [
        _design_from_record(rec, f"{path.stem}_{i}")
        for i, rec in enumerate(records, start=1)
    ]
    for d in designs:
        validate_design(d)
    return designs


def format_table(ranked: Sequence[FlapDesign]) -> str:
    """Plain-text table used by the CLI and design_scorer_output.txt."""
    lines = [
        "=== QuadPE Design Scorer Output ===",
        f"{'Rank':<5} {'Name':<42} {'Score':<7} {'GC':<6} "
        f"{'Orient':<9} {'Donor':<9} {'Cargo':<6} Notes",
        "-" * 132,
    ]
    for i, d in enumerate(ranked, 1):
        notes = d.notes
        if d.secondary_structure_penalty:
            notes = f"{notes} [structure/homopolymer penalty: -{d.secondary_structure_penalty:g}]"
        lines.append(
            f"{i:<5} {d.name:<42} {d.score:<7} {d.gc_content:<6} "
            f"{d.orientation:<9} {d.donor_type:<9} {d.cargo_kb:<6} {notes}".rstrip()
        )
    lines.append("")
    lines.append(f"NOTE: {DISCLAIMER}")
    return "\n".join(lines)


def format_markdown(ranked: Sequence[FlapDesign]) -> str:
    """Markdown table suitable for README/demo files."""
    lines = [
        "| Rank | Design | Score | GC | Orientation | Donor | Cargo (kb) | Notes |",
        "|---:|---|---:|---:|---|---|---:|---|",
    ]
    for i, d in enumerate(ranked, 1):
        notes = d.notes.replace("|", "\\|")
        if d.secondary_structure_penalty:
            notes = (
                f"{notes} [penalty -{d.secondary_structure_penalty:g}]".strip()
            )
        lines.append(
            f"| {i} | `{d.name}` | {d.score:g} | {d.gc_content:.3f} | "
            f"{d.orientation} | {d.donor_type} | {d.cargo_kb:g} | {notes} |"
        )
    return "\n".join(lines)


def format_json(ranked: Sequence[FlapDesign]) -> str:
    """JSON array with rank, scores, and provenance fields."""
    payload = []
    for i, d in enumerate(ranked, 1):
        item = {"rank": i}
        item.update(d.to_dict())
        payload.append(item)
    return json.dumps(payload, indent=2)


def example_designs() -> List[FlapDesign]:
    """Built-in smoke-test designs.

    Sequences are deliberately simple placeholders. They exercise every branch
    of the scorer; they are not locus-specific designs. Use the JSON demos for
    real candidate sequences.
    """
    return [
        FlapDesign(
            name="AAVS1_PAM-out_circ_v1",
            sequence="GCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTA",  # placeholder 40 nt
            orientation="PAM-out",
            cargo_kb=4.2,
            donor_type="circular",
            notes="Ideal length, circular donor, PAM-out (placeholder)",
        ),
        FlapDesign(
            name="AAVS1_PAM-out_lin_v1",
            sequence="GCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTA",
            orientation="PAM-out",
            cargo_kb=4.2,
            donor_type="linear",
            notes="Linear donor penalty (placeholder)",
        ),
        FlapDesign(
            name="AAVS1_PAM-in_circ_v1",
            sequence="ATCGATCGATCGATCGATCGATCGATCGATCGATCGATCG",
            orientation="PAM-in",
            cargo_kb=4.2,
            donor_type="circular",
            notes="PAM-in lower priority for large cargo (placeholder)",
        ),
        FlapDesign(
            name="AAVS1_extreme_GC",
            sequence="GGGGGGGGGGCCCCCCCCCCGGGGGGGGGGCCCCCCCCCC",
            orientation="PAM-out",
            cargo_kb=4.2,
            donor_type="circular",
            notes="Extreme GC should be penalized (placeholder)",
        ),
        FlapDesign(
            name="Large_26kb_circ",
            sequence="GCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTA",
            orientation="PAM-out",
            cargo_kb=26.0,
            donor_type="circular",
            notes="Large cargo size penalty (placeholder)",
        ),
    ]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quadpe_design_scorer.py",
        description=(
            "Rank QuadPE / large-knock-in flap designs with published-rule "
            "heuristics. Design-stage only."
        ),
    )
    parser.add_argument(
        "designs",
        nargs="*",
        metavar="JSON",
        help="design JSON file(s); omit to run the built-in smoke-test designs",
    )
    parser.add_argument(
        "--format",
        choices=("table", "markdown", "json"),
        default="table",
        help="output format (default: table)",
    )
    parser.add_argument(
        "--output",
        "-o",
        metavar="PATH",
        help="write output to PATH instead of stdout",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=None,
        metavar="SCORE",
        help="omit designs scoring below SCORE",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        if args.designs:
            designs: List[FlapDesign] = []
            for path in args.designs:
                designs.extend(load_designs(path))
        else:
            designs = example_designs()

        ranked = rank_designs(designs)
        if args.min_score is not None:
            ranked = [d for d in ranked if d.score >= args.min_score]

        if args.format == "markdown":
            text = format_markdown(ranked)
        elif args.format == "json":
            text = format_json(ranked)
        else:
            text = format_table(ranked)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
