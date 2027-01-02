# M06 — CCF-based Exposure at Default

**Version** 0.1.1 · **Status** Implementation baseline · **Date** 2027-01-02

## 1. Purpose and scope

M06 calculates economic exposure at default (EAD) in USD for each performing loan facility. It estimates how much the borrower would owe the bank if the borrower defaulted within the one-year horizon.

M06 carries forward the drawn balance and adds a fraction of the amount still available to draw. The caller supplies that fraction as a credit conversion factor (CCF). The [portfolio design](../synthetic_portfolio_design.md#25-utilization-and-credit-conversion) sets the baseline CCFs by product.

For default-only losses, multiply each facility’s EAD by its own loss given default (LGD) before summing by borrower. See [Project Specification §9.1](../project_specification.md#91-exposure-and-default-only-loss). Regulatory EAD falls under M13.

## 2. Mathematical specification

For facility $j$ of borrower $i$, let $B_{ij}$ denote the drawn balance, $U_{ij}$ the available undrawn balance and $k_{ij}=CCF_{ij}$. Use the bank’s share at the snapshot date. Exclude repaid principal from $U_{ij}$ if the borrower cannot redraw it. The current commitment is $C_{ij}$.

$$
C_{ij}=B_{ij}+U_{ij}, \qquad EAD_{ij}=B_{ij}+k_{ij}U_{ij}.
$$

For a single facility, drop the indices. With $B,U\geq 0$ and $0\leq k\leq 1$, exposure lies between the drawn balance and the commitment.

$$
B\leq EAD\leq C, \qquad C-EAD=(1-k)U.
$$

At $k=0$, only the drawn balance counts. At $k=1$, the full commitment counts. A fully drawn facility has $EAD=B$ for every valid CCF.

### 2.1 Sensitivities and drawdowns

At fixed balances, raising the CCF by $\Delta k$ adds $U\,\Delta k$ to EAD. At fixed $B$ and $k$, an extra dollar of available credit adds $k$ dollars of exposure.

An increase in $B$ has two interpretations. Holding $U$ fixed expands the commitment. Drawing on an existing line holds $C$ fixed and reduces $U$ dollar for dollar. Substituting $U=C-B$ gives $EAD=kC+(1-k)B$.

$$
\left.\frac{\partial EAD}{\partial B}\right|_{U,k}=1,
\qquad
\left.\frac{\partial EAD}{\partial B}\right|_{C,k}=1-k.
$$

At a 50% CCF, compare each change with the same starting position. All amounts are in USD.

| Case | Drawn | Available undrawn | Commitment | EAD | Change in EAD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Starting position | 60,000 | 40,000 | 100,000 | 80,000 | 0 |
| Increase drawn balance at fixed $U$ | 70,000 | 40,000 | 110,000 | 90,000 | +10,000 |
| Draw on the existing line at fixed $C$ | 70,000 | 30,000 | 100,000 | 85,000 | +5,000 |

Drawing USD 10,000 on the existing line adds only USD 5,000 to EAD because the starting estimate already counted half of that amount.

### 2.2 Scaling and aggregation

For fixed $k$, EAD is linear in the balances. Multiplying both balances by the same nonnegative factor scales EAD by that factor.

Sum facility EADs to obtain total exposure. To reconcile the total using a single CCF, weight each facility’s CCF by its **undrawn** amount.

$$
k_{\mathrm{eq}}=\frac{\sum_j k_j U_j}{\sum_j U_j}
\qquad \text{when } \sum_j U_j>0.
$$

If total undrawn is zero, total EAD equals total drawn and no equivalent CCF is needed. Facilities with different LGDs still require separate loss calculations. See [Appendix G.1](../synthetic_portfolio_design.md#g1-what-a-single-revolver-preserves).

## 3. Implementation and interface

[`calculate_ead`](../../src/credit_risk/ead.py) takes three keyword-only arguments. All values must be finite.

| Argument | Meaning | Domain |
| --- | --- | --- |
| `drawn_amount` | $B$ in USD | $B\geq 0$ |
| `undrawn_amount` | $U$ in USD | $U\geq 0$ |
| `ccf` | $k$ as a decimal | $0\leq k\leq 1$ |

- **Single facility.** Supply three Python or NumPy integer or floating-point scalars. The result is a Python `float`.
- **Batch.** Supply two nonempty, one-dimensional NumPy balance arrays of equal length. Use a scalar CCF for all rows or a matching CCF array. Only a scalar broadcasts. All arrays must be plain `ndarray` objects with integer or floating-point values. The result is a `float64` array in input order, even for one row.
- **Alignment.** M06 pairs values by position and leaves inputs unchanged. Portfolio assembly must align facility keys and verify ownership under [Data Dictionary §4](../data_dictionary.md#4-assembly-and-checks).
- **Errors.** Unsupported types, including booleans, raise `TypeError`. Invalid shapes, nonfinite values, domain violations and overflow raise `ValueError`. One invalid row rejects the whole batch.

The function uses `float64` arithmetic without clipping, percentage conversion or rounding to cents. Round only for presentation.

## 4. Verification and acceptance

The [unit tests](../../tests/test_ead.py) implement the following checks under the [Validation Framework](../validation_framework.md#3-reference-case-for-phases-1-and-2).

| Check | Required outcome |
| --- | --- |
| Two-facility reference case | F01 and F02 return USD 100,000 and USD 55,000 in that order. The USD 155,000 total alone cannot detect a reversal. |
| Large corporate revolver | USD 2.5 million drawn and USD 7.5 million undrawn at 50% give USD 6.25 million. |
| Boundaries and sensitivities | Reproduce the bounds, CCF endpoints and balance changes in §2, including zero balances. |
| Scaling and aggregation | Scaling both balances by 1.25 scales EAD by 1.25. Undrawn amounts of USD 1 million and USD 3 million at 25% and 75% imply an equivalent CCF of 62.5%. |
| Interface | Preserve input values, row order, return type and shape. Reject invalid inputs as specified in §3, including the next `float64` above 1 for the CCF. |

**Numerical precision**

- Require exact equality for examples that are exactly representable in binary. With $B=80{,}000$, $U=40{,}000.25$ and $k=0.5$, both a scalar call and a one-row batch must return an EAD of USD 100,000.125.
- For the decimal benchmarks of USD 0.30 and USD 65,550,000.0063, use `rtol=1e-15` and `atol=0`. At the larger value this permits about $6.56\times10^{-8}$ USD of floating-point error, small enough to detect rounding to cents.

**Acceptance.** A failed required check blocks the affected use until the cause is corrected and the check passes. Record run results separately. Integration tests must verify facility identities across joins and reconcile losses with M05.

## 5. Limitations and evidence

M06 treats the CCF as a fixed input for each facility. It does not simulate the timing of draws, repayments, cancellations or changes in limits before default.

The Federal Reserve’s [corporate EAD model (Fall 2026, equation A7, pp. 29–30)](https://www.federalreserve.gov/supervisionreg/files/fall-2026-credit-risk-models-description.pdf#page=29) uses the same functional form in a supervisory stress test. [Appendix G.2](../synthetic_portfolio_design.md#g2-evidence-for-the-baseline-inputs) explains the choice of scenario inputs for this portfolio.

Assessing predictive accuracy requires comparable facilities with observed balances at the snapshot and at default. Synthetic examples can verify the calculation but cannot establish how much borrowers will draw in practice.
