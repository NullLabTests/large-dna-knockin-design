# Contributing

Thanks for considering a contribution. This is a design-stage computational
repository; the bar is **transparency and verifiability**, not headline numbers.

## What is welcome

- New locus-specific demos with real, verifiable coordinates and clearly labeled
  candidate sequences.
- Corrections to the scoring heuristics, performance envelope, or citations.
- Tests, documentation, reproducibility improvements, and CI fixes.
- Negative results, failure modes, and calibration data (especially valuable).
- Protocol improvements that are clearly marked as untested.

## What is not welcome

- Fabricated or unverifiable editing efficiencies.
- Sequences presented as validated without wet-lab data.
- Claims of therapeutic efficacy or safety.
- Removal of the design-stage disclaimers.
- Large binary files, patient data, or anything that violates institutional or
  privacy policies.

## Workflow

1. Open an issue describing the change and the evidence behind it.
2. Fork the repository and create a branch.
3. Make focused changes. Keep the existing style and file layout.
4. Add or update tests for scorer behavior.
5. Run the checks locally:

   ```bash
   python3 -m unittest discover -s tests -t . -v
   python3 quadpe_design_scorer.py demos/aavs1_designs.json
   python3 quadpe_design_scorer.py demos/cftr_designs.json
   ```

6. Open a pull request with:
   - What changed and why.
   - The commands you ran and their output.
   - Any new coordinates, sequences, or claims, with provenance.
   - A clear statement of what remains unvalidated.

## Design-data conventions

- Use **GRCh38/hg38** unless there is a strong reason not to; state the build.
- State the coordinate convention (0-based half-open vs 1-based inclusive).
- Label every sequence as one of:
  - `literature-derived` (with a citation),
  - `hg38 excerpt` (with coordinates),
  - `synthetic placeholder` (with a note).
- Keep candidate guides and validated guides visually distinct.
- Do not strip the `disclaimer` fields from JSON demos.

## Code style

- Python 3.11+, standard library only for runtime code.
- Keep the scorer deterministic and dependency-free.
- Add a docstring to new public functions.
- Prefer explicit, readable code over clever one-liners.
- Do not change the scoring formula without updating the README table, the tests,
  and the changelog/notes.

## License

By contributing, you agree that your contributions are licensed under the MIT
License (see `LICENSE`).
