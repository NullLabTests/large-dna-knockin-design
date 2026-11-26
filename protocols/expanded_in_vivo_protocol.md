# Expanded In Vivo Protocol: QuadPE + Circular Donor + PE-LNP

> **Design-stage protocol outline — not a wet-lab result and not medical advice.**
> This document expands the minimum-viable protocol into an executable planning
> template. Every sequence, primer, formulation, dose, and criterion must be
> optimized and approved by the relevant institutional biosafety, IACUC, and
> regulatory bodies before use. No component here has been validated in animals by
> this repository.

## 1. Objective and scope

Demonstrate detectable, precise, multi-kb DNA insertion in a target tissue after a
single systemic dose, with acceptable junction purity and toxicity. The reference
design is a QuadPE editor (PE mRNA + four epegRNAs) co-delivered with a circular DNA
donor in an ionizable lipid nanoparticle (LNP), adapted from published PE-LNP work.

The protocol is written for a first mouse liver study because liver is the best-
characterized PE-LNP organ. It can be adapted to other tissues, but extrahepatic
delivery is a separate optimization problem (see §10).

## 2. Component list and QC

| Component | Placeholder specification | QC / release criteria | Notes |
|---|---|---|---|
| PE mRNA | Optimized prime editor mRNA (e.g. PE6c or equivalent), 5′ cap, polyA, N1-methylpseudouridine or equivalent modification | A260/A280 1.8–2.1; integrity by capillary electrophoresis (RIN equivalent); endotoxin <0.1 EU/µg; sequence-verified | Use the same mRNA lot across arms where possible |
| epegRNA 1 | Genome-targeting left junction; 20 nt spacer + scaffold + PBS + RTT + 3′ motif | PAGE/UPLC purity >90%; mass spec or sequencing; endotoxin | See §4 for design parameters |
| epegRNA 2 | Genome-targeting right junction | Same | |
| epegRNA 3 | Donor-targeting left junction | Same | |
| epegRNA 4 | Donor-targeting right junction | Same | |
| Circular donor | 3–5 kb cargo + flap arms + backbone; supercoiled, sequence-verified | Agarose gel: >90% supercoiled; endotoxin <0.1 EU/µg; sequencing across both flap arms and cargo junctions; no detectable linear/backbone contamination | Prefer circular; linear donor is a comparator only |
| Ionizable LNP | Published PE-LNP formulation adapted for DNA + RNA co-encapsulation | Particle size 70–120 nm; PDI <0.2; zeta potential near neutral; encapsulation efficiency for each nucleic acid species; sterility; endotoxin | Re-optimize the lipid:nucleic acid ratio for DNA |
| Formulation buffer | Citrate or acetate buffer, pH 4–5, plus sucrose/PBS diluent | pH, osmolality, endotoxin | Avoid high-salt storage |
| Controls | PBS; non-targeting epegRNA; donor-only; editor-only; linear donor; PAM-in donor | Same QC as active arms | Include a no-donor arm to measure background |

**Critical gap:** most published PE-LNP work optimizes mRNA encapsulation. A large
circular DNA donor is a different cargo. Do not assume the same formulation, N/P
ratio, or lipid composition will co-encapsulate DNA and RNA efficiently. Run a
formulation matrix before the animal study.

## 3. Circular donor architecture

### 3.1 Design

- **Cargo:** 3–5 kb therapeutic or reporter cassette. For a first study, a
  promoterless reporter (e.g. GFP/NeoR) or a small mini-gene is easier to assay than
  a full therapeutic cDNA.
- **Flap arms:** 40–80 nt of genomic homology at each junction, matching the
  PAM-out cuts. Use the same genome build as the guides.
- **Orientation:** PAM-out preferred. PAM-in and linear donors are controls.
- **Backbone:** minimize bacterial backbone and avoid known mammalian expression
  elements unless intended. Keep a unique restriction site for linearization QC.
- **Cargo–backbone junctions:** sequence-verify both. A common failure mode is a
  backbone-driven junction that scores as a "cargo" amplicon.

### 3.2 Production and QC

1. Clone the donor in a standard *E. coli* host.
2. Sequence the entire donor, including both flap arms, cargo, and backbone.
3. Prepare supercoiled DNA (maxiprep or equivalent); avoid repeated freeze–thaw.
4. Check supercoiled fraction by agarose gel; aim for >90%.
5. Check endotoxin; aim for <0.1 EU/µg.
6. Confirm the circular species by exonuclease treatment (linear DNA is degraded;
   circular DNA survives).
7. Store at −20 °C in aliquots; avoid ethanol carryover.

### 3.3 Donor controls

- **Linear donor:** same sequence, linearized outside the flap arms. Expected to
  score/perform worse for large cargo; useful to test the circular-donor claim.
- **PAM-in donor:** same cargo, reversed orientation. Negative control.
- **No-flap donor:** same cargo without homology arms. Background control.
- **No-donor:** editor only. Measures editing-independent signal.

## 4. epegRNA design parameters

| Parameter | Starting point | Notes |
|---|---|---|
| Spacer | 20 nt, PAM-out | Verify with CRISPOR/CHOPCHOP |
| Scaffold | Standard SpCas9 scaffold | Use the same scaffold across all four epegRNAs |
| PBS | 8–15 nt, complementary to the 3′ end of the target | Optimize per guide; avoid GC extremes |
| RTT | 10–30 nt, matching the donor junction | Must be in frame with the intended insertion |
| 3′ motif | Published PE motif (e.g. evopreQ1 or equivalent) | Use the same motif across arms for comparability |
| Chemical modification | 2′-O-methyl and phosphorothioate at the 5′/3′ ends | Confirm with the manufacturer |
| Stoichiometry | Equimolar four epegRNAs | Titrate if one arm is limiting |

Design notes:

- The two genome-targeting epegRNAs should create nicks flanking the insertion
  interval. The two donor-targeting epegRNAs should expose the complementary donor
  flaps.
- Confirm the RTT does not create a premature stop codon or frameshift in the cargo.
- Run RNAfold/NUPACK on the full epegRNA; avoid strong self-structure in the PBS/RTT.
- Order small-scale, sequence-verify, then scale the best-performing lot.

## 5. LNP formulation adaptation

The published PE-LNP literature provides a starting point, not a drop-in recipe.
The following are **formulation variables to optimize**, not fixed values:

| Variable | Range to test | Readout |
|---|---|---|
| Ionizable lipid | Published PE-LNP lipid class; 2–3 candidates | Size, PDI, encapsulation, in vitro expression |
| Helper lipid | DOPE or DSPC; 2 levels | Transfection efficiency, toxicity |
| Cholesterol | 30–45 mol% | Particle stability |
| PEG-lipid | 1–3 mol% | Size, circulation time |
| N/P or lipid:nucleic acid ratio | Matrix around the published mRNA ratio | Co-encapsulation of DNA and RNA |
| Aqueous:organic flow ratio | Microfluidic mixer parameters | Size, PDI |
| Buffer pH | 4–5 | Ionizable lipid charge |
| DNA:RNA ratio | 1:1 to 1:4 (mass) | Co-encapsulation, activity |

Recommended development sequence:

1. **Empty/RNA-only LNP:** reproduce the published size/PDI/encapsulation.
2. **DNA-only LNP:** measure DNA encapsulation and integrity after mixing.
3. **Co-encapsulation:** mix PE mRNA + four epegRNAs + circular donor; measure each
   species in the particle and the supernatant.
4. **In vitro potency:** primary hepatocytes or a hepatocyte line; measure junction
   formation and toxicity.
5. **Formulation down-selection:** pick 2–3 formulations for the animal study.

Do not skip the co-encapsulation assay. A formulation that encapsulates mRNA well
can leave the DNA donor outside the particle, producing a false "delivery" result.

## 6. Animal model and dosing

| Parameter | Starting point | Notes |
|---|---|---|
| Species/strain | Adult C57BL/6J or equivalent | Age- and sex-matched |
| Route | Intravenous (tail vein) | Liver is the first target |
| Dose | 1–2 mg/kg total nucleic acid equivalent | Range from published PE-LNP work; optimize |
| Dose volume | 5–10 mL/kg | Check institutional limit |
| N per group | 5–8 | Powered for junction ddPCR |
| Timepoints | Day 3, 7, 14, 28 | Early peak vs. persistence |
| Controls | PBS, editor-only, donor-only, non-targeting, linear donor, PAM-in donor | Same route and volume |
| Anesthesia/analgesia | Per institutional protocol | |
| Euthanasia | Per institutional protocol | |

Notes:

- Use a single dose for the first study. Repeat dosing is a separate question
  (immunogenicity, accumulation).
- Measure liver enzymes at baseline and at each timepoint.
- Collect liver, spleen, and plasma; snap-freeze liver in multiple pieces to sample
  different lobes.
- Keep a piece for histology and a piece for nucleic acid analysis.

## 7. Analytical methods

### 7.1 ddPCR for precise junctions

Design two independent junction assays (left and right) plus a cargo-internal assay
and a reference-gene assay. Use **placeholder primers** until the donor and locus
are finalized; do not order the examples below as-is.

| Assay | Forward primer | Reverse primer | Probe | Amplicon | Notes |
|---|---|---|---|---|---|
| Left junction | `[DESIGN: 18–24 nt, Tm 58–60 °C]` | `[DESIGN: 18–24 nt, Tm 58–60 °C]` | `[FAM]-[DESIGN: 15–20 nt, Tm 65–68 °C]-[BHQ1]` | 80–150 bp | Spans the genomic–donor junction; one primer outside the flap |
| Right junction | `[DESIGN]` | `[DESIGN]` | `[HEX/FAM]-[DESIGN]-[BHQ1]` | 80–150 bp | Independent from the left assay |
| Cargo internal | `[DESIGN]` | `[DESIGN]` | `[FAM]-[DESIGN]-[BHQ1]` | 80–150 bp | Normalizes cargo copy number |
| Reference gene | `[DESIGN: e.g. Tfrc or Actb]` | `[DESIGN]` | `[HEX]-[DESIGN]-[BHQ1]` | 80–150 bp | Copy-number reference |

Design rules:

- One primer must sit outside the donor flap so the assay does not amplify the
  donor plasmid.
- Avoid primers/probes inside homopolymer runs or common SNPs.
- Validate each assay on: wild-type gDNA, donor plasmid, and a synthetic
  junction-positive control.
- Report absolute copies/µL and fractional abundance; run no-template and
  no-reverse-transcriptase controls.
- For low-abundance junctions, use 3–5 technical replicates and a pre-amplification
  step if validated.

### 7.2 Long-read sequencing

- Platform: Oxford Nanopore or PacBio HiFi.
- Coverage: ≥30× over the insertion interval; ≥100× if quantifying rare
  rearrangements.
- Library: size-selected long fragments; include a non-targeting control.
- Analysis:
  - Align to a reference that contains the donor + both flanks.
  - Classify reads as precise left junction, precise right junction, full-length
    cargo, backbone-containing, concatemer, large deletion, or unassigned.
  - Report the fraction of full-length, correctly oriented insertions and the
    fraction of reads with large deletions/rearrangements.
- Orthogonal validation: Sanger or amplicon sequencing of the top junctions.

### 7.3 Off-target analysis

- In silico: CRISPOR/CHOPCHOP for all four guides; rank by CFD score and mismatch
  position.
- Empirical: GUIDE-seq, CHANGE-seq, CIRCLE-seq, or DISCOVER-seq in the target cell
  type if available; otherwise in a surrogate cell line.
- Report both on-target and off-target editing; do not report only the intended
  junction.

### 7.4 Safety and immunogenicity

- Serum ALT/AST, bilirubin, albumin.
- Liver histology (H&E; additional stains as needed).
- Complete blood count and cytokine panel (IL-6, TNF-α, IFN-α/β) at 6–24 h and
  day 7.
- Body weight and clinical score.
- Anti-PE protein and anti-donor DNA responses if repeated dosing is planned.
- Biodistribution: liver, spleen, kidney, lung, heart; quantify donor and editor
  RNA where possible.

## 8. Go / no-go criteria

| Tier | Criterion | Decision |
|---|---|---|
| **Go** | ≥5% precise insertion at both junctions by ddPCR; <1% large rearrangements by long-read; ALT/AST within 2× baseline; no histopathology; detectable cargo expression/function | Advance to primary human hepatocytes or disease model |
| **Conditional** | 1–5% precise insertion; <5% large rearrangements; transient liver enzyme elevation that resolves; low-level off-target editing | Optimize donor/LNP and repeat; do not advance to large animals yet |
| **No-go** | <1% precise insertion; ≥5% large rearrangements; persistent liver toxicity; high off-target editing; backbone/concatenmer dominance | Redesign donor, guides, or delivery; do not scale |

Additional criteria:

- The left and right junction efficiencies should be within ~2–3× of each other. A
  strong left junction and a weak right junction suggests a donor/flap problem, not
  a delivery problem.
- A high cargo-internal signal with low junction signal suggests episomal donor
  retention or concatemers, not genomic integration.
- A high junction signal in the donor-only arm suggests contamination or PCR
  artifact; investigate before interpreting the active arm.

## 9. Decision tree

```text
Single dose in mice
        |
        v
Liver ddPCR (left + right junctions)
        |
        +-- <1% ---------> No-go: check delivery, donor integrity, guide activity
        |
        +-- 1-5% --------> Conditional: optimize LNP/donor; repeat
        |
        +-- >=5% --------> Long-read + safety
                              |
                              +-- <1% rearrangements, acceptable toxicity --> Go
                              |
                              +-- >=1% rearrangements or toxicity ---------> No-go / redesign
```

## 10. Adaptation to extrahepatic tissues

Liver is the reference because PE-LNPs are best characterized there. Muscle and CNS
are harder:

- **Muscle:** local or intramuscular dosing may achieve higher local concentration;
  systemic targeting requires muscle-tropic LNPs or AAV/VLP alternatives.
- **CNS:** intrathecal or intracerebroventricular dosing; BBB crossing is a separate
  problem; local delivery may be more realistic for a first proof of concept.
- **Primary T cells:** ex vivo electroporation or LNP delivery; QuadPE has been
  reported in primary T cells, but the donor format and stimulation state matter.

Do not assume a liver-optimized formulation will work in another tissue. Re-run the
formulation and dose-finding steps.

## 11. Limitations and ethics

- This is a planning template, not a validated protocol. Doses, formulations, and
  criteria are starting points.
- Large-donor delivery remains the rate-limiting step. A negative result may reflect
  delivery, not QuadPE biology.
- Off-target, immunogenicity, and toxicity profiles must be measured, not assumed.
- All animal work requires IACUC approval; human cell work requires IRB/ESCRO
  approval where applicable.
- Do not administer any of these designs to humans based on this repository.

## 12. References and provenance

This protocol is a design-stage synthesis grounded in the 2025–2026 literature
summarized in `LARGE_KNOCKIN_ATTACK_REPORT.md`:

- QuadPE, *Nature* (2026).
- PE-LNP liver delivery results (2026).
- ISCro4 bridge recombinase (2025–2026).
- Structure-guided CAST engineering and cryo-EM (2026).

The repository does not assert full bibliographic details beyond the source report.
Add the exact paper citations, DOIs, and your institutional references before using
this document in a grant, protocol, or publication.

---

**Status:** design-stage / computational. No wet-lab data were generated for this
protocol. All components and criteria require experimental validation.
