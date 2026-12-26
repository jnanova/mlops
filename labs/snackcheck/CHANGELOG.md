# Changelog

All notable changes to snackcheck. The format follows Keep a Changelog, and the version
numbers follow Semantic Versioning (MAJOR.MINOR.PATCH).

## [1.2.0] - 2026-11-20
### Added
- Warnings on products with medium or high salt (`Decision.warnings`), asked for by the
  parents' association; the verdicts do not change.

## [1.1.0] - 2026-10-05
### Added
- Policy version 2: a lower sugar limit for drinks and a rule for large portions
  (`POLICY_V2`). Version 1 stays available; every decision records its policy.
- `--policy` option of the command line.

## [1.0.1] - 2026-08-24
### Fixed
- A product whose kind was guessed with low confidence was decided as a food; it now
  goes to review.

## [1.0.0] - 2026-08-10
### Added
- First release: the verdicts of policy version 1, the CSV catalogue, review requests,
  the drink classifier and the command line.

## [0.1] - 2026-07-01
- The canteen's first script (`legacy/canteen_check.py`), kept for comparison.
