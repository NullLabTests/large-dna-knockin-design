# Large DNA Knock-in Design Toolkit

**QuadPE · circular donors · locus-specific design scoring · in vivo protocol planning**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![GitHub stars](https://img.shields.io/github/stars/NullLabTests/large-dna-knockin-design?style=social)](https://github.com/NullLabTests/large-dna-knockin-design/stargazers)
[![Status: design-stage](https://img.shields.io/badge/status-design--stage%20%2F%20computational-orange.svg)](#status-and-limitations)
[![Topic: large knock-in](https://img.shields.io/badge/topic-large%20knock--in-purple.svg)](#)

Precise insertion of multi-kilobase DNA into primary cells and tissues remains the
rate-limiting step for therapeutic gene editing. This repository packages a
transparent design scorer, a ranked experimental matrix, locus-specific AAVS1 and
CFTR demos built from real hg38 sequence, and a planning outline for in vivo
QuadPE + circular-donor delivery.

> **Design-stage / computational.** No wet-lab data were generated here. All
> sequences, guides, scores, and protocols are candidates requiring experimental
> validation. This is not medical advice.

---

## Table of contents

- [Why large knock-ins are the remaining barrier](#why-large-knock-ins-are-the-remaining-barrier)
- [Current performance envelope](#current-performance-envelope)
- [What is in this repository](#what-is-in-this-repository)
- [Installation](#installation)
- [Usage](#usage)
- [Scoring model](#scoring-model)
- [Ranked experimental matrix](#ranked-experimental-matrix)
- [Locus-specific demos](#locus-specific-demos)
- [In vivo protocol](#in-vivo-protocol)
- [Roadmap](#roadmap)
- [Citation and acknowledgments](#citation-and-acknowledgments)
- [Contributing](#contributing)
- [License](#license)
- [Status and limitations](#status-and-limitations)

---

## Why large knock-ins are the remaining barrier

The 2025–2026 literature moved the in-vitro and primary-cell ceiling dramatically.
QuadPE reaches ~40% for multi-kb cargos and ~14% for a 26 kb cargo in cell lines,
works in primary T cells and post-mitotic neurons, and is DSB-free. Prime Assembly,
PRIME-In, optimized ISCro4, and structure-guided CAST engineering provide
complementary routes.

That does **not** mean large knock-ins are solved. The hardest remaining problem is
the combination of:

1. **Cargo size.** A 3–26 kb donor is harder to package, deliver, and retain than a
   small edit. Efficiency falls as cargo grows, and the failure modes change:
   truncated donors, concatemers, backbone integration, and large deletions.
2. **Cell state.** Primary cells and post-mitotic cells repair DNA differently from
   transformed cell lines. A design that works in HEK293T may fail in hepatocytes,
   T cells, or neurons.
3. **In vivo delivery.** The editor (PE mRNA + four epegRNAs) and the donor must
   reach the same nucleus at the same time. LNPs optimized for small mRNA edits are
   not automatically optimized for a large circular DNA donor.
4. **Purity.** A 5% precise insertion is not useful if it comes with 5% large
   rearrangements. Junction purity, on-target/off-target ratio, and toxicity matter
   as much as the headline efficiency.

This repository is a design-stage attack on those four problems. It does not claim
to solve delivery or repair biology; it makes the design choices explicit,
comparable, and testable.

## Current performance envelope

Published values summarized from the accompanying report. These are **not**
independent measurements from this repository.

| System | Max cargo | Typical efficiency (cell lines) | Primary / non-dividing | DSB? | Notes |
|---|---:|---|---|---|---|
| QuadPE | 26 kb | ~40% (multi-kb), ~14% (26 kb) | Yes (T cells, neurons) | No | Best current option for large size |
| Prime Assembly | ~12 kb | High for mid-size | Yes | No | Flap-guided |
| PRIME-In | ~9 kb | High | Yes | No | |
| ISCro4 (optimized) | Multi-kb | ~20% insertion | Demonstrated | No | Megabase rearrangements |
| Engineered CAST | Multi-kb | 100× boost reported | Improving | No | Structure-guided |
| RED-CRISPR (HDR) | ~8 kb | Up to 45% (ex vivo) | Yes | Yes | Still useful |

**Read this table carefully.** The percentages are from different assays, cell
types, cargos, and timepoints. They are not a head-to-head benchmark. The practical
question is not "which system has the biggest number?" but "which system gives a
precise, intact insertion in *my* cell type with acceptable toxicity?"

## What is in this repository

| Path | Purpose |
|---|---|
| `quadpe_design_scorer.py` | Pure-stdlib scorer with JSON input and table/Markdown/JSON output |
| `ranked_experimental_matrix.csv` | Machine-readable prioritization of six experiments |
| `LARGE_KNOCKIN_ATTACK_REPORT.md` | Design synthesis, performance envelope, hybrid strategies, limitations |
| `min_viable_in_vivo_protocol.md` | One-page minimum-viable mouse liver experiment |
| `protocols/expanded_in_vivo_protocol.md` | Expanded components, LNP adaptation, analytics, go/no-go criteria |
| `demos/aavs1_designs.json` / `.md` | AAVS1 safe-harbor designs from real hg38 flanks |
| `demos/cftr_designs.json` / `.md` | CFTR exon 1 / intron 1 corrective-cassette designs |
| `demos/README.md` | How to adapt the scorer to a new locus |
| `tests/test_scorer.py` | Unit tests for scoring, JSON loading, and output formats |
| `design_scorer_output.txt` | Example scorer run on the built-in smoke-test designs |

## Installation

```bash
git clone https://github.com/NullLabTests/large-dna-knockin-design.git
cd large-dna-knockin-design
python3 -m pip install -r requirements.txt
```

The scorer uses only the Python standard library. `requirements.txt` is
intentionally dependency-free; Python 3.11+ is recommended and exercised in CI.

## Usage

Run the built-in smoke-test designs:

```bash
python3 quadpe_design_scorer.py
```

Run the AAVS1 demo:

```bash
python3 quadpe_design_scorer.py demos/aavs1_designs.json
```

```text
=== QuadPE Design Scorer Output ===
Rank  Name                                       Score   GC     Orient    Donor     Cargo  Notes
------------------------------------------------------------------------------------------------------------------------------------
1     AAVS1_T2_L60_R146_circ_PAMout_v1           110.0   0.517  PAM-out   circular  4.2    Scored on 60-nt left flap (GC 0.517); right 60-nt flap GC 0.6. Preferred architecture: PAM-out + circular.
2     AAVS1_T2_R40_R146_circ_PAMout_v1           110.0   0.575  PAM-out   circular  4.2    Scored on 40-nt right flap (GC 0.575); left 60-nt flap GC 0.517. Shorter right arm; check junction efficiency.
3     AAVS1_T2_R60_R146_circ_PAMout_v1           110.0   0.6    PAM-out   circular  4.2    Scored on 60-nt right flap (GC 0.6); left 60-nt flap GC 0.517. Preferred architecture: PAM-out + circular.
4     AAVS1_T2_R80_R146_circ_PAMout_v1           110.0   0.6    PAM-out   circular  4.2    Scored on 80-nt right flap (GC 0.6); left 60-nt flap GC 0.517. Longer arm; check synthesis and secondary structure.
5     AAVS1_T2_L60_R146_circ_PAMin_v1            95.0    0.517  PAM-in    circular  4.2    PAM-in comparator; expected lower priority for large cargo under the published QuadPE heuristics.
6     AAVS1_T2_L60_R146_linear_PAMout_v1         95.0    0.517  PAM-out   linear    4.2    Linear-donor comparator; circular donors retain large-cargo efficiency better in the published QuadPE data.

NOTE: Design-stage candidates only. Scores are heuristic prioritization aids, not predictions of editing efficiency. All designs require wet-lab validation and off-target analysis.
```

Other output modes:

```bash
# Markdown table, suitable for a README or lab notebook
python3 quadpe_design_scorer.py demos/cftr_designs.json --format markdown

# JSON, suitable for downstream scripts
python3 quadpe_design_scorer.py demos/aavs1_designs.json demos/cftr_designs.json \
  --format json -o ranked.json

# Filter and write to a file
python3 quadpe_design_scorer.py demos/cftr_designs.json --min-score 100 -o cftr_top.txt
```

### JSON input

A design file can be a top-level list or an object with a `designs` array. Each
design needs:

| Field | Allowed values |
|---|---|
| `name` | Non-empty string |
| `sequence` | 3′ flap sequence, ACGT only (falls back to `left_flap` / `right_flap`) |
| `orientation` | `PAM-out` or `PAM-in` |
| `cargo_kb` | Number > 0 |
| `donor_type` | `circular` or `linear` |
| `notes` | Optional string |

See `demos/README.md` for a full schema and a worked example.

## Scoring model

The scorer is deliberately simple and auditable. It is a **filter**, not a
mechanistic predictor.

| Heuristic | Score effect |
|---|---:|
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
| Homopolymer run ≥6 | −10 per base type (A/T/G/C) with a run |
| Tie-break | GC closeness to 0.50, then name |

The score is unchanged by the tie-break. Ties are common by design: the model uses
coarse bins, so a 5-point difference is not meaningful. Use the ranking to decide
what to synthesize first, then let the wet lab decide.

**What the scorer does not model:** guide activity, off-target risk, chromatin,
cell-type-specific repair, delivery, immunogenicity, cargo toxicity, promoter
silencing, or full epegRNA secondary structure. Those are separate experiments, not
scoring parameters.

## Ranked experimental matrix

Source: `ranked_experimental_matrix.csv`. "Highest information gain first" — the
ordering is about what to learn next, not just what is easiest.

| Priority | Experiment | Rationale | Expected readout | Success bar | Status |
|---:|---|---|---|---|---|
| 1 | QuadPE + optimized PE-LNP (circular donor) in mouse liver | PE-LNPs already achieve high small-edit rates in liver; circular donors retain efficiency better at large size | ddPCR precise junctions + long-read cargo integrity in bulk liver | ≥5% precise 3–5 kb insertion after 1 dose | Design ready |
| 2 | Same system in primary human hepatocytes | Bridge from mouse liver to human primary cells | Efficiency + viability + junction purity | ≥3–5% with low large deletions | Design ready |
| 3 | QuadPE install of minimal ISCro4 site then ISCro4 payload | Separates precision targeting from large cargo mobility; ISCro4 is compact/single-effector | Functional handoff demonstrated by junction + cargo PCR | Detectable precise large insertion via handoff | Design ready |
| 4 | Structure-guided CAST or ISCro4 variants using 2026 cryo-EM | 100× activity boost already shown; further interfaces available for design | Bacterial then mammalian activity assays | Additional 3–5× activity or specificity gain | Design ready |
| 5 | Repair modulator screen on QuadPE | Known PE/HDR boosters may improve junction purity | Efficiency and purity with/without modulators | Additive improvement without toxicity | Design ready |
| 6 | Muscle or CNS targeted delivery versions | Extrahepatic remains the hardest remaining barrier | Tissue-specific precise insertion rate | Any detectable precise multi-kb insertion | Design ready |

> Every row in `ranked_experimental_matrix.csv` also carries
> `disclaimer = Design-stage; requires wet-lab validation`.

## Locus-specific demos

Two real, well-characterized targets are included. Both use hg38 sequence rather
than synthetic placeholders, and both are explicitly design-stage.

| Demo | Locus | Cargo | Lead design | Score | Details |
|---|---|---|---:|---:|---|
| AAVS1 | *PPP1R12C* intron 1, chr19:55,115,751–55,115,897 | ~4.2 kb reporter/mini-gene | `AAVS1_T2_L60_R146_circ_PAMout_v1` | 110 | [`demos/aavs1_designs.md`](demos/aavs1_designs.md) |
| CFTR | *CFTR* exon 1 / intron 1, chr7:117,480,204–117,480,322 | ~4.6 kb splice-acceptor mini-CFTR cassette | `CFTR_IVS1_L60_R118_circ_PAMout_v1` | 110 | [`demos/cftr_designs.md`](demos/cftr_designs.md) |

### AAVS1

- Canonical AAVS1 T2 guide (`GGGGCCACTAGGGACAGGAT`) plus a candidate PAM-out
  right-hand guide.
- 146 bp intronic interval replaced by a ~4.2 kb cargo.
- Flap GC 0.517 / 0.600; top designs score 110.
- Good first demo because the locus is well characterized and the sequence is
  GC-balanced.

### CFTR

- Exon 1 / intron 1 landing site 55 bp downstream of the splice donor, leaving the
  endogenous promoter and exon 1 intact.
- 118 bp intronic interval replaced by a conceptual splice-acceptor mini-CFTR
  cassette.
- Left flap GC 0.600; right flap GC 0.383 (AT-rich intron 1). The scorer flags the
  right arm rather than hiding it.
- The demo discusses the score-vs-uniqueness trade-off: a GC-rich site ~3.5 kb into
  intron 1 scores higher but sits in Alu-rich sequence, so it is not automatically
  better.

### Adapting to a new locus

See [`demos/README.md`](demos/README.md) for the step-by-step workflow: define the
insertion interval, select PAM-out guides, extract 40–80 nt flaps, check GC and
homopolymers, build the JSON, run the scorer, and validate before ordering.

## In vivo protocol

- [`min_viable_in_vivo_protocol.md`](min_viable_in_vivo_protocol.md) — one-page
  mouse liver experiment: PE mRNA, four epegRNAs, circular donor, PE-LNP, ddPCR and
  long-read readouts, ≥5% go/no-go.
- [`protocols/expanded_in_vivo_protocol.md`](protocols/expanded_in_vivo_protocol.md)
  — component/QC tables, donor architecture, epegRNA parameters, LNP formulation
  adaptation, ddPCR primer placeholders, long-read analysis, off-target assays,
  safety endpoints, and tiered go/no-go criteria.

The protocol is written for liver because PE-LNP delivery is best characterized
there. Extrahepatic delivery (muscle, CNS, primary T cells) is a separate
optimization problem and is discussed explicitly.

## Roadmap

### Near term (0–3 months)

- [ ] Validate AAVS1 and CFTR guides with CRISPOR/CHOPCHOP and an empirical
      off-target assay.
- [ ] Sequence-verify the circular donors, including both flap arms and cargo
      junctions.
- [ ] Run cell-line minigene / junction assays for the top two designs per locus.
- [ ] Benchmark the scorer against published QuadPE designs to calibrate the
      heuristics.

### Mid term (3–9 months)

- [ ] Test the top AAVS1 and CFTR donors in primary human hepatocytes or
      iPSC-derived hepatocytes.
- [ ] Run the LNP co-encapsulation matrix (mRNA + four epegRNAs + circular DNA).
- [ ] Execute the mouse liver study in `protocols/expanded_in_vivo_protocol.md`.
- [ ] Add long-read junction analysis and a reproducible analysis notebook.

### Long term (9–18 months)

- [ ] Extrahepatic delivery (muscle, CNS) with tissue-tropic LNPs or alternative
      vehicles.
- [ ] QuadPE-installed ISCro4 landing pad + payload handoff.
- [ ] Structure-guided CAST/ISCro4 variants.
- [ ] Community benchmark: shared loci, shared donors, shared readouts.

## Citation and acknowledgments

This repository is a **design-stage synthesis**, not a primary research paper. It is
grounded in published 2025–2026 work on:

- QuadPE (*Nature*, 2026).
- PE-LNP liver delivery (2026).
- ISCro4 bridge recombinase (2025–2026).
- Structure-guided CAST engineering and cryo-EM (2026).

See [`LARGE_KNOCKIN_ATTACK_REPORT.md`](LARGE_KNOCKIN_ATTACK_REPORT.md) for the
performance envelope and the caveats. Add the exact paper citations and DOIs before
using this work in a grant or publication.

If you use the toolkit, cite the repository:

```bibtex
@misc{largednaknockin2026,
  title        = {Large DNA Knock-in Design Toolkit},
  author       = {NullLabTests and contributors},
  year         = {2026},
  howpublished = {\url{https://github.com/NullLabTests/large-dna-knockin-design}},
  note         = {Design-stage computational toolkit; requires wet-lab validation}
}
```

A [`CITATION.cff`](CITATION.cff) file is included for GitHub's citation UI.

## Contributing

Contributions are welcome, especially:

- New locus-specific demos with real, verifiable coordinates.
- Corrections to the scoring heuristics or the performance envelope.
- Tests, documentation, and reproducibility improvements.
- Negative results and failure modes (these are especially valuable).

Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. Do
not submit fabricated efficiencies, unverifiable sequences, or claims of wet-lab
validation without data.

## License

MIT © 2026 NullLabTests and contributors. See [`LICENSE`](LICENSE).

## Status and limitations

- **Design-stage / computational.** No wet-lab data were generated for this
  repository.
- **Scores are heuristics.** They rank composition and architecture, not biological
  efficiency.
- **Sequences are real hg38 excerpts where stated, but the guides are candidates.**
  Cut positions are inferred from guide + PAM and may be off by a few bp.
- **The CFTR cassette is conceptual.** Splicing, reading frame, and regulatory
  effects require experimental validation.
- **Delivery is not solved.** A negative in vivo result may reflect LNP/donor
  delivery rather than QuadPE biology.
- **Not medical advice.** Do not order, administer, or publish these designs as
  validated reagents without independent confirmation and institutional approval.

---

**Maintainer:** NullLabTests and contributors · **Status:** design-stage /
computational · **License:** MIT
