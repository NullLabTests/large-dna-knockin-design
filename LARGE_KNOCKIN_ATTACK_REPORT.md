# High-Efficiency In Vivo Large DNA Knock-ins
## Computational Attack & Design Synthesis

> **Design-stage synthesis — not a wet-lab result.** All efficiencies are from the
> published literature summarized below. All sequences, guides, and protocols require
> experimental validation. See `README.md` for the repository guide and `demos/` for
> locus-specific candidate designs.

**Date:** 2026-11-27  
**Status:** Design-stage synthesis and prioritization. Not a wet-lab result.  
**Target problem:** Practically feasible multi-kb (3–26 kb) precise insertion in primary cells and in vivo.

### Executive Summary
2025–2026 literature has moved the in-vitro / primary-cell ceiling dramatically. QuadPE (Nature 2026) reaches ~40% for multi-kb and ~14% for 26 kb cargos in cell lines, and functions in primary T cells and post-mitotic neurons. ISCro4 bridge recombinase and structure-guided CAST engineering provide complementary routes.  

The remaining rate-limiting step for therapeutic impact is **in vivo delivery of large donor DNA together with the multi-component RNA/protein set**, with acceptable efficiency, purity, and toxicity.

This artifact package provides:
- A runnable design-scoring script (heuristics from published QuadPE rules), with
  JSON input and table/Markdown/JSON output
- Ranked experimental matrix
- Concrete hybrid strategies
- Locus-specific candidate designs for AAVS1 and CFTR, built from real hg38 flanks
- Minimum-viable and expanded in vivo experiment outlines
- Tests and CI for the scorer

All claims are grounded in the cited 2025–2026 papers. No invented efficiencies.

### Current Performance Envelope (published)
| System              | Max cargo | Typical efficiency (cell lines) | Primary / non-dividing | DSB? | Notes |
|---------------------|-----------|---------------------------------|------------------------|------|-------|
| QuadPE              | 26 kb    | ~40% (multi-kb), ~14% (26 kb)  | Yes (T cells, neurons) | No   | Best for large size |
| Prime Assembly      | ~12 kb   | High for mid-size              | Yes                    | No   | Flap-guided |
| PRIME-In            | ~9 kb    | High                           | Yes                    | No   | |
| ISCro4 (optimized)  | Multi-kb | ~20% insertion                 | Demonstrated           | No   | Megabase rearrangements |
| Engineered CAST     | Multi-kb | 100× boost reported            | Improving              | No   | Structure-guided |
| RED-CRISPR (HDR)    | ~8 kb    | Up to 45% (ex vivo)            | Yes                    | Yes  | Still useful |

### Ranked Experimental Matrix (highest information gain first)

| Priority | Experiment | Rationale | Expected readout | Success bar |
|----------|------------|-----------|------------------|-------------|
| 1 | QuadPE + optimized PE-LNP (circular donor) in mouse liver | PE-LNPs already hit ~49% for small PE in liver; co-package 4 epegRNAs + PE mRNA + circular donor | ddPCR / long-read junction purity in bulk liver | ≥5% precise 3–5 kb insertion after 1 dose |
| 2 | Same system in primary human hepatocytes or iPSC-derived hepatocytes | Bridge to human primary | Same + viability | ≥3–5% with low large deletions |
| 3 | QuadPE install of minimal ISCro4 recognition site → ISCro4 payload mobility | Separates targeting from large cargo movement; ISCro4 is compact | Junction + cargo integrity | Functional handoff demonstrated |
| 4 | Structure-guided variants of type I-F3 CAST or ISCro4 (using 2026 cryo-EM) | 100× activity already shown; further interfaces available | Bacterial then mammalian activity | Another 3–5× gain |
| 5 | Repair modulator screen (AZD7648, etc.) on top of QuadPE | Known PE/HDR boosters | Junction purity & efficiency | Additive improvement without toxicity |
| 6 | Muscle or CNS targeted LNP/VLP versions | Extrahepatic remains hardest | Tissue-specific editing rate | Any detectable precise insertion |

### Hybrid Strategies (ambitious but grounded)
1. **QuadPE-LNP circular donor** — Highest near-term probability. Use circular donors (better retention of efficiency at large size per QuadPE data) and the published PE-LNP optimization workflow (mRNA design, epegRNA 3′ motifs, stoichiometry).
2. **PE-installed landing pad + ISCro4** — Install a short bridge-recognition sequence with twin-PE or QuadPE, then deliver compact ISCro4 mRNA + bridge RNA for the large cargo. Leverages ISCro4’s single-effector nature.
3. **CAST protein design** — Map the new type I-F3 cryo-EM interfaces; design stabilizing mutations at TnsB–TnsC and TnsB–DNA contacts. Test in the same bacterial-to-mammalian pipeline already shown to work.
4. **Donor chemistry** — Prefer circular; test 3′-overhang dsDNA or lightly cross-linked donors if classical HDR components are mixed in.

### Example Design Scoring
The included `quadpe_design_scorer.py` implements published heuristics:
- PAM-out preferred for large cargo
- Circular donor bonus
- Flap length 30–80 nt ideal
- GC 0.4–0.6 preferred
- Size penalty above 10 kb
- Secondary-structure / extreme-GC penalty

Run output from the built-in smoke-test designs:

```text
=== QuadPE Design Scorer Output ===
Rank  Name                                       Score   GC     Orient    Donor     Cargo  Notes
------------------------------------------------------------------------------------------------------------------------------------
1     AAVS1_PAM-out_circ_v1                      110.0   0.5    PAM-out   circular  4.2    Ideal length, circular donor, PAM-out (placeholder)
2     AAVS1_PAM-in_circ_v1                       95.0    0.5    PAM-in    circular  4.2    PAM-in lower priority for large cargo (placeholder)
3     AAVS1_PAM-out_lin_v1                       95.0    0.5    PAM-out   linear    4.2    Linear donor penalty (placeholder)
4     Large_26kb_circ                            86.0    0.5    PAM-out   circular  26.0   Large cargo size penalty (placeholder)
5     AAVS1_extreme_GC                           50.0    1.0    PAM-out   circular  4.2    Extreme GC should be penalized (placeholder) [structure/homopolymer penalty: -35]

NOTE: Design-stage candidates only. Scores are heuristic prioritization aids, not predictions of editing efficiency. All designs require wet-lab validation and off-target analysis.
```

These built-in sequences are placeholders. For the locus-specific demos:

```bash
python3 quadpe_design_scorer.py demos/aavs1_designs.json
python3 quadpe_design_scorer.py demos/cftr_designs.json
```

Replace placeholder flaps with real locus sequences and validate before any
experiment.

### Minimum-Viable In Vivo Experiment Outline
- **Editor:** QuadPE (PE mRNA + 4 chemically modified epegRNAs)
- **Donor:** Circular plasmid, 3–5 kb therapeutic cargo (e.g. codon-optimized mini-gene) + homology/flap arms
- **Delivery:** Optimized ionizable LNP (adapt recent PE-LNP formulations that reached high liver PE)
- **Model:** Adult mouse, IV injection, 1–2 mg/kg total RNA/DNA equivalent
- **Readouts:** 
  - Bulk liver ddPCR for precise junctions
  - Long-read sequencing for full cargo integrity and large deletions
  - Off-target (GUIDE-seq or equivalent on the PE components)
  - Liver enzymes / histopathology
- **Go/no-go:** ≥5% precise insertion with <1% large rearrangements and acceptable toxicity → advance to primary human cells or disease model.

### Limitations & Honesty
- No wet-lab data were generated here. These are prioritized designs and experimental plans.
- Efficiencies are taken from the cited papers; real-world performance at new loci will vary.
- Delivery of large DNA remains hard; LNP formulations that work for mRNA may need re-optimization for DNA donors.
- Off-target and immunogenicity profiles must be measured, not assumed.

### Files in this package
- `README.md` — repository guide, usage, ranked matrix, and limitations
- `quadpe_design_scorer.py` — runnable scorer with JSON input and table/Markdown/JSON output
- `design_scorer_output.txt` — example run on the built-in smoke-test designs
- `ranked_experimental_matrix.csv` — machine-readable experiment matrix
- `min_viable_in_vivo_protocol.md` — one-page minimum-viable protocol
- `protocols/expanded_in_vivo_protocol.md` — expanded components, LNP adaptation, analytics, and go/no-go criteria
- `demos/aavs1_designs.json` / `.md` — AAVS1 safe-harbor candidate designs (real hg38 flanks)
- `demos/cftr_designs.json` / `.md` — CFTR exon 1 / intron 1 candidate designs
- `demos/README.md` — how to adapt the scorer to a new locus
- `tests/test_scorer.py` — unit tests
- This report

**Next step for real progress:** Validate the AAVS1 and CFTR guides, order sequence-verified
circular donors, and run the cell-line/minigene assays before the mouse liver study. The
computational filter is ready; the lab is the remaining gate.

Generated with full tool use (web search + sandboxed execution) on 2026-11-27.
