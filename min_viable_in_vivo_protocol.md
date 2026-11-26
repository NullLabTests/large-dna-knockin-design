# Minimum-Viable In Vivo Experiment: QuadPE Circular Donor LNP

> **Design-stage protocol outline — not a wet-lab result and not medical advice.**
> Every component, dose, sequence, and criterion requires optimization and
> institutional approval before use. See
> `protocols/expanded_in_vivo_protocol.md` for the expanded component list, LNP
> adaptation notes, analytical methods, and go/no-go criteria.

## Objective
Demonstrate detectable precise multi-kb DNA insertion in bulk mouse liver after a single systemic dose.

## Components
- Prime editor mRNA (optimized, e.g. PE6c or equivalent)
- 4 chemically modified epegRNAs (two genome-targeting PAM-out, two donor-targeting)
- Circular DNA donor plasmid (3–5 kb cargo + flap arms)
- Ionizable LNP formulation adapted from high-performing PE-LNP papers (2026)

## Dosing
- Adult mice, IV
- Total nucleic acid dose in the range shown effective for small PE (~1–2 mg/kg equivalent)
- Single administration

## Endpoints (day 7–14)
1. Bulk liver genomic DNA:
   - ddPCR for precise left and right junctions
   - Long-read sequencing (Nanopore or PacBio) for full cargo integrity and large deletions/rearrangements
2. Off-target assessment on the PE components (GUIDE-seq or equivalent)
3. Safety: serum ALT/AST, liver histology

## Go / No-Go
- Go: ≥5% precise insertion, low large rearrangements (<1%), acceptable toxicity
- No-go: <1% or high rearrangements → iterate donor architecture or LNP formulation

## Notes
- Circular donor preferred over linear for large cargo retention of efficiency.
- PAM-out orientation preferred.
- This protocol is a design outline only. Formulation details and exact sequences must be optimized in the lab.

---

**Status:** design-stage / computational. No wet-lab data were generated for this
protocol. All components and criteria require experimental validation.
