# CFTR Exon 1 / Intron 1 Demo Designs

> **Design-stage only.** These are computational candidates, not validated reagents.
> Every coordinate, guide, and flap must be verified against GRCh38/hg38, checked for
> off-targets, and tested experimentally before any reagent is ordered or used.

## 1. Locus and cargo

| Field | Value |
|---|---|
| Locus | *CFTR* exon 1 / intron 1 boundary |
| Genome build | GRCh38/hg38 |
| Insertion interval | `chr7:117,480,204–117,480,322` (0-based, half-open) |
| Interval replaced | 118 bp of intron 1 |
| Exon 1 end | chr7:117,480,149 (approx.) |
| Intron-1 offset | 55 bp downstream of the exon 1 splice donor |
| Cargo | ~4.6 kb splice-acceptor mini-CFTR corrective cassette (exons 2–27; conceptual) |
| Preferred donor | Circular dsDNA; linear donor included as a comparator |
| Preferred orientation | PAM-out |

### Biological concept

This demo explores a **promoterless, splice-acceptor corrective cassette** inserted
into *CFTR* intron 1, leaving the endogenous promoter and exon 1 (including the start
codon and signal peptide) intact. The cassette would begin with a splice acceptor,
followed by a codon-optimized CFTR cDNA from exon 2 onward and a polyA signal. The
endogenous exon 1 donor would splice to the cassette acceptor, restoring a full-length
CFTR transcript for early-exon loss-of-function alleles.

This is a **conceptual design**, not a validated therapeutic strategy. Critical
unknowns include:

- Whether the exon 1–cassette splice is efficient and in-frame in airway and
  intestinal epithelia.
- Whether the 118 bp replacement or the cassette insertion disrupts *CFTR* intron 1
  regulatory elements.
- Whether a 4.6 kb cDNA is packageable and stable in the chosen delivery system.
- Whether endogenous *CFTR* promoter activity is sufficient in the target cell type.

A minigene assay and endogenous-locus RT-PCR should precede any large-animal or
clinical work.

## 2. Guide pair

| Junction | Spacer (5′→3′) | PAM | Strand | Cut (hg38, approx.) | Provenance |
|---|---|---|---|---|---|
| Left | `ACACACGCCCTCCTCTTTCG` | `TGG` | − | chr7:117,480,204 | Candidate PAM-out guide |
| Right | `CAGAAAGCATTAAGAAGAGA` | `TGG` | + | chr7:117,480,322 | Candidate PAM-out guide |

Notes:

- The left guide's PAM is `TGG` on the minus strand; the corresponding plus-strand
  sequence is `CCA`. Cut coordinates are inferred from the guide + PAM and should be
  treated as approximate (± a few bp).
- The right guide has a relatively low GC content (0.35). Confirm it is active in
  the target cell type and check for off-targets.
- The left guide sits 55 bp into intron 1; the right guide is 173 bp into intron 1.
  Both are intronic, so the exon 1 coding sequence is not directly disrupted by the
  nicks.
- Run CRISPOR/CHOPCHOP, then GUIDE-seq or an equivalent empirical assay.

## 3. Flap sequences

These are hg38 excerpts immediately flanking the two cuts. The JSON also contains
40-nt and 80-nt variants. The scorer evaluates the `sequence` field; for this demo the
scored flap is noted in each design.

| Flap | Length | GC | Sequence (5′→3′) |
|---|---:|---:|---|
| Left | 60 nt | 0.600 | `TCAGGTGAGAAGGTGGCCAACCGAGCTTCGGAAAGACACGTGCCCACGAAAGAGGAGGGC` |
| Right | 60 nt | 0.383 | `AGATGGAAGAATGAACTGAAGCTGATTGAATAGAGAGCCACATCTACTTGCAACTGAAAA` |
| Right | 40 nt | 0.400 | `AGATGGAAGAATGAACTGAAGCTGATTGAATAGAGAGCCA` |
| Left | 80 nt | 0.537 | `CGTTGTCTCCAAACTTTTTTTCAGGTGAGAAGGTGGCCAACCGAGCTTCGGAAAGACACGTGCCCACGAAAGAGGAGGGC` |

The 60-nt right flap is **AT-rich (GC 0.383)**, which is a real property of *CFTR*
intron 1, not a typo. The scorer gives it +5 rather than +15 and ranks it below the
GC-balanced designs. The 80-nt left flap contains a `TTTTTTT` run, so the heuristic
subtracts 10; this is a synthesis/assembly caution, not a claim that the flap cannot
work.

## 4. Ranked designs

Command:

```bash
python3 quadpe_design_scorer.py demos/cftr_designs.json
```

| Rank | Design | Score | GC | Orientation | Donor | Cargo (kb) | Notes |
|---:|---|---:|---:|---|---|---:|---|
| 1 | `CFTR_IVS1_L60_R118_circ_PAMout_v1` | 110 | 0.600 | PAM-out | circular | 4.6 | Scored on 60-nt left flap (GC 0.6); right 60-nt flap is AT-rich (GC 0.383). PAM-out + circular. |
| 2 | `CFTR_IVS1_R40_R118_circ_PAMout_v1` | 110 | 0.400 | PAM-out | circular | 4.6 | Scored on 40-nt right flap (GC 0.4); left 60-nt flap GC 0.6. The right 40-mer sits exactly at the GC 0.40 boundary. |
| 3 | `CFTR_IVS1_L80_R118_circ_PAMout_v1` | 100 | 0.537 | PAM-out | circular | 4.6 | Scored on 80-nt left flap (GC 0.537); contains a T6 homopolymer, so the heuristic subtracts 10. Longer arm may improve homology but needs synthesis QC. |
| 4 | `CFTR_IVS1_R60_R118_circ_PAMout_v1` | 100 | 0.383 | PAM-out | circular | 4.6 | Scored on 60-nt right flap (GC 0.383); AT-rich intron 1 sequence. Consider flap re-encoding or a different landing site. |
| 5 | `CFTR_IVS1_L60_R118_circ_PAMin_v1` | 95 | 0.600 | PAM-in | circular | 4.6 | PAM-in comparator; expected lower priority for large cargo. |
| 6 | `CFTR_IVS1_L60_R118_linear_PAMout_v1` | 95 | 0.600 | PAM-out | linear | 4.6 | Linear-donor comparator; circular donors are preferred for large cargo. |

Plain-text output:

```text
=== QuadPE Design Scorer Output ===
Rank  Name                                       Score   GC     Orient    Donor     Cargo  Notes
------------------------------------------------------------------------------------------------------------------------------------
1     CFTR_IVS1_L60_R118_circ_PAMout_v1          110.0   0.6    PAM-out   circular  4.6    Scored on 60-nt left flap (GC 0.6); right 60-nt flap is AT-rich (GC 0.383). PAM-out + circular.
2     CFTR_IVS1_R40_R118_circ_PAMout_v1          110.0   0.4    PAM-out   circular  4.6    Scored on 40-nt right flap (GC 0.4); left 60-nt flap GC 0.6. The right 40-mer sits exactly at the GC 0.40 boundary.
3     CFTR_IVS1_L80_R118_circ_PAMout_v1          100.0   0.537  PAM-out   circular  4.6    Scored on 80-nt left flap (GC 0.537); contains a T6 homopolymer, so the heuristic subtracts 10. Longer arm may improve homology but needs synthesis QC. [structure/homopolymer penalty: -10]
4     CFTR_IVS1_R60_R118_circ_PAMout_v1          100.0   0.383  PAM-out   circular  4.6    Scored on 60-nt right flap (GC 0.383); AT-rich intron 1 sequence. Consider flap re-encoding or a different landing site.
5     CFTR_IVS1_L60_R118_circ_PAMin_v1           95.0    0.6    PAM-in    circular  4.6    PAM-in comparator; expected lower priority for large cargo.
6     CFTR_IVS1_L60_R118_linear_PAMout_v1        95.0    0.6    PAM-out   linear    4.6    Linear-donor comparator; circular donors are preferred for large cargo.

NOTE: Design-stage candidates only. Scores are heuristic prioritization aids, not predictions of editing efficiency. All designs require wet-lab validation and off-target analysis.
```

## 5. Interpretation

- **The two top designs use the GC-balanced left arm or the 40-nt right arm.** They
  are the best compromise between the published flap rules and the reality of an
  AT-rich intron.
- **The 60-nt right arm is the weak point.** GC 0.383 is below the preferred window.
  Options: (i) use the 40-nt right arm; (ii) re-encode the right flap with silent
  changes if the donor design allows it; (iii) move the right cut to a more
  GC-balanced site, accepting a larger replacement interval; (iv) test the AT-rich
  arm empirically and let the scorer's caution inform, not dictate, the experiment.
- **The 80-nt left arm is not automatically better.** The T6 run triggers the
  homopolymer penalty and can complicate synthesis. If a longer arm is needed for
  homology, order it as a sequence-verified fragment and check the secondary
  structure.
- **PAM-in and linear donors are controls.** They score 15 points lower and should
  not be the lead architecture.

### Score vs. uniqueness trade-off

A scan of the same 10 kb window found GC-balanced guide pairs ~3.5–4.2 kb into
intron 1 that score higher under these heuristics. Several sit in Alu-rich sequence,
so their in-silico score is **not** a specificity endorsement. The exon 1/intron 1
boundary site is kept as the primary demo because it is unique, biologically
motivated, and closer to the endogenous splice donor. This is exactly the kind of
trade-off the scorer cannot make for you: it ranks composition, not chromatin,
uniqueness, or splicing.

## 6. Validation checklist

- [ ] Confirm the exon 1/intron 1 coordinates and the 55 bp offset in the target
      genome; check for SNPs/CNVs in the cell line.
- [ ] Run CRISPOR/CHOPCHOP on both guides; pay particular attention to the low-GC
      right guide.
- [ ] Run GUIDE-seq or CHANGE-seq in the target cell type.
- [ ] Build a minigene with exon 1 + the splice-acceptor cassette and confirm
      splicing and reading frame by RT-PCR.
- [ ] Check that the 118 bp replacement and the cassette do not disrupt *CFTR*
      intron 1 regulatory elements.
- [ ] Sequence-verify the circular donor, including the splice acceptor, cDNA
      junctions, polyA, and both flap arms.
- [ ] Measure left/right junctions by ddPCR and long-read sequencing.
- [ ] Check for concatemers, backbone integration, and large deletions.
- [ ] Confirm CFTR protein expression and function (e.g. chloride transport assay)
      in a relevant cell model.

## 7. Files

- `demos/cftr_designs.json` — machine-readable designs, guides, coordinates, and
  metadata.
- `demos/cftr_designs.md` — this document.
- `demos/README.md` — how to adapt the scorer to a new locus.
- `LARGE_KNOCKIN_ATTACK_REPORT.md` — performance envelope and experimental matrix.
- `protocols/expanded_in_vivo_protocol.md` — delivery and analytics outline.

---

**Status:** design-stage / computational. No wet-lab data were generated for this
demo. The sequences are real hg38 excerpts, but the guides, cassette, and donor
architecture are candidates requiring experimental validation.
