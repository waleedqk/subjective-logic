# Changelog

All notable changes to the "subjective-logic" project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Example notebooks in `notebooks/` (creating opinions, fusion, trust discounting), with `make notebooks` and `make lab`. JupyterLab, nbconvert and ipykernel are added to the `dev` group.
- `BinomialOpinion.vacuous(a)`, `is_vacuous()`, `is_dogmatic()` and `is_absolute()` (Book Section 3.2). (#4)
- `to_evidence(W)`: the inverse mapping from opinion to evidence (Book Eq 3.11). A dogmatic opinion maps to infinite evidence. (#5)
- `cumulative_fusion` of two dogmatic opinions (Case II, Book Definition 12.5): a `gamma`-weighted average, with an optional `gamma` argument (default 0.5). Previously this raised `ValueError`. (#6)
- `average_fusion` of two dogmatic opinions (Case II, Book Eq 12.19): the plain average. Previously this raised `ValueError`. (#7)

### Changed
- Development uses uv and a `Makefile` (`make install/test/format/build/update`). The venv lives at
  `~/uv_venvs/sl_venv`. Dev tools moved to a `dev` dependency group, `uv.lock` pins them,
  and `tox` is removed. The `dev` and `test` extras are removed.
- Removed the unused `numpy` dependency. It was in the first draft but was never imported.
- **Breaking:** opinions are read-only. The `belief`, `disbelief`, `uncertainty` and `base_rate`
  setters and `set_param` are removed, so `b + d + u = 1` cannot be broken by hand. (#4)
- Floating-point noise within 1e-12 of 0 or 1 is snapped to the bound instead of being rejected. (#4)
- `from_evidence` accepts real-valued evidence `r, s >= 0` and any `W > 0` (Book Section 3.4). It rejects `bool`, `nan`, infinite values, and `W <= 0`, which used to divide by zero. (#5)

### Fixed
- `average_fusion` no longer raises an error that calls it "Cumulative fusion", and a branch that was always true is removed. (#7)
- `trust_discounting` computes the trust probability from the internal Decimal values instead of a float. (#8)

## [1.0.3] - Unreleased

### Fixed
- Keep binomial opinion values at full precision during fusion. Small positive
  uncertainties no longer round to zero, and JSON preserves float precision.
  Projections can differ from 1.0.2 when the evidence is large or fused repeatedly.

## [1.0.2] - 2025-07-27

### Added
- Updated logic for from_evidence so s or r have to be non negative integers to raise error

## [1.0.1] - 2024-04-28

### Added
- Initial setup of the project structure.
- `pyproject.toml` for managing package builds and dependencies.
- `BinomialOpinion` class to encapsulate the binomial opinion model of subjective logic.
- Basic test for the `BinomialOpinion` class in `test_binomial_opinion.py`.
- README file providing project overview and setup instructions.
- LICENSE file with the MIT license.
- Setup for continuous integration builds and automated testing.
- Placeholder CHANGELOG file to track project changes.
