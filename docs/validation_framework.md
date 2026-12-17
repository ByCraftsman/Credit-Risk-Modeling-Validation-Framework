# Validation Framework

**Version** · 0.1.0 · Draft for review · `docs/validation_framework.md`

**Source** · [Project Specification v0.1.0, §11](https://github.com/ByCraftsman/Credit-Risk-Modeling-Validation-Framework/blob/567d31366fcf6415e9e0eb8f44b94e297212c7ee/docs/project_specification.md#11-validation-principles) · 2026-12-16

## 1. Purpose

This document defines how to decide whether a result is fit for its intended use. The Data Dictionary defines valid inputs and outputs. Each model specification defines its own benchmarks, tests and tolerances before testing begins.

## 2. What to check

| Check | Question | Evidence |
| --- | --- | --- |
| Data integrity | Do the records describe the intended portfolio? | Check keys, joins, units, dates, ranges and PD selection. Reconcile balances before and after joins. |
| Mathematical verification | Does the implementation follow the model? | Compare with a hand calculation or an independent analytical result. Include boundary cases. |
| Numerical accuracy | Are results stable at the required precision? | Vary the relevant settings, such as path count, seed, bucket size or solver tolerance. Check tail estimates separately. |
| Simulation behavior | Are the intended events and dependencies reproduced? | Check marginal frequencies, shared events, dependence and loss distributions with sampling tolerances suited to the model. |
| Benchmarking | Are comparisons meaningful? | Align portfolios, horizons, measures and loss definitions. Explain remaining differences in assumptions and results. |
| Empirical validation | Does the model perform on relevant observed data? | Check event definitions, data availability dates, sample selection and leakage. Assess discrimination, calibration and stability separately. |

Synthetic examples can verify calculations and model behavior. Predictive claims require suitable observed outcomes and an appropriate evaluation sample.

## 3. First checks to implement

Use the one-borrower example in the Data Dictionary, §4. The following are expected results for future tests.

| Stage | Check | Expected result |
| --- | --- | --- |
| Phase 1 · M01 | Add a second PD candidate for the same borrower and retain the original selection. | One selected physical PD of 0.02 and exactly two facilities. Reject a selected risk-neutral PD for this baseline. |
| Phase 1 · M05 and M06 | Calculate each exposure and loss on default. | EAD totals USD 155,000. The two losses sum to USD 73,000. |
| Phase 1 · Data | Duplicate a facility key or reference an unknown borrower. | Reject the affected snapshot and identify the offending key. |
| Phase 2 · M07 | Force survival and default in separate paths. | Loss is USD 0 or USD 73,000. A loss on only one facility fails this check even if mean loss looks correct. |
| Phase 2 · M14 | Use the exact loss distribution with probabilities 0.98 and 0.02. | EL is USD 1,460. At 95% confidence, VaR is USD 0 and ES is USD 29,200. |

For the last check, the worst 5% contains all 2% of the default mass and 3% of the zero-loss mass. Thus ES equals `(0.02 × 73,000 + 0.03 × 0) / 0.05`. A finite simulation needs a separate sampling tolerance.

## 4. Acceptance and reporting

- Before testing, state the intended use, applicable checks, expected results, tolerances and which failures would invalidate the result.
- Record the model and data versions, configuration, seed when relevant, expected and actual results, and the decision. Keep unrun checks distinct from passed checks.
- A material failure blocks acceptance for the affected use. Record the cause, correct it and rerun the affected checks. Document any non-material exception and its consequences.
- When empirical validation is unavailable, state why and limit conclusions to the evidence obtained. Reassess affected results when data, assumptions or shared contracts change.
