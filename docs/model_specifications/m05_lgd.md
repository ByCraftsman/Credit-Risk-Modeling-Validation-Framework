# M05 — Fixed Loss Given Default

**Version** 0.1.1 · **Status** Implementation baseline · **Date** 2027-01-02

## 1. Purpose and scope

M05 assigns a loss given default (LGD) rate to each loan facility. The rate is the fraction of exposure at default (EAD) the bank would lose if the borrower defaulted within the one-year horizon. For a given snapshot and scenario, each facility keeps the same rate across simulation paths. Rates may differ across facilities.

The [reference portfolio design](../synthetic_portfolio_design.md#28-collateral-seniority-and-loss-given-default) sets a common rate of `0.25`, equivalent to 75% nominal recovery. The caller supplies the rate explicitly. M05 returns the values for `facilities.fixed_lgd`.

## 2. Mathematical specification

Borrower $i$ has $n_i$ facilities. Let $LGD_{ij}$ be the rate for facility $j$ of borrower $i$. Across $N$ borrowers, the number of facility rows is $N_f=\sum_{i=1}^{N}n_i\geq 1$. For a common rate $g$ or a vector of individual rates $\mathbf{g}$ in facility order,

$$
\boldsymbol{LGD} =
\begin{cases}
g\mathbf{1}_{N_f} & \text{for a scalar input}, \\
\mathbf{g} & \text{for a vector of length } N_f.
\end{cases}
$$

Here $\mathbf{1}_{N_f}$ is a vector of $N_f$ ones. Every rate lies in $[0,1]$. Zero means full recovery and one means no recovery.

[Portfolio assembly](../project_specification.md#91-exposure-and-default-only-loss) multiplies each rate by the facility’s full [M06 EAD](m06_ead.md), including converted undrawn balances, to obtain `loss_if_default` in USD. It sums these amounts by borrower to obtain `event_loss`. A facility with zero EAD retains its rate and contributes zero loss. See [Data Dictionary §4](../data_dictionary.md#4-assembly-and-checks).

## 3. Implementation and interface

[`assign_fixed_lgd`](../../src/credit_risk/lgd.py) takes two required keyword-only arguments.

| Argument | Meaning | Accepted input |
| --- | --- | --- |
| `fixed_lgd` | Loss rate as a decimal | A Python or NumPy integer or floating-point scalar, or a plain one-dimensional NumPy `ndarray` of integers or floats. All values must be finite and in $[0,1]$. |
| `n_facilities` | Expected facility count $N_f$ | A positive Python or NumPy integer scalar. |

- **Count and alignment.** The caller counts target facility rows independently of the LGD input. Only a scalar broadcasts. An array must contain exactly $N_f$ entries. M05 assigns rates by position. Portfolio assembly checks facility keys and ownership.
- **Return value.** The result is a new NumPy `float64` array of shape `(n_facilities,)`, even for one facility. M05 preserves row order and leaves inputs unchanged. The result shares no memory with the input array.
- **Precision.** M05 checks the original rates against the bounds before narrowing precision. It applies no clipping, percentage conversion or decimal rounding.
- **Errors.** Unsupported types, including booleans, raise `TypeError`. Invalid shapes, length mismatches, nonfinite or out-of-range rates and nonpositive counts raise `ValueError`. One invalid entry rejects the entire batch.

M05 and M06 share [numeric input validation](../../src/credit_risk/_validation.py). M05 checks the facility count and LGD bounds and assigns the rates.

## 4. Verification and acceptance

The [unit tests](../../tests/test_lgd.py) use the following independent expectations. Brackets denote NumPy arrays.

| Check | Required outcome |
| --- | --- |
| Common rate | With four facilities, `0.25` gives `[0.25, 0.25, 0.25, 0.25]`. A common rate of `0.375` gives `[0.375, 0.375]` for two facilities. |
| Individual rates | For F01 and F02, preserve `[0.40, 0.60]` in that order. Changing the first output to `0.10` must leave the input unchanged. |
| Boundaries and precision | Preserve `[0.0, 0.2567, 1.0]`. Reject a negative rate, `25` and the next `float64` above 1. |
| Scalar versus vector | For one facility, both `0.25` and `[0.25]` give `[0.25]`. For two facilities, reject `[0.25]` with `ValueError`. |
| Invalid types | Reject positional arguments, a list of rates, a boolean in either argument or a count of `2.0` with `TypeError`. |
| Invalid values | Reject nonpositive counts, empty or mismatched vectors, zero- or two-dimensional arrays and batches containing `NaN` or infinity with `ValueError`. |

**Numerical precision.** Require exact agreement in shape, dtype, order and values at `float64` precision. Assignment involves no arithmetic beyond type conversion. Reject the next `longdouble` above 1 even when conversion to `float64` would round it to 1. If the two types have equal precision, this check tests only the upper bound.

**Integration.** In the [two-facility case](../validation_framework.md#3-reference-case-for-phases-1-and-2), pairing USD 100,000 and USD 55,000 with their respective rates gives USD 40,000 and USD 33,000 in losses, or USD 73,000 on default. Swapping the rates still passes the count check but produces USD 82,000. Verify the mapping during assembly.

**Acceptance.** A failed required check blocks the affected use until the cause is corrected and the check passes. Rerun both M05 and M06 tests after changes to shared input validation. Record run results separately.

## 5. Limitations and evidence

[Appendix J.1](../synthetic_portfolio_design.md#j1-recovery-evidence-and-scope) explains the historical nominal recoveries behind the 25% assumption. Recovery may extend beyond the one-year default horizon. The baseline omits recovery timing, discounting and workout costs. The assumed rate already reflects combined recoveries, so deducting collateral proceeds again would double count them.

Synthetic checks can verify assignment. Assessing predictive accuracy requires observed defaults and recoveries on comparable facilities. Stochastic severity belongs to the Phase 5 extension of M05. M13 handles regulatory LGD separately.
