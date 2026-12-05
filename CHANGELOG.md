# Changelog

All notable changes to the "subjective-logic" project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.0.0] - 2026-12-05

Binomial opinions now conform to Jøsang, *Subjective Logic* (2016), including the edge cases:
vacuous (`u = 1`), dogmatic (`u = 0`) and absolute opinions, and zero evidence.

### Breaking changes
- Opinions are read-only. The `belief`, `disbelief`, `uncertainty` and `base_rate` setters and
  `set_param` are removed, so `b + d + u = 1` cannot be broken by hand. Create a new opinion, or use an
  operator, instead of changing one. (#4)
- Opinion values are kept at full precision instead of being rounded to 6 decimals, and the properties
  and `to_json` return unrounded values. Results can differ slightly from 1.0.2, by more when the
  evidence is large or fused repeatedly. (#1, #2)
- Fusing two dogmatic opinions returns a result instead of raising `ValueError`. (#6, #7)
- `numpy` is no longer installed as a dependency. It was never used.

### Added
- `BinomialOpinion.vacuous(a)`, `is_vacuous()`, `is_dogmatic()` and `is_absolute()` (Book Section 3.2). (#4)
- `to_evidence(W)`: the inverse of `from_evidence` (Book Eq 3.11). A dogmatic opinion maps to infinite evidence. (#5)
- `cumulative_fusion` of two dogmatic opinions (Case II, Book Definition 12.5): a `gamma`-weighted
  average, with an optional `gamma` argument (default 0.5). (#6)
- `average_fusion` of two dogmatic opinions (Case II, Book Eq 12.19): the plain average. (#7)
- Example notebooks in `notebooks/`: creating opinions, fusion, and trust discounting.

### Changed
- `from_evidence` accepts real-valued evidence `r, s >= 0` and any `W > 0` (Book Section 3.4). It rejects
  `bool`, `nan`, infinite values, and `W <= 0`, which used to divide by zero. (#5)
- Floating-point noise within 1e-12 of 0 or 1 is snapped to the bound instead of being rejected. (#4)
- Development uses uv and a `Makefile` (`make install/test/notebooks/lab/format/build/update`), with the
  venv at `~/uv_venvs/sl_venv`. Dev tools are in a `dev` dependency group pinned by `uv.lock`. `tox` and
  the `dev`/`test` extras are removed.

### Fixed
- A small but real uncertainty is no longer rounded to 0, which made opinions dogmatic, stopped them
  learning from new evidence, and could make repeated fusion raise `ValueError`. (#1, #2)
- `average_fusion` no longer raises an error that calls it "Cumulative fusion". (#7)
- `trust_discounting` computes the trust probability from the internal Decimal values instead of a float. (#8)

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
