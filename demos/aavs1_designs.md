# AAVS1 Safe-Harbor Demo Designs

> **Design-stage only.** These are computational candidates, not validated reagents.
> Every coordinate, guide, and flap must be verified against GRCh38/hg38, checked for
> off-targets, and tested experimentally before any reagent is ordered or used.

## 1. Locus and cargo

| Field | Value |
|---|---|
| Locus | AAVS1 safe harbor, *PPP1R12C* intron 1 |
| Genome build | GRCh38/hg38 |
| Insertion interval | `chr19:55,115,751–55,115,897` (0-based, half-open) |
| Interval replaced | 146 bp of intronic sequence |
| Cargo | ~4.2 kb promoterless reporter or mini-gene (placeholder) |
| Preferred donor | Circular dsDNA; linear donor included as a comparator |
| Preferred orientation | PAM-out |

AAVS1 is one of the most widely used human safe-harbor loci. It is transcriptionally
permissive in many cell types, but "safe harbor" does **not** mean "no functional
consequences": verify that the 146 bp interval and the insertion do not disrupt
*PPP1R12C* regulatory elements in the cell type you plan to use.

The canonical AAVS1 T2 guide is literature-derived. The right-hand guide is a
candidate selected from hg38 and has **not** been validated for specificity.

## 2. Guide pair

| Junction | Spacer (5′→3′) | PAM | Strand | Cut (hg38, approx.) | Provenance |
|---|---|---|---|---|---|
| Left | `GGGGCCACTAGGGACAGGAT` | `TGG` | − | chr19:55,115,751 | Canonical AAVS1 T2 guide |
| Right | `GCAAACATGCTGTCCTGAAG` | `TGG` | + | chr19:55,115,897 | Candidate PAM-out partner |

Notes:

- The T2 guide's PAM is `TGG` on the minus strand; the corresponding plus-strand
  sequence is `CCA`. Cut coordinates are inferred from the guide + PAM and should be
  treated as approximate (± a few bp).
- Both guides are intended to be used in a PAM-out configuration for a large
  circular donor. Confirm the exact nick positions and donor architecture in the
  QuadPE protocol you are following.
- Run CRISPOR/CHOPCHOP in silico, then GUIDE-seq or an equivalent empirical
  off-target assay in the target cell type.

## 3. Flap sequences

These are 60-nt hg38 excerpts immediately flanking the two cuts. The JSON also
contains 40-nt and 80-nt variants. The scorer evaluates the `sequence` field; for
this demo the scored flap is noted in each design.

| Flap | Length | GC | Sequence (5′→3′) |
|---|---:|---:|---|
| Left | 60 nt | 0.517 | `TAGACCCAATATCAGGAGACTAGGAAGGAGGAGGCCTAAGGATGGGGCTTTTCTGTCACC` |
| Right | 60 nt | 0.600 | `AAGTGGACATAGGGGCCCGGGTTGGAGGAAGAAGACTAGCTGAGCTCTCGGACCCCTGGA` |
| Right | 40 nt | 0.575 | `AAGTGGACATAGGGGCCCGGGTTGGAGGAAGAAGACTAGC` |
| Right | 80 nt | 0.600 | `AAGTGGACATAGGGGCCCGGGTTGGAGGAAGAAGACTAGCTGAGCTCTCGGACCCCTGGAAGATGCCATGACAGGGGGCT` |

The left 60-mer has GC 0.517; the right 60-mer has GC 0.600. Both are inside the
0.40–0.60 preferred window (0.600 is the inclusive upper edge). No 6-nt homopolymer
run is present in the 40- or 60-nt flaps.

## 4. Ranked designs

Command:

```bash
python3 quadpe_design_scorer.py demos/aavs1_designs.json
```

| Rank | Design | Score | GC | Orientation | Donor | Cargo (kb) | Notes |
|---:|---|---:|---:|---|---|---:|---|
| 1 | `AAVS1_T2_L60_R146_circ_PAMout_v1` | 110 | 0.517 | PAM-out | circular | 4.2 | Scored on 60-nt left flap (GC 0.517); right 60-nt flap GC 0.6. Preferred architecture: PAM-out + circular. |
| 2 | `AAVS1_T2_R40_R146_circ_PAMout_v1` | 110 | 0.575 | PAM-out | circular | 4.2 | Scored on 40-nt right flap (GC 0.575); left 60-nt flap GC 0.517. Shorter right arm; check junction efficiency. |
| 3 | `AAVS1_T2_R60_R146_circ_PAMout_v1` | 110 | 0.600 | PAM-out | circular | 4.2 | Scored on 60-nt right flap (GC 0.6); left 60-nt flap GC 0.517. Preferred architecture: PAM-out + circular. |
| 4 | `AAVS1_T2_R80_R146_circ_PAMout_v1` | 110 | 0.600 | PAM-out | circular | 4.2 | Scored on 80-nt right flap (GC 0.6); left 60-nt flap GC 0.517. Longer arm; check synthesis and secondary structure. |
| 5 | `AAVS1_T2_L60_R146_circ_PAMin_v1` | 95 | 0.517 | PAM-in | circular | 4.2 | PAM-in comparator; expected lower priority for large cargo under the published QuadPE heuristics. |
| 6 | `AAVS1_T2_L60_R146_linear_PAMout_v1` | 95 | 0.517 | PAM-out | linear | 4.2 | Linear-donor comparator; circular donors retain large-cargo efficiency better in the published QuadPE data. |

Plain-text output:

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

## 5. Interpretation

- **The top four designs tie at 110.** That is expected: they are all PAM-out,
  circular, 4.2 kb, and inside the GC/length windows. The tie-break in the scorer is
  GC closeness to 0.50, then name; it does **not** mean the first row is biologically
  superior.
- **The 60-nt left and 60-nt right designs are the primary candidates.** They keep
  both arms at the literature-preferred length and avoid the 40-nt short-arm risk
  and the 80-nt synthesis/secondary-structure risk.
- **PAM-in and linear donors score 15 points lower.** They are useful as
  architecture controls, not as the lead candidates.
- **AAVS1 is a safe harbor, not a guaranteed expression cassette.** The cargo
  promoter, polyA, insulator, and copy-number need independent validation. A
  promoterless reporter is useful for measuring integration, not for therapeutic
  expression.

## 6. Validation checklist

- [ ] Confirm the T2 and right-hand guide sequences against the target cell line's
      genome (cell-line CNVs/SNPs can alter the site).
- [ ] Run CRISPOR/CHOPCHOP for the right-hand guide; check on-target score and
      predicted off-targets.
- [ ] Run GUIDE-seq or CHANGE-seq in the target cell type.
- [ ] Verify the 146 bp interval does not contain a *PPP1R12C* regulatory element
      that matters in that cell type.
- [ ] Sequence-verify the circular donor, including both flap arms and the
      cargo–backbone junctions.
- [ ] Measure left and right junction purity by ddPCR and long-read sequencing.
- [ ] Check for concatemers, backbone integration, and large deletions.
- [ ] Confirm the cargo is expressed (reporter) or the mini-gene is functional.

## 7. Files

- `demos/aavs1_designs.json` — machine-readable designs, guides, coordinates, and
  metadata.
- `demos/aavs1_designs.md` — this document.
- `demos/README.md` — how to adapt the scorer to a new locus.
- `LARGE_KNOCKIN_ATTACK_REPORT.md` — performance envelope and experimental matrix.
- `protocols/expanded_in_vivo_protocol.md` — delivery and analytics outline.

---

**Status:** design-stage / computational. No wet-lab data were generated for this
demo. The sequences are real hg38 excerpts, but the guides and donor architecture
are candidates requiring experimental validation.
