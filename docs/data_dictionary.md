# Data Dictionary

**Version** · 0.1.0 · Initial design baseline for `docs/data_dictionary.md`

**Source** · [Project Specification v0.1.0](https://github.com/ByCraftsman/Credit-Risk-Modeling-Validation-Framework/blob/567d31366fcf6415e9e0eb8f44b94e297212c7ee/docs/project_specification.md) · 2026-12-16

## 1. Scope

The first shared contract connects rating-based PD (M01), fixed LGD (M05) and CCF-based EAD (M06) to the independent default model (M07). It describes the data that modules exchange. A small in-memory portfolio is sufficient to check it.

## 2. Baseline conventions

- Each baseline loan obligor must have `is_performing = true` on the as-of date. Use a one-year horizon, physical probabilities (`P`), maturities in years and unscaled USD amounts. Positive losses reduce portfolio value.
- Record `portfolio_id`, `snapshot_id`, `as_of_date`, `horizon_years`, `measure`, `currency`, `rating_set_id`, the rating scale, default event, observation window and input versions once per snapshot. A change in positions, base inputs or selected PDs creates a new snapshot. Running another engine on unchanged inputs preserves the snapshot.
- Use nonempty string identifiers and codes, ISO dates, booleans and finite numbers. Store PD, fixed LGD and CCF as decimals in [0, 1]. Reject missing required values, ambiguous units, duplicate keys and unmatched references.
- Distinguish raw, reference, synthetic and processed data. Keep the source and reference period for external inputs. For generated data, keep the generator version, settings and random seed. Portfolio size, target EAD and other experiment settings belong in configuration.

## 3. Core records

Each primary key is unique and non-null. Each `snapshot_id` belongs to one portfolio and one as-of date. Shared metadata can be supplied once for the records it describes. These records need no separate files or database tables.

| Entity | One row represents | Primary key | Required fields beyond the key |
| --- | --- | --- | --- |
| `obligors` | One borrower in a snapshot | `snapshot_id`, `obligor_id` | `sector_id`, `rating`, `is_performing`, `selected_pd_estimate_id` after selection |
| `facilities` | One lending facility in a snapshot | `snapshot_id`, `facility_id` | `obligor_id`, `drawn_amount`, `undrawn_amount`, `ccf`, `fixed_lgd`, `remaining_maturity_years` |
| `rating_parameters` | One grade in a versioned rating map | `rating_set_id`, `rating` | `pd` |
| `pd_estimates` | One candidate cumulative PD | `pd_estimate_id` | `obligor_id`, `as_of_date`, `horizon_years`, `measure`, `model_id`, `calibration_id`, `pd` and, for M01, `rating_set_id` and `rating` |

Each rating set identifies its scale, horizon, measure, population, default definition and calibration basis. Keep each candidate and its calibration context. A borrower can have several estimates, but each assembled loan snapshot selects exactly one per borrower.

## 4. Assembly and checks

1. **Select PD.** Use the snapshot's `rating_set_id` and the borrower's `rating` to find exactly one row in `rating_parameters`. M01 copies the mapped PD into a candidate. Set `selected_pd_estimate_id` to that candidate's `pd_estimate_id`. Verify the M01 mapping, borrower, date, horizon, measure, event, population and calibration basis. Joining all candidates by borrower would duplicate facilities.
2. **Attach facilities.** Join on `snapshot_id` and `obligor_id`. Every facility must have one owner and every baseline borrower at least one facility. Preserve all facility keys and balances. Require nonnegative drawn and undrawn balances and `remaining_maturity_years >= horizon_years`.
3. **Compute exposure and severity.** Derive the following amounts from the inputs. Reconcile total EAD before and after grouping by obligor.

| Quantity | Grain | Calculation |
| --- | --- | --- |
| `ead` | Facility | `drawn_amount + ccf × undrawn_amount` |
| `loss_if_default` | Facility | `ead × fixed_lgd` |
| `event_loss` | Obligor | Sum of its facilities' `loss_if_default` |
| Expected loss benchmark | Portfolio | Sum of `pd × event_loss` over obligors |

**First test case.** One borrower has PD 0.02 and two facilities. Both facilities cover the full horizon.

| Facility | Drawn (USD) | Undrawn (USD) | CCF | Fixed LGD | EAD (USD) | Loss on default (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F01 | 80,000 | 40,000 | 0.50 | 0.40 | 100,000 | 40,000 |
| F02 | 50,000 | 20,000 | 0.25 | 0.60 | 55,000 | 33,000 |

Total EAD is USD 155,000. M07 draws one default indicator per borrower per simulation path. The loss is USD 0 with probability 0.98 or USD 73,000 with probability 0.02. Expected loss is USD 1,460. Independent facility draws would preserve that mean but introduce impossible losses of USD 33,000 and USD 40,000.

## 5. Extending the contract

Add a shared field when a consuming module needs it. Define its grain, key, unit and validity checks alongside the change. Keep local calculations in the model specification. Update affected tests whenever a shared meaning changes.

The next extension covers loss samples and risk measures for M07 and M14. Preserve the following distinctions as later models enter the project.

- Keep physical and risk-neutral PDs separate. Distinguish baseline estimates from factor-conditional probabilities.
- Preserve sample weights and discrete probability masses. CreditRisk+ uses obligor event counts.
- Keep bond valuation separate from loan losses and regulatory inputs separate from economic inputs.
- Apply stress to derived inputs. Retain the baseline and report actual stressed EAD without rescaling.
