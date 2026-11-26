# Demo Designs and Adaptation Guide

> **Design-stage only.** Everything in this directory is computational. The
> sequences are real hg38 excerpts where noted, but the guides, donors, and
> cassettes are candidates that require wet-lab validation.

This directory contains two locus-specific examples and a short guide for adapting
the scorer to a new target.

## Contents

| File | What it is |
|---|---|
| `aavs1_designs.json` | AAVS1 (*PPP1R12C* intron 1) designs, guides, coordinates, and metadata |
| `aavs1_designs.md` | Human-readable AAVS1 design notes, ranked output, and validation checklist |
| `cftr_designs.json` | CFTR exon 1 / intron 1 designs, guides, coordinates, and metadata |
| `cftr_designs.md` | Human-readable CFTR design notes, ranked output, and validation checklist |
| `README.md` | This guide |

## Quick start

```bash
# From the repository root
python3 quadpe_design_scorer.py demos/aavs1_designs.json
python3 quadpe_design_scorer.py demos/cftr_designs.json
python3 quadpe_design_scorer.py demos/aavs1_designs.json --format markdown
python3 quadpe_design_scorer.py demos/aavs1_designs.json demos/cftr_designs.json --format json -o ranked.json
```

## How to adapt the scorer to a new locus

### Step 1 — Define the insertion site

Decide what you are trying to do:

- **Safe-harbor knock-in:** choose a well-characterized locus (AAVS1, ROSA26,
  H11, etc.) and confirm the cell type has the expected chromatin/expression
  context.
- **Corrective knock-in:** choose the smallest interval that removes the pathogenic
  lesion while preserving the reading frame and regulatory elements.
- **Landing pad / tag:** choose an intronic or intergenic site that does not disrupt
  a gene.

Record the chromosome, genome build, and the exact interval in **0-based,
half-open** coordinates. State the convention explicitly in your JSON; mixing
1-based and 0-based coordinates is one of the easiest ways to design the wrong
donor.

### Step 2 — Select a PAM-out guide pair

For a large knock-in, the published QuadPE heuristics favor **PAM-out** guides on
both sides of the insertion. Use a guide-design tool (CRISPOR, CHOPCHOP, Benchling,
or the Broad GPP portal) to:

1. Find SpCas9 guides with a canonical `NGG` PAM.
2. Prefer guides with GC 0.40–0.70 and no long homopolymer runs.
3. Check the predicted on-target score and the number of off-target sites.
4. Prefer guides that are unique in the target genome.
5. Confirm the two cuts flank the insertion interval and are not inside a critical
   exon or regulatory element.

The scorer does **not** evaluate guide specificity. A high-scoring donor with a
promiscuous guide is still a bad design.

### Step 3 — Extract the flap sequences

For each junction, take 40–80 nt of genomic sequence immediately flanking the cut:

- **Left flap:** the 40–80 nt immediately upstream of the left cut.
- **Right flap:** the 40–80 nt immediately downstream of the right cut.

Use the same genome build as the guide design. For hg38, you can fetch sequence
from UCSC or Ensembl:

```bash
# Example: 200 bp around a coordinate (1-based, inclusive, Ensembl)
curl -s "https://rest.ensembl.org/sequence/region/human/19:55115700..55115900?content-type=text/plain"
```

Or use the UCSC Genome Browser REST API:

```bash
curl -s "https://api.genome.ucsc.edu/getData/sequence?genome=hg38;chrom=chr19;start=55115700;end=55115900"
```

Verify the fetched sequence against the guide/PAM context. If the guide is on the
minus strand, remember that the plus-strand sequence is the reverse complement.

### Step 4 — Check composition

For each flap, compute:

- GC fraction (target 0.40–0.60; acceptable 0.30–0.70).
- Longest homopolymer run (avoid ≥6; it complicates synthesis and can affect
  hybridization).
- Secondary structure (run RNAfold/NUPACK on the full epegRNA context, not just the
  flap).
- Uniqueness (BLAT/BLAST the flap and guide against the genome).

The scorer implements only the first two checks, plus a simple extreme-GC penalty.

### Step 5 — Build the JSON

The scorer accepts either a top-level list of designs or an object with a
`designs` array. Metadata keys are ignored by the scorer but useful for humans.

Minimal design object:

```json
{
  "name": "MYLOCUS_L60_circ_PAMout_v1",
  "sequence": "ACGT...60nt...",
  "left_flap": "ACGT...60nt...",
  "right_flap": "ACGT...60nt...",
  "orientation": "PAM-out",
  "cargo_kb": 4.2,
  "donor_type": "circular",
  "notes": "Scored on left flap; right flap GC 0.55."
}
```

Full example with locus metadata:

```json
{
  "schema_version": "1.0",
  "disclaimer": "Design-stage candidates; require wet-lab validation.",
  "locus": "MY_LOCUS",
  "gene": "GENE",
  "genome_build": "GRCh38/hg38",
  "coordinate_convention": "0-based, half-open",
  "insertion_interval": {
    "chrom": "chr1",
    "left_cut": 1000000,
    "right_cut": 1000200,
    "replaced_bp": 200
  },
  "guides": {
    "left": {"spacer": "ACGT...20nt...", "pam": "TGG", "strand": "+", "cut_hg38": 1000000},
    "right": {"spacer": "ACGT...20nt...", "pam": "TGG", "strand": "-", "cut_hg38": 1000200}
  },
  "cargo": {"name": "Reporter", "size_kb": 4.2},
  "designs": [
    {
      "name": "MYLOCUS_L60_circ_PAMout_v1",
      "sequence": "ACGT...60nt...",
      "left_flap": "ACGT...60nt...",
      "right_flap": "ACGT...60nt...",
      "orientation": "PAM-out",
      "cargo_kb": 4.2,
      "donor_type": "circular",
      "notes": "Primary candidate."
    }
  ]
}
```

Required fields per design:

| Field | Type | Allowed values / notes |
|---|---|---|
| `name` | string | Unique, human-readable |
| `sequence` | string | 3′ flap used for scoring; ACGT only; if omitted, `left_flap` or `right_flap` is used |
| `orientation` | string | `PAM-out` or `PAM-in` |
| `cargo_kb` | number | Cargo size in kb; must be > 0 |
| `donor_type` | string | `circular` or `linear` |
| `notes` | string | Optional; shown in the output |

Optional fields such as `left_flap`, `right_flap`, `guides`, and
`insertion_interval` are preserved in the source JSON but not used by the scorer.

### Step 6 — Run and interpret

```bash
python3 quadpe_design_scorer.py my_locus_designs.json
python3 quadpe_design_scorer.py my_locus_designs.json --format markdown
python3 quadpe_design_scorer.py my_locus_designs.json --format json -o my_locus_ranked.json
```

The scorer's heuristics:

| Heuristic | Score effect |
|---|---|
| Base | 50 |
| PAM-out | +20 |
| PAM-in | +5 |
| Circular donor | +15 |
| Cargo >10 kb | −1.5 per kb above 10 |
| Flap GC 0.40–0.60 | +15 |
| Flap GC 0.30–0.70 | +5 |
| Flap GC <0.30 or >0.70 | −10 |
| Flap length 30–80 nt | +10 |
| Flap length <20 or >120 nt | −10 |
| Homopolymer run ≥6 | −10 each |
| Tie-break | GC closeness to 0.50, then name |

The score is a **filter**, not a prediction. Two designs that differ by 5 points are
not meaningfully different; two designs that differ by 30 points probably are. Use
the ranking to decide what to synthesize first, then let the wet lab decide.

### Step 7 — Validate before ordering

At minimum:

1. Confirm the guide sequences and cut sites in the target cell line.
2. Run an empirical off-target assay (GUIDE-seq, CHANGE-seq, CIRCLE-seq, or DISCOVER-seq).
3. Sequence-verify the donor, including both flap arms and the cargo junctions.
4. Test the donor in a minigene or surrogate cell line before primary cells/animals.
5. Measure junction purity with ddPCR and long-read sequencing.
6. Check for concatemers, backbone integration, and large deletions.

## What the scorer does not model

- Guide on-target activity or off-target risk.
- Chromatin accessibility, cell-type-specific expression, or developmental timing.
- DNA repair pathway choice, cell cycle, or donor chromatinization.
- LNP/delivery efficiency, biodistribution, or immunogenicity.
- Cargo toxicity, promoter silencing, or polyA read-through.
- Secondary structure of the full epegRNA or donor, beyond a crude GC/homopolymer
  heuristic.
- The difference between a 4 kb and a 26 kb donor beyond a linear size penalty.

These are deliberate omissions, not oversights. A simple, auditable scorer is more
useful than a black box that hides its assumptions.

## Disclaimer

This directory is design-stage computational work. No sequence here has been
validated experimentally. Do not order, administer, or publish these designs as
validated reagents without independent confirmation. All work must comply with
institutional biosafety, IACUC, and regulatory requirements.
