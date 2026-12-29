# Validation Framework

**Version** 0.2.0 · **Status** Initial design baseline · **Date** 2026-12-29 · `docs/validation_framework.md`

## 1. Purpose and scope

This framework defines when a result is fit for a stated use. **Verification** checks that the implementation follows the specification at the required precision. **Model validation** assesses whether the assumptions, data and results support the intended use.

At fixed balances, raising the credit conversion factor (CCF) from 50% to 75% increases exposure at default (EAD) by 25% of the undrawn amount in M06. Assessing how well 50% predicts actual drawdowns requires observations on comparable facilities that defaulted.

The [Project Specification](project_specification.md#11-validation-principles) sets common assumptions and integration rules. The [Data Dictionary](data_dictionary.md#3-core-records) defines shared records. The [Synthetic Portfolio Design](synthetic_portfolio_design.md#51-planned-checks) specifies generator checks. Each model specification defines its own benchmarks, tolerances and failure criteria before testing.

## 2. Selecting verification checks

Identify errors that could change a conclusion. Prioritize complex calculations, uncertain inputs, results shared across models and errors that can leave plausible totals. One case can serve several purposes. Test counts and code length do not determine acceptance.

For each model, check the input contract and compare the output with an independent reference. Select additional checks according to the model and its use.

| Area | What to verify |
| --- | --- |
| Software | Check that public interfaces accept valid inputs and reject invalid ones. Cover relevant units, ranges, shapes, ordering and return types. |
| Mathematical | Use hand calculations or analytical benchmarks. Test meaningful boundaries and properties implied by the assumptions. Vary inputs across facilities when uniform values could hide errors. |
| Numerical | Check precision at relevant scales. Where applicable, assess solver residuals, convergence, discretization, nonnegative probability masses and total mass before and after truncation. |
| Simulation | Check event definitions, marginal frequencies and dependence. Verify reproducibility for fixed settings and assess sampling uncertainty. Evaluate VaR and ES precision separately. |

**Unit tests** isolate a calculation or interface. **Integration tests** follow data across components. M06 pairs balances and CCFs by position. Portfolio assembly must preserve facility identities and owners through joins and reconcile balances before and after aggregation. Both types of test provide evidence for model validation.

Keep automated regression checks in `tests/`. Reuse a check when the same rule recurs. Keep generator-specific restrictions in the generator. Report the interpretation of experiments and diagnostics alongside their results.

## 3. Reference case for Phases 1 and 2

The [one-borrower example](data_dictionary.md#4-assembly-and-checks) uses two facilities with loss given default (LGD) rates of 40% and 60%. These rates deliberately differ from the reference portfolio's common 25%. The table defines expected outcomes. Record actual runs separately.

| Scope | Check | Expected result |
| --- | --- | --- |
| Unit · M06 | Calculate facility EAD in input order. | F01 and F02 give USD 100,000 and USD 55,000 respectively, totaling USD 155,000. |
| Integration · M01 and assembly | Add another PD candidate and retain the original selection. | One selected one-year physical PD of 0.02 and exactly two facilities. Reject a risk-neutral selection for this use. |
| Integration · Data | Duplicate a facility key or assign an unknown borrower. | Reject the snapshot and identify the offending key. |
| Integration · M06 and M05 | Match each EAD to its own LGD and aggregate by borrower. | USD 40,000 plus USD 33,000 gives USD 73,000 on default. |
| Integration · Assembly and M07 | Assemble both facilities and force survival and default on separate paths. | The lender loses USD 0 or USD 73,000. A loss on only one facility violates the shared default rule. |
| Unit · M14 | Assign probabilities 0.98 and 0.02 to losses of USD 0 and USD 73,000 respectively. | EL is USD 1,460. At 95% confidence, VaR is USD 0 and ES is USD 29,200. |

The worst 5% includes the entire 2% default probability and three percentage points from the zero-loss outcome. Under the [discrete ES definition](project_specification.md#92-distribution-based-measures), ES equals `(0.02 × 73,000 + 0.03 × 0) / 0.05`.

**Two errors can escape aggregate checks.**

- Swapping the LGDs preserves total EAD but changes loss on default from USD 73,000 to USD 82,000. Check the facility assignments.
- Assigning independent defaults with a 2% PD to each facility preserves EL, 95% VaR and 95% ES in this example. It introduces impossible losses of USD 33,000 and USD 40,000. Check the shared event directly.

## 4. Model validation

Review the economic rationale, parameter sources and limitations for the intended population and horizon. Vary material assumptions and explain which conclusions change. When comparing models, align portfolios, horizons, probability measures and loss definitions. Explain any remaining differences.

**Empirical validation** requires suitable observed outcomes. Check event definitions, sample selection and information available at the prediction date. Guard against leakage. For PD predictions, assess discrimination, calibration and stability separately. If observations are unavailable, explain the gap. Synthetic experiments establish behavior under stated assumptions. Real-world predictive claims require empirical evidence.

## 5. Acceptance and reporting

- **Before testing**, state the intended use, relevant checks, expected results, tolerances and what would invalidate the conclusion. Distinguish required properties from diagnostics that call for investigation.
- **Match the tolerance to the error.** Enforce key uniqueness and shared events exactly. Justify numerical tolerances by scale and required precision. Set sampling tolerances using the sampling design and sample size. Repeating a fixed seed cannot establish tail precision.
- **Record the evidence.** For reported results, retain code, model and data versions, configuration, relevant seeds, expected and actual results, the decision and its limitations. Distinguish unrun checks from passes and failures.
- **Act on failures.** A material failure blocks acceptance for the affected use. Identify the cause, correct it and rerun affected checks. Document any non-material exception and its consequences. Reassess affected results when inputs, assumptions, shared contracts or implementations change.
