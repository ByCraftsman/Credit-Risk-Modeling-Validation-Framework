# Synthetic Portfolio Design

**Version** 0.1.0 · **Status** Draft for review · **Date** 2026-12-19  
**Scope** Borrower segmentation and annual revenue for the synthetic U.S. commercial and industrial (C&I) loan portfolio  
**Parent document** [Project Specification v0.2.0](https://github.com/ByCraftsman/Credit-Risk-Modeling-Validation-Framework/blob/340e57dd1d3821a5267e579de7252d10690dacfd/docs/project_specification.md) · §§3.1, 6.3, 7 and 14.2

## 1. Design proposal

Assign one annual revenue value to each performing U.S. nonfinancial borrower at the snapshot date. Use revenue to describe firm size and, once facilities are specified, to assess whether the bank's commitments are plausible for that borrower. The proposed portfolio has a middle-market majority by distinct borrower count. The distributions below describe revenue **within** each segment. The exact borrower mix and resulting EAD shares remain open.

| Segment | Proposed annual revenue, USD millions | Conditional distribution | Basis |
| --- | ---: | --- | --- |
| Middle market | $10 \le R \le 250$ | Truncated lognormal with $\mu=\ln 45$ and $\sigma=1.75$ | Empirically informed by loan-level sales quantiles [1] |
| Large corporate | $250 < R \le 100{,}000$ | Upper-truncated Pareto with $\kappa=0.85$ | Shape informed by pooled IRS return counts [2]. The bank's assumed customer range sets the ceiling. |

These settings define the proposed revenue baseline for a hypothetical bank. The calculations below use published statistics and theoretical distributions. No loan book has been generated. The design makes no claim about a particular bank's borrowers or default experience.

### 1.1 Measurement and boundaries

- **Observation.** Use the latest full fiscal year available for the borrowing entity as of the snapshot date. Give all its facilities the same borrower reference. Count its revenue once.
- **Units.** Store `annual_revenue` in unscaled USD. Throughout the formulas, $R=\text{annual revenue in USD}/10^6$. Logarithms are natural. Changing the calculation unit to dollars would add $\ln(10^6)$ to $\mu$.
- **Eligibility.** The middle market includes both USD 10 million and USD 250 million. Large corporates have revenue above USD 250 million and up to and including USD 100 billion. Exclude amounts outside the combined range. Classify before presentation rounding.
- **Scope.** Keep `borrower_segment` and `annual_revenue` local to generation and diagnostics. If another module needs either field, first update the [Data Dictionary](data_dictionary.md) and related checks. These commercial bands do not establish Basel eligibility.

## 2. Why truncation changes the formulas

Let $X$ have continuous cumulative distribution function (CDF) $F$ and density $f$. Keep only values between $a$ and $b$, with $a<b$. The probability retained is $D=F(b)-F(a)>0$. For $a\le r\le b$, the conditional CDF follows directly from conditional probability [3].

$$
G(r)=P(X\le r\mid a<X\le b)
=\frac{P(a<X\le r)}{P(a<X\le b)}
=\frac{F(r)-F(a)}{D}.
$$

Differentiation gives the density $g(r)=f(r)/D$ inside the interval. Its integral is one because the original density integrates to $D$ on that interval. Outside the interval the density is zero. The CDF is zero below $a$ and one above $b$. Endpoint inclusion has zero probability effect for a continuous law. The boundary rule in §1.1 still applies to recorded values.

Solving $G(r)=p$ gives the conditional quantile for $0<p<1$.

$$
Q(p)=F^{-1}\!\left(F(a)+pD\right).
$$

This maps a percentile in the selected segment back to a percentile in the original distribution. For future sampling, draw $U$ uniformly on the open unit interval and use $Q(U)$. Clipping would pile all out-of-range observations at the two boundaries.

## 3. Middle market

### 3.1 Why a lognormal distribution?

Benson and Onishi [1, Table 1] report sales for 77,070 outstanding C&I loans in 2018 Q4. The average borrower sales figure exceeds the median, and the upper quartile is more than four times the lower quartile. A uniform distribution from 10 to 250 would put the median at 130. A log-uniform alternative puts it at 50 but implies a 90th percentile of 181.19. The proposed lognormal fits the reported central and upper quantiles more closely.

The source counts loans. Borrowers with several loans can receive more weight. Applying its distribution to distinct borrowers is a modeling assumption. No adjustment to current-year prices or to a specific bank's customer mix has been made.

### 3.2 Distribution and worked example

Assume $\ln X=\mu+\sigma Z$, where $Z$ is standard normal [4]. Write $\Phi$ for its CDF, $\phi$ for its density and $z_r=(\ln r-\mu)/\sigma$. Taking logs preserves order, so $F(r)=P(Z\le z_r)=\Phi(z_r)$. The chain rule contributes $dz_r/dr=1/(r\sigma)$.

With $A=z_a$, $B=z_b$ and $D=\Phi(B)-\Phi(A)$, the conditional density and quantile are

$$
g(r)=\frac{\phi(z_r)}{r\sigma D},
\qquad
Q(p)=\exp\!\left(\mu+\sigma\Phi^{-1}\!\left[\Phi(A)+pD\right]\right).
$$

For $a=10$, $b=250$, $e^\mu=45$ and $\sigma=1.75$, the parent CDF is 0.19504 at 10, 0.52400 at 50 and 0.83643 at 250. The retained probability is 0.64139. Within the segment, the probability of sales at or below USD 50 million is approximately $0.32896/0.64139=51.29\%$.

The parent median is 45. After truncation the midpoint of the retained CDF interval is $(0.19504+0.83643)/2\approx0.51573$. The corresponding parent quantile is 48.22. The median rises because the lower bound removes more probability than the upper bound. The parameter $\sigma$ measures dispersion of log revenue before truncation.

### 3.3 Parameter selection and analytical checks

Use the five published quantiles $q_p$ as approximate targets. Compare candidate quantiles in log units so that similar proportional errors carry similar weight across the range.

$$
J(m,\sigma)=\sum_{p\in\{0.10,0.25,0.50,0.75,0.90\}}
\left[\ln\!\left(\frac{Q(p)}{q_p}\right)\right]^2,\qquad m=e^\mu.
$$

A grid with $m$ from 30 to 50 in steps of 0.25 and $\sigma$ from 1.60 to 3.50 in steps of 0.025 gave the smallest score at $(44.75,1.75)$. Rounding $m$ to 45 changes the conditional median by less than USD 0.10 million. The proposed values are a compact approximation to grouped statistics.

| Statistic | Published loan-level sales [1] | Proposed distribution |
| --- | ---: | ---: |
| P10 | 14.6 | 14.53 |
| P25 | 23.5 | 23.52 |
| Median | 47.6 | 48.22 |
| P75 | 100.7 | 100.08 |
| P90 | 165.9 | 166.15 |
| Mean | 70.1 | 70.10 |
| Standard deviation | 59.9 | 59.52 |

All amounts are in USD millions. The mean and standard deviation are cross-checks from the same source. They were excluded from the objective. For $k=1,2$, evaluate the conditional raw moments by completing the square in the normal density.

$$
M_k=\exp\!\left(k\mu+\frac{k^2\sigma^2}{2}\right)
\frac{\Phi(B-k\sigma)-\Phi(A-k\sigma)}{D}.
$$

The mean is $M_1$ and the standard deviation is $\sqrt{M_2-M_1^2}$.

## 4. Large corporates

### 4.1 Why a Pareto tail?

The large-corporate segment needs a model for how quickly the number of firms falls as revenue rises. A Pareto tail expresses this in multiples of revenue. Axtell [5, Figure 2] reports a power-law pattern in historical U.S. firm receipts. The paper motivates the family. The shape used here comes from a separate calculation with IRS data.

For the parent Pareto law, assume that raising a threshold by a factor $c\ge1$ multiplies the probability of exceeding it by $c^{-\kappa}$. At the lower bound $a$, the exceedance probability is one. Setting $c=r/a$ gives [6, equations 1–2]

$$
P(X>r)=(a/r)^\kappa,\qquad
F(r)=1-(a/r)^\kappa,\qquad r\ge a,\quad \kappa>0.
$$

The symbol $\kappa$ denotes the tail shape. The parent specification reserves $\alpha$ for risk confidence. With $F(a)=0$ and $D=1-(a/b)^\kappa$, applying §2 yields

$$
G(r)=\frac{1-(a/r)^\kappa}{D},
\qquad
g(r)=\frac{\kappa a^\kappa}{D r^{\kappa+1}},
\qquad
Q(p)=a(1-pD)^{-1/\kappa}.
$$

In the parent law, doubling a threshold multiplies the remaining share by $2^{-0.85}\approx0.555$. Truncation changes this ratio near the upper bound. At $\kappa=0.85$, the unbounded mean would involve the divergent integral of $r^{-0.85}$ from $a$ to infinity. A finite upper limit ensures finite moments and defines the bank's assumed coverage of very large firms.

### 4.2 Selecting the shape from IRS return counts

Use the share of returns in the USD 1 billion and above band among the three largest receipts bands in IRS Table 3.1 [2]. Pooling tax years 2021–2023 reduces reliance on any single year's mix. These years document the source of the assumption. The generator needs only the two bounds and the shape to draw large-corporate revenue for a single snapshot.

| Tax year | 250 to below 500 | 500 to below 1,000 | 1,000 and above | Total ≥250 | Share ≥1,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2021 | 4,594 | 2,322 | 2,963 | 9,879 | 29.99% |
| 2022 | 5,156 | 2,799 | 3,454 | 11,409 | 30.27% |
| 2023 | 5,278 | 2,853 | 3,638 | 11,769 | 30.91% |
| **Pooled** | **15,028** | **7,974** | **10,055** | **33,057** | **30.42%** |

Band limits are in nominal USD millions. Counts are IRS estimates. Sum the counts across years before taking the ratio, so each year's weight reflects its number of eligible returns. A corporation may appear in multiple years.

Fix $a=250$ and $b=100{,}000$ for the proposed bank. Match the bounded model's probability of reaching USD 1 billion to the pooled share.

$$
1-G(1{,}000)=
\frac{(250/1{,}000)^\kappa-(250/100{,}000)^\kappa}
{1-(250/100{,}000)^\kappa}
=\frac{10{,}055}{33{,}057}.
$$

The numerical solution is $\kappa\approx0.84836$. Use **$\kappa=0.85$** for generation. The rounded shape gives a 30.35% top-band share, about 0.07 percentage points below the pooled target. Fitting each year separately at the same ceiling gives 0.85892, 0.85190 and 0.83621, respectively.

| Receipts band, USD millions | Pooled IRS share | Model share at $\kappa=0.85$ |
| --- | ---: | ---: |
| 250 to below 500 | 45.46% | 44.80% |
| 500 to below 1,000 | 24.12% | 24.85% |
| 1,000 and above | 30.42% | 30.35% |

Only the top-band share enters the fit. The two lower bands show how well the model splits the remaining probability.

**Limits of the comparison.** The IRS groups active corporation returns across industries and includes exactly USD 250 million in the first band shown. The project puts that boundary in the middle market. Under IRS footnote 1, finance, insurance and holding companies are classified by total receipts. The IRS top band also includes firms above USD 100 billion. These differences limit how closely the pooled share can represent distinct nonfinancial bank borrowers.

### 4.3 Why a USD 100 billion ceiling?

The proposed ceiling allows the bank to serve borrowers with revenue above USD 50 billion while excluding firms above USD 100 billion. For example, Broadcom reported FY2025 consolidated net revenue of USD 63.887 billion and a USD 7.5 billion revolving facility with no borrowings outstanding at year-end [7]. This illustrates why the project models revenue, commitments and drawn balances separately. The full facility amount cannot be attributed to a single lender from these figures.

The ceiling is a portfolio design choice. The open-ended IRS top band cannot identify both the ceiling and the shape. To isolate the effect of the ceiling, hold $\kappa=0.85$ fixed in the comparison below.

For $\kappa\ne1$, integrate $r g(r)$ over the retained interval to obtain the mean.

$$
E[R]=\frac{\kappa a}{\kappa-1}
\frac{1-(a/b)^{\kappa-1}}{1-(a/b)^\kappa}.
$$

At $\kappa=1$, use $a\ln(b/a)/(1-a/b)$. All amounts below are in USD millions. The bold row is the proposed baseline.

| Upper bound | Median | Mean | P90 | Share at or above 1,000 |
| ---: | ---: | ---: | ---: | ---: |
| 10,000 | 537.46 | 1,094.56 | 2,544.99 | 27.63% |
| 20,000 | 549.43 | 1,349.46 | 2,978.76 | 29.07% |
| 50,000 | 557.79 | 1,738.92 | 3,356.51 | 30.00% |
| **100,000** | **561.00** | **2,076.06** | **3,523.09** | **30.35%** |

Raising the ceiling from USD 50 billion to USD 100 billion increases the theoretical mean by 19.39% and the median by 0.58%. Only about 0.496% of large-corporate draws exceed USD 50 billion. A small portfolio can therefore contain no such borrower. Do not force a minimum count.

As a separate check, divide total business receipts for the three bands across 2021–2023 by 33,057. After converting thousands of USD to millions, the result is USD 2,425.25 million per return [2]. The model mean falls below this figure. The IRS population includes firms beyond the ceiling, and its reporting units differ from the project's borrowers. The comparison supports a plausibility review only.

## 5. Integration and planned checks

### 5.1 Portfolio construction

1. Choose segment counts separately from the within-segment distributions. Record the generator version, settings, seed and snapshot date. Obtain one revenue draw per distinct obligor and check its segment.
2. Keep borrower attributes fixed across model comparisons using the same snapshot. A different simulation path changes the credit outcome, while annual revenue stays fixed.
3. Once facility generation is specified, aggregate this bank's commitments and EAD by borrower. Compare each amount with revenue and investigate unusual ratios by sector and product. Revenue alone cannot measure debt service capacity.
4. If balances are scaled to a portfolio EAD target, leave revenue unchanged and recheck these ratios. Report segment shares by borrower count and by EAD separately. Do not rescale stressed EAD.
5. If size affects the rating mix, avoid an additional size multiplier on M01 PD without a separate justification. Keep any future M13 group-sales measure and regulatory treatment distinct.

### 5.2 Verification plan

**Design-stage arithmetic.** Independent numerical integration in log revenue reproduced unit probability and the displayed means for both candidates and all ceiling scenarios. The quantile and CDF formulas agreed at the reported percentiles. These checks concern the equations only. The following checks remain planned for the future implementation.

| Check | Expected behavior |
| --- | --- |
| Units and boundaries | Require finite USD amounts. Accept USD 10 million and USD 250 million as middle market. Accept USD 250 million plus one dollar and USD 100 billion as large corporate. Reject one dollar below the minimum or above the maximum. |
| Reference calculation | Reproduce the pooled count ratio of 10,055 / 33,057 and the implied shape of approximately 0.84836. Use 0.85 for the analytical and sampling benchmarks, including the 30.35% top-band probability. |
| Conditional distribution | Check $G(a)=0$, $G(b)=1$, monotonicity and unit density integral. Check $G(Q(p))=p$ at central and tail probabilities. |
| Analytical benchmarks | Use the generation parameters in §1 for both the formulas and independent numerical integration. Round only the reported results. |
| Sampling and reproducibility | Repeat a fixed configuration and seed. Across independent seeds, assess quantiles and band counts with tolerances appropriate to the segment sample size. |
| Economic plausibility | Compare realized size, utilization and concentration after facility generation. Explain material differences from relevant external samples. |

Set numerical and sampling tolerances before implementation testing under the [Validation Framework](validation_framework.md). Matching published summaries supports a plausibility assessment. Predictive validation requires observed credit outcomes.

### 5.3 Open decisions

This draft uses the revenue bands in §1 and the USD 100 billion ceiling in §4.3. The financial reporting perimeter and the nominal reference year for the snapshot remain open. Next, choose the borrower mix jointly with the number of obligors, facility structure and exposure distribution. Review the resulting EAD weights before fixing the portfolio baseline. Sector allocation, rating mix, collateral, LGD, CCF and maturity assumptions remain open.

## 6. References

1. Benson, D., and K. Onishi (2020). [Are There Competitive Concerns in “Middle Market” Lending?](https://www.federalreserve.gov/econres/notes/feds-notes/are-there-competitive-concerns-in-middle-market-lending-20200810.html) *FEDS Notes*, Board of Governors of the Federal Reserve System, August 10. DOI 10.17016/2380-7172.2618. Table 1 reports borrower sales by loan in 2018 Q4. The lognormal fit in §3 is a project calculation.
2. Internal Revenue Service, Statistics of Income. [Corporation Income Tax Returns, Complete Report (Publication 16)](https://www.irs.gov/statistics/soi-tax-stats-corporation-income-tax-returns-complete-report-publication-16). Table 3.1, columns 12–14, rows “Number of returns” and “Business receipts”, and footnote 1. Source files for [2021 (PDF, printed p. 54)](https://www.irs.gov/pub/irs-prior/p16--2025.pdf#page=57), [2022 (XLSX)](https://www.irs.gov/pub/irs-soi/22co31ccr.xlsx) and [2023 (XLSX)](https://www.irs.gov/pub/irs-soi/23co31ccr.xlsx). In each workbook, M7:O7 contains estimated counts and M10:O10 contains business receipts in thousands of USD.
3. Stan Development Team. [Stan Reference Manual 2.21, §7.4, Sampling Statements](https://mc-stan.org/docs/2_21/reference-manual/sampling-statements-section.html). The continuous truncation formula gives the normalizing constant as the difference between the CDF values at the two bounds.
4. NIST/SEMATECH. [e-Handbook of Statistical Methods, §1.3.6.6.9, Lognormal Distribution](https://itl.nist.gov/div898/handbook/eda/section3/eda3669.htm). Two-parameter lognormal density, relation between scale and log location, and standard-form CDF and quantile function.
5. Axtell, R. L. (2001). [Zipf Distribution of U.S. Firm Sizes](https://doi.org/10.1126/science.1062081). *Science*, 293(5536), 1818–1820. [Figure 2, p. 1819](https://css1.gmu.edu/~axtell/Rob/Research/Pages/Firms_files/Science-2001-Axtell-1818-20.pdf#page=3) shows the upper tail of U.S. firm receipts in 1997 and motivates the choice of distribution family.
6. Aban, I. B., M. M. Meerschaert, and A. K. Panorska (2006). [Parameter Estimation for the Truncated Pareto Distribution](https://doi.org/10.1198/016214505000000411). *Journal of the American Statistical Association*, 101(473), 270–277. [Section 2, p. 271, equations (1) and (2)](https://www.stt.msu.edu/~mcubed/tpareto.pdf#page=2) gives the survival functions for the Pareto and upper-truncated Pareto distributions.
7. Broadcom Inc. [Form 10-K for the fiscal year ended November 2, 2025](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm). Part II, Item 8, Consolidated Statements of Operations and Note 10, Borrowings. Illustrative example for the revenue range in §4.3.
