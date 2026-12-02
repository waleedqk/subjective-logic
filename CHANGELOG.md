# Changelog

All notable changes to the "subjective-logic" project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
