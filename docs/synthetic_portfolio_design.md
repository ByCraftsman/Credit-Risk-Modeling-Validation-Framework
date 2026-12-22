# Synthetic Portfolio Design

**Version** 0.2.0 · **Status** Draft for review · **Date** 2026-12-22  
**Scope** Borrower composition, revenue, commitments and baseline exposure for a synthetic U.S. commercial and industrial (C&I) loan portfolio  
**Parent document** [Project Specification v0.2.0](https://github.com/ByCraftsman/Credit-Risk-Modeling-Validation-Framework/blob/340e57dd1d3821a5267e579de7252d10690dacfd/docs/project_specification.md) · §§3.1, 6.3, 7, 9.3 and 14.2

## 1. Portfolio baseline

Use **1,000 distinct obligors** and **USD 10 billion of baseline loan exposure at default (EAD)** after applying credit conversion factors (CCFs). This implies a mean EAD of **USD 10 million per obligor**. Fix the borrower counts before drawing revenue. Let each segment's share of EAD emerge from its borrowers' facilities.

Include performing U.S. nonfinancial borrowers and eligible term loans and revolving credit facilities from a hypothetical U.S. commercial bank (Project Specification §§3.1 and 7.2). Include only the bank's own share of each commitment. The public sources used here do not identify a single bank's eligible borrowers, their facilities and their credit outcomes together. A synthetic snapshot lets the project compare models on the same borrowers while documenting the evidence and judgment behind each input.

| Segment | Distinct obligors | Annual revenue, USD millions | Conditional distribution | Evidence for revenue distribution |
| --- | ---: | --- | --- | --- |
| Middle market (MM) | 800 (80%) | $10 \le R \le 250$ | Truncated lognormal with $\mu=\ln 45$ and $\sigma=1.75$ | Loan-level sales quantiles [1] |
| Large corporate (LC) | 200 (20%) | $250 < R \le 100{,}000$ | Upper-truncated Pareto with $\kappa=0.85$ | Pooled IRS return counts [2] inform the shape. The bank's assumed customer range sets the ceiling. |

| Design choice | Baseline | Reason and evidence |
| --- | --- | --- |
| Obligor count | 1,000 | Illustrative size for finite-portfolio experiments. Measure the resulting concentration before assessing granularity. |
| Borrower mix | 80% MM, 20% LC by count | The two revenue densities nearly meet at USD 250 million under this mix (§5). |
| Total loan EAD | USD 10 billion | Common scale for model comparisons. Public lending data provide a plausibility check (§6). |
| Expected commitment | Revenue elasticity $\beta=0.30$ in both segments | The bank's expected commitment grows more slowly than revenue (§7). |
| Borrower variation | Mean-one lognormal multiplier with log standard deviation $\sigma_C=0.30$ in both segments | Illustrative dispersion at a given revenue. The multiplier preserves the conditional mean before limits and scaling (§8). |

Sections 2–5 specify the borrower population. Sections 6–8 distinguish the bank's current commitments from EAD and explain the two parameters. Section 9 sets out construction, checks and open decisions. The numerical examples are design calculations. No loan book has been generated.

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

## 5. Borrower composition

### 5.1 What the data can tell us

Among businesses reporting at least USD 10 million in receipts, about 5% reach USD 250 million in each source. The units differ, so the calculations keep the two sources separate.

| Source and unit | USD 10M to below 250M | USD 250M and above | Share at or above USD 250M |
| --- | ---: | ---: | ---: |
| Census SUSB 2022, U.S. employer firms [8] | 270,067 | 14,940 | 5.24% |
| IRS 2021–2023, pooled active corporation returns [2] | 623,613 | 33,057 | 5.03% |

Both sources include industries outside the portfolio and firms above the USD 100 billion ceiling. They put exactly USD 250 million in the upper band. Section 1.1 puts it in MM. The IRS counts can include the same corporation in several tax years. These figures describe broad populations and cannot identify the borrower mix at one bank.

Bank lending data show why the mix can differ. Among the MM loans in [1, Table 1], the 75th percentile of borrower sales was USD 100.7 million. In the pooled IRS data, only 44,583 of 623,613 returns in the lower band (7.15%) reached USD 100 million. The comparison is approximate because the periods differ and a borrower can have several loans. Bräuning, Fillat and Joaquim [9, Figure 4] also find that larger firms tend to borrow from more banks, especially through syndicated lending. A firm can therefore appear in several banks' portfolios while counting once at each bank.

The **80/20 split is an empirically informed design choice**. It gives larger firms more weight than the population comparison would suggest. The ratio of LC to MM borrowers is $(200/800)/(33{,}057/623{,}613)\approx 4.72$ times the corresponding ratio of IRS returns. This is a consequence of the chosen mix. The data do not establish a 4.72-fold difference in the probability of borrowing from this bank.

### 5.2 Choosing a weight at the revenue boundary

The USD 250 million cutoff separates commercial segments. The baseline assumes no abrupt change in customer selection at that exact revenue. To reflect that assumption, compare how smoothly the two conditional densities join. Continuity of the density is optional. The combined distribution is valid for any segment weight between zero and one.

Let $q=N_{\mathrm{LC}}/N$ be the fraction of **distinct borrowers** in LC. Write $g_{\mathrm{MM}}$ and $g_{\mathrm{LC}}$ for the conditional densities from §§3–4. The revenue density for a uniformly selected borrower is

$$
f_R(r)=
\begin{cases}
(1-q)g_{\mathrm{MM}}(r), & 10\le r\le 250,\\
qg_{\mathrm{LC}}(r), & 250<r\le 100{,}000,\\
0, & \text{otherwise}.
\end{cases}
$$

Set $c=250$. In units of inverse USD millions, the left and right conditional densities at the cutoff are

$$
\begin{aligned}
d_{\mathrm{MM}} &= g_{\mathrm{MM}}(c^-)
= \frac{\phi(B)}{c\sigma[\Phi(B)-\Phi(A)]}
\approx 0.00087965,\\
d_{\mathrm{LC}} &= g_{\mathrm{LC}}(c^+)
= \frac{\kappa}{c[1-(c/100{,}000)^\kappa]}
\approx 0.00342101.
\end{aligned}
$$

Here $A$ and $B$ are the standardized log bounds in §3.2. Equating the **weighted** densities gives the reference share $q^\star$.

$$
(1-q^\star)d_{\mathrm{MM}}=q^\star d_{\mathrm{LC}}
\quad\Longrightarrow\quad
q^\star=\frac{d_{\mathrm{MM}}}{d_{\mathrm{MM}}+d_{\mathrm{LC}}}
\approx 0.204539.
$$

For each candidate, divide the weighted density just above the cutoff by the weighted density just below it. A ratio of one gives an exact join.

| MM / LC by count | LC obligors | Right / left density | Change across cutoff |
| --- | ---: | ---: | ---: |
| 90 / 10 | 100 | 0.432 | −56.79% |
| 85 / 15 | 150 | 0.686 | −31.37% |
| **80 / 20** | **200** | **0.972** | **−2.77%** |
| 75 / 25 | 250 | 1.296 | +29.63% |
| 70 / 30 | 300 | 1.667 | +66.67% |

Of the five candidates, 80/20 gives the smallest discontinuity. Use **200 LC borrowers** for generation. The 20.45% reference share is a diagnostic. Recalculate it if either distribution or its bounds change, and review any change to the fixed counts separately.

### 5.3 Fixed counts and exposure shares

Fixing the counts removes one source of variation across generated portfolios. Independent segment draws with probability 0.20 would give an LC count with mean 200 and standard deviation $\sqrt{1{,}000(0.20)(0.80)}\approx 12.65$. With fixed counts, revenue still varies within each segment. For example, §4.2 implies about $200\times 0.3035=60.7$ LC borrowers with revenue of at least USD 1 billion on average. Leave that count random.

Aggregate facility EAD by obligor before calculating the segment means $\bar E_{\mathrm{MM}}$ and $\bar E_{\mathrm{LC}}$. For positive total portfolio EAD, the realized LC exposure share is

$$
w_{\mathrm{LC}}=
\frac{q\bar E_{\mathrm{LC}}}
{(1-q)\bar E_{\mathrm{MM}}+q\bar E_{\mathrm{LC}}}.
$$

For example, if mean LC EAD were four times mean MM EAD, 20% of borrowers would account for 50% of exposure. Both the multiple and the resulting exposure share are illustrative. Report the realized share alongside the borrower counts, largest obligor weights and obligor-level HHI. Leave segment EAD shares unconstrained.

## 6. Total baseline loan EAD

### 6.1 What the target measures

For borrower $i$ and facility $j$, let $B_{ij}$ be the bank's drawn balance and $U_{ij}$ its available undrawn amount at the snapshot date. The current commitment is $C_{ij}=B_{ij}+U_{ij}$. Exclude repaid amounts that the borrower cannot redraw. For a syndicated facility, take the bank's participation before calculating either amount.

$$
C_i=\sum_j C_{ij},\qquad
EAD_{ij}=B_{ij}+CCF_{ij}U_{ij},\qquad
EAD_i=\sum_j EAD_{ij}.
$$

Retain the Project Specification §7.1 target of $\sum_i EAD_i=10{,}000{,}000{,}000$ USD for the baseline loan snapshot. Exclude the separate M10 bond portfolio. The mean per facility depends on the realized number of facilities. Neither a segment mean nor a borrower receives a fixed allocation.

If $m$ and $\ell$ denote the realized mean EADs in USD millions for MM and LC, respectively, the fixed counts imply

$$
800m+200\ell=10{,}000,\qquad \ell=50-4m.
$$

For example, means of USD 8 million and USD 18 million would put 36% of EAD in LC. Use this identity to reconcile results. It does not determine either mean on its own.

Holding default events, PDs, LGDs and dependence fixed, multiplying all loan balances by a common positive factor multiplies default-only losses by that factor. Relative loss rates and EAD weights stay unchanged. A one-basis-point loss on the baseline is USD 1 million. Absolute facility sizes and exposure relative to revenue still need review after scaling.

### 6.2 Evidence for the scale

Pinnacle Financial Partners reported USD 13.82 billion in C&I loan balances at year-end 2024, of which about USD 10.31 billion had contractual maturities beyond one year [10]. These are funded balances for a broader portfolio. They provide context for the size of the hypothetical bank's book.

For a second check, approximate exposure as $B+0.50(C-B)$, using the Federal Reserve's corporate stress-test loan equivalent draw rate as a reference [11]. **The 50% rate is for this illustration only.** Product-specific CCFs remain open. All amounts in the table are nominal USD millions per stated unit.

| Observation | Unit | Drawn or principal balance | Commitment | Illustrative EAD |
| --- | --- | ---: | ---: | ---: |
| Federal Reserve, MM, 2018 Q4 [1] | Loan | 4.60 | 7.10 | 5.85 |
| Flagstar, shared national credits, 2020 Q2 [13] | Borrower | 15.00 | 25.00 | 20.00 |
| Flagstar, shared national credits, 2021 Q2 [13] | Borrower | 10.00 | 20.00 | 15.00 |
| Flagstar, shared national credits, 2022 Q2 [13] | Borrower | 18.00 | 21.00 | 19.50 |

Pacific Premier reported 4,160 C&I loans and 3,009 relationships in 2024 Q1 [12]. Using $h=4{,}160/3{,}009$ as a rough conversion from loans to borrowers gives MM means of $7.10h\approx9.82$ for commitments and $5.85h\approx8.09$ for EAD. Combining the latter with the lowest and highest Flagstar examples gives the following range in USD millions, using the unrounded value of $h$.

$$
800(5.85h)+200\ell \approx 9{,}470\ \text{to}\ 10{,}470
\quad\text{for}\quad \ell\in[15,20].
$$

The USD 10 billion target falls within these illustrative cases. The calculation combines different years, lenders, products and borrower definitions. Pacific Premier also serves smaller businesses, a relationship can cover multiple entities, and Flagstar's shared credits include non-C&I lending. These comparisons establish neither a confidence interval nor the facility-count distribution. Revisit the scale when the facility mix is known.

## 7. Revenue and the bank's commitment

### 7.1 Conditional mean

Larger firms can use several banks and other sources of finance [9]. A single bank's commitment may therefore grow more slowly than the borrower's revenue. Use one constant elasticity across both segments to keep the mean continuous at the boundary.

Let $C_i^{\mathrm{raw}}$ denote the bank's total commitment to borrower $i$ before any limits or portfolio scaling. With $R$ in USD millions, set $R_{\mathrm{ref}}=250$ and define

$$
m_C(R)=E[C_i^{\mathrm{raw}}\mid R_i=R]
=C_{\mathrm{ref}}\left(\frac{R}{R_{\mathrm{ref}}}\right)^\beta,
\qquad \beta=0.30.
$$

Here $C_{\mathrm{ref}}>0$ is the conditional mean commitment in USD at the reference revenue. The elasticity $d\ln m_C/d\ln R=\beta$ is a scalar used only for generation. A tenfold difference in revenue implies a ratio of conditional mean commitments of $10^{0.30}\approx2.00$. Expected commitment relative to sales declines as $R^{-0.70}$. Review that ratio especially at the bottom of MM. Section 9 explains when the choice of dollar scale cancels out.

### 7.2 Choosing the elasticity

For segment $s$, write $M_s(t)=E[R^t\mid s]$. The ratio of population mean commitments before limits and scaling is

$$
G_C(\beta)=\frac{M_{\mathrm{LC}}(\beta)}{M_{\mathrm{MM}}(\beta)}.
$$

Average the powered revenues within each segment. Raising each segment's mean revenue to the power $\beta$ would ignore dispersion within the segment. Use the formula in §3.3 at $k=t$ for MM. Integrating $r^t g(r)$ from §4.1 gives the LC moment

$$
M_{\mathrm{LC}}(t)=
\frac{\kappa a^\kappa}{1-(a/b)^\kappa}
\begin{cases}
\dfrac{b^{t-\kappa}-a^{t-\kappa}}{t-\kappa}, & t\ne\kappa,\\
\ln(b/a), & t=\kappa.
\end{cases}
$$

| Elasticity | LC / MM mean commitment | Implied LC mean in USD millions given MM mean $7.10h$ | LC share using population means |
| ---: | ---: | ---: | ---: |
| 0.25 | 2.04 | 20.00 | 33.74% |
| **0.30** | **2.36** | **23.20** | **37.14%** |
| 0.35 | 2.75 | 26.98 | 40.73% |
| 0.50 | 4.42 | 43.35 | 52.47% |
| 1.00 | 29.62 | 290.70 | 88.10% |

The last column uses $G_C/(4+G_C)$ for the 800/200 mix. It is a ratio of expected commitment totals. Realized shares vary across snapshots.

Solving $G_C(\beta)=c/(7.10h)$ with the §6.2 reference commitments $c=20$ and $25$ gives about 0.250 and 0.325. If $h$ were 1.20 or 1.50 instead, the corresponding pairs would be 0.298–0.371 and 0.222–0.298. The project selects **0.30** as an empirically informed assumption and uses 0.25 and 0.35 for sensitivity checks. The comparisons cannot identify a bank-specific elasticity.

The sublinear relationship also reduces sensitivity to the upper tail. Raising the LC revenue ceiling from USD 50 billion to USD 100 billion increases the mean raw LC commitment by about 1.31% at $\beta=0.30$, compared with 19.39% under proportional allocation. Hold $C_{\mathrm{ref}}$ fixed for this comparison.

### 7.3 Why EAD shares can differ

For a segment with positive commitments, let $u_s=\sum_{i\in s}EAD_i/\sum_{i\in s}C_i$. This ratio includes the effect of CCFs. With positive MM EAD, the following identity holds for realized segment means.

$$
\frac{\bar E_{\mathrm{LC}}}{\bar E_{\mathrm{MM}}}
=\frac{\bar C_{\mathrm{LC}}}{\bar C_{\mathrm{MM}}}
\frac{u_{\mathrm{LC}}}{u_{\mathrm{MM}}}.
$$

Use the population commitment ratio of 2.3631 as an illustration. Equal conversion ratios imply an LC EAD share near 37.14%. With $u_{\mathrm{MM}}=0.80$ and $u_{\mathrm{LC}}=0.70$, it falls to 34.08%, or approximately USD 8.24 million per MM borrower and USD 17.04 million per LC borrower at the baseline total. Observed credit line utilization varies by firm size [14, Table 7]. The example ratios are illustrative. Derive EAD from facilities under M06.

## 8. Borrower-specific variation

### 8.1 One multiplier per obligor

A revenue-only rule would give borrowers with the same sales identical commitments. Working capital needs, collateral and the bank's role can vary even at similar sales. Sufi [15, Table IV] finds differences in the share retained by lead arrangers after controlling for firm sales and loan size. The MM commitment percentiles in [1] span USD 1.1 million at P10 to USD 17 million at P90 per loan. Chodorow-Reich et al. [14, Table 1] aggregate credit across lenders within asset bands. Neither source estimates the residual dispersion of one bank's commitment conditional on sales.

For each borrower, draw one independent standard normal $X_i$ at snapshot creation. Use a **mean-one lognormal multiplier** [4] with the same $\sigma_C=0.30$ in both segments.

$$
\eta_i=\exp\!\left(\sigma_C X_i-\frac{\sigma_C^2}{2}\right),
\qquad
C_i^{\mathrm{raw}}=m_C(R_i)\eta_i.
$$

Draw independently of revenue and across obligors. The baseline introduces no additional sector or rating effect in this residual. Keep it independent of the systematic and idiosyncratic default factors. Allocate the borrower total across facilities once. Keep that allocation fixed across paths and models using the same snapshot. A stress scenario changes the specified inputs while preserving the underlying borrower draw.

The adjustment $-\sigma_C^2/2$ keeps $E[\eta_i\mid R_i]=1$. Without it, the raw conditional mean would rise by $e^{0.045}-1\approx4.60\%$. The multiplier stays positive and has constant relative dispersion across revenue levels.

$$
\operatorname{Var}(\eta_i)=e^{\sigma_C^2}-1,\qquad
Q_\eta(p)=\exp\!\left(-\frac{\sigma_C^2}{2}+\sigma_C\Phi^{-1}(p)\right).
$$

Combining §§7–8 gives the baseline formula below. Compute revenue in USD millions and commitments in USD.

$$
C_i^{\mathrm{raw}}=C_{\mathrm{ref}}
\left(\frac{R_i}{250}\right)^{0.30}
\exp(0.30X_i-0.045).
$$

These conditional moments apply **before** limits and portfolio scaling. A finite snapshot need not have a sample mean multiplier of exactly one. Do not normalize the multipliers separately by segment.

### 8.2 Choosing the dispersion

The project uses two illustrative criteria. They make the implications of $\sigma_C$ explicit without claiming an empirical estimate.

**Variation within segments.** From §§3–4, compute $V_s=\operatorname{Var}(\ln R\mid s)$ by integrating the first two moments of log revenue. The resulting variances are 0.76979 for MM and 1.16090 for LC. Within a segment,

$$
\operatorname{Var}(\ln C_i^{\mathrm{raw}}\mid s)=\beta^2 V_s+\sigma_C^2.
$$

Balancing the two sources of variation across the 800/200 mix suggests $\sigma_C\approx\beta\sqrt{0.8V_{\mathrm{MM}}+0.2V_{\mathrm{LC}}}=0.2763$. The calculation excludes the difference between segment means. At $\sigma_C=0.30$, revenue accounts for about 45.9% of pooled within-segment log commitment variance under this model.

**Borrower ordering.** For independent draws with $R_B=kR_A$ and $k>1$, the log commitment ratio has mean $\beta\ln k$ and variance $2\sigma_C^2$. For $\sigma_C>0$,

$$
P(C_B^{\mathrm{raw}}<C_A^{\mathrm{raw}}\mid R_A,R_B)
=\Phi\!\left(-\frac{\beta\ln k}{\sqrt{2}\sigma_C}\right).
$$

Allowing about a 5% chance of a smaller commitment for the firm with ten times the sales gives $\sigma_C=\beta\ln(10)/[\sqrt{2}\Phi^{-1}(0.95)]\approx0.297$. At the selected value of 0.30, the probability is 5.17% for a tenfold sales difference and 31.20% for a twofold difference. Vary the elasticity and log standard deviation separately, even though both are 0.30 in the baseline.

| Case | $\sigma_C$ | P10 of multiplier | Median | P90 | Coefficient of variation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Revenue only | 0.00 | 1.000 | 1.000 | 1.000 | 0.0% |
| **Baseline** | **0.30** | **0.651** | **0.956** | **1.404** | **30.7%** |
| Higher dispersion | 0.50 | 0.465 | 0.882 | 1.675 | 53.3% |

For a raw conditional mean of USD 10 million, the middle 80% of baseline commitments ranges from about USD 6.51 million to USD 14.04 million. The multiplier has no upper bound. Its P99 is about 1.92, which makes the lower end of MM especially important when reviewing commitment relative to revenue.

**Effect on concentration.** At fixed revenue the multiplier increases the second moment of raw commitment by a factor of $E[\eta_i^2]=e^{0.09}\approx1.0942$ relative to the revenue-only case. Portfolio weights also depend on the realized total, limits and facility terms. Measure the change in concentration from the final obligor EADs.

## 9. Portfolio construction and planned checks

### 9.1 From borrower to facility

1. Record the generator version, settings, seed and snapshot date. Assign the fixed counts, draw revenue once per obligor and check the segment using unrounded revenue. Use separate random draws for revenue, commitment variation and later default simulations.
2. Compute $m_C(R_i)$ and apply $\eta_i$ once to obtain the bank's raw commitment for the borrower. Keep the multiplier and the raw amounts available for diagnostics. These are local generation quantities.
3. Once facility terms are specified, split that commitment using nonnegative shares $a_{ij}$ with $\sum_j a_{ij}=1$. For draw fraction $d_{ij}\in[0,1]$, set $C_{ij}^{\mathrm{raw}}=a_{ij}C_i^{\mathrm{raw}}$, $B_{ij}^{\mathrm{raw}}=d_{ij}C_{ij}^{\mathrm{raw}}$ and $U_{ij}^{\mathrm{raw}}=(1-d_{ij})C_{ij}^{\mathrm{raw}}$. Adding a facility redistributes the borrower total.
4. Apply the facility CCFs using §6.1. Calculate the common scale factor below, then multiply every drawn and undrawn amount by it. Recompute facility EAD from the scaled balances, aggregate by obligor and reconcile the portfolio. Leave revenue, ownership, utilization and CCFs unchanged.
5. Preserve the baseline snapshot for model comparisons. Use one default indicator per obligor and path across all of its facilities in Bernoulli models. Apply M16 shocks to a copy and report the change in EAD without rescaling. If size affects the rating mix, avoid an extra size multiplier on M01 PD without separate justification. Keep any future M13 group-sales measure and regulatory treatment distinct.

$$
s_{\mathrm{EAD}}=
\frac{10{,}000{,}000{,}000}
{\sum_{i,j}\left(B_{ij}^{\mathrm{raw}}+CCF_{ij}U_{ij}^{\mathrm{raw}}\right)}.
$$

Require a finite, positive denominator in USD. Record the unscaled total and the scale factor. Export the final balances as `drawn_amount` and `undrawn_amount` under the [Data Dictionary](data_dictionary.md). No new shared fields are required for this design.

**Scale and limits.** If allocation, draw fractions and CCFs are independent of the absolute dollar scale and no limits bind, a common $C_{\mathrm{ref}}$ cancels during scaling. Relative weights $(R_i/250)^\beta\eta_i$ then suffice to determine the final commitments. A meaningful comparison of unscaled dollar amounts requires an explicit reference amount. Revisit that amount and the order of operations when setting limits. Uniform scaling can breach a dollar cap or change commitment relative to revenue.

**Worked reconciliation.** In USD millions, split a raw commitment of 10 into a fully drawn term loan of 6 and a revolver with 1 drawn and 3 undrawn. At an illustrative revolver CCF of 0.50, borrower EAD is $6+1+0.50(3)=8.5$. If the whole portfolio has USD 8 billion of raw EAD, the factor is 1.25. Final borrower commitment is 12.5 and EAD is 10.625. The borrower retains the same portfolio EAD weight.

### 9.2 Verification plan

**Design-stage arithmetic.** Independent numerical integration in log revenue reproduced unit probability and the displayed revenue means for the ceiling scenarios. The quantile and CDF formulas agreed at the reported percentiles. The moment ratio in §7.2 and the log-revenue variances in §8.2 were also checked by numerical integration. These checks concern the equations only. The following checks remain planned for the future implementation.

| Check | Expected behavior |
| --- | --- |
| Borrower count | Require 800 MM and 200 LC obligors across all baseline seeds, with 1,000 distinct IDs in total. Each obligor must belong to one segment and have at least one eligible facility in the assembled loan snapshot. Reject a 799/201 split even though the total is correct. |
| Density at the boundary | Use unrounded conditional densities to reproduce the reference LC weight of approximately 0.204539 and the right-to-left ratio of approximately 0.97226 at the baseline weight of 0.20. |
| Conditional mean | At $R=250$, require $m_C=C_{\mathrm{ref}}$. Multiplying revenue by ten multiplies $m_C$ by $10^{0.30}$ within the eligible range. Recover $G_C(0.30)\approx2.3631$ by independent integration. |
| Borrower variation | At $\sigma_C=0$ require $\eta_i=1$. At $\sigma_C=0.30$ and $X_i=0$ require $\eta_i=e^{-0.045}$. Check raw conditional means, quantiles and ordering probabilities across independent samples. |
| Facility split | Sum raw facility commitments back to the obligor. A split that preserves drawn balances and CCF-adjusted undrawn amounts preserves borrower EAD and its concentration weight. |
| Baseline scaling | Reproduce the worked example. Reconcile baseline loan EAD to USD 10 billion and the obligor mean to USD 10 million. Verify unchanged EAD weights under common scaling and no normalization after stress. |
| Exposure reconciliation | Reconcile each segment's EAD to the sum of its obligors' EADs and both segments to portfolio EAD. Compare the LC share with the formula in §5.3. |
| Units and boundaries | Require finite USD amounts. Accept USD 10 million and USD 250 million as middle market. Accept USD 250 million plus one dollar and USD 100 billion as large corporate. Reject one dollar below the minimum or above the maximum. |
| Reference calculation | Reproduce the pooled count ratio of 10,055 / 33,057 and the implied shape of approximately 0.84836. Use 0.85 for the analytical and sampling benchmarks, including the 30.35% top-band probability. |
| Conditional distribution | Check $G(a)=0$, $G(b)=1$, monotonicity and unit density integral. Check $G(Q(p))=p$ at central and tail probabilities. |
| Analytical benchmarks | Use the generation parameters in §§1–8 for both the formulas and independent numerical integration. Round only the reported results. |
| Sampling and reproducibility | Repeat a fixed configuration and seed. Across independent seeds, assess quantiles and band counts with tolerances appropriate to the segment sample size. |
| Economic plausibility | Inspect commitments and EAD relative to revenue before and after scaling. Review size, utilization, segment shares and large exposures by product and sector. Revenue alone cannot measure debt service capacity. |

Set numerical and sampling tolerances before implementation testing under the [Validation Framework](validation_framework.md). Matching published summaries supports a plausibility assessment. Predictive validation requires observed credit outcomes.

For M15, aggregate to obligors before calculating exposure weights, top-N shares and the Herfindahl–Hirschman index (HHI). For E09, change one commitment parameter at a time, reuse underlying draws and check changes in exposure-weighted PD, LGD and expected loss. Report any remaining differences before attributing changes in loss risk to concentration.

### 9.3 Open decisions

- **Exposure limits (04-3).** Review absolute borrower limits, commitment relative to revenue, the reference dollar amount and how to reconcile any limits with the total EAD target. Recheck the conditional distributions after any adjustment.
- **Concentration diagnostics (04-4).** Select reporting cutoffs and criteria for reviewing the largest obligor weights, top-N shares, HHI and effective obligor count. The examples in this document impose no concentration thresholds.
- **Facility design and joint review.** The proposed one to three facilities per borrower still need count probabilities, product combinations, allocation shares, utilization and CCFs. Reassess the aggregate target and the segment means together once these are specified. The reporting perimeter, nominal reference year, sector allocation, ratings, collateral, LGD and maturity assumptions also remain open.

## 10. Revision history

| Version | Date | Scope |
| --- | --- | --- |
| 0.1.0 | 2026-12-19 | Borrower segments, revenue distributions and evidence for the parameters. |
| 0.2.0 | 2026-12-22 | Fixed borrower counts, baseline loan EAD, revenue elasticity, borrower variation and reconciliation checks. |

## 11. References

1. Benson, D., and K. Onishi (2020). [Are There Competitive Concerns in “Middle Market” Lending?](https://www.federalreserve.gov/econres/notes/feds-notes/are-there-competitive-concerns-in-middle-market-lending-20200810.html) *FEDS Notes*, Board of Governors of the Federal Reserve System, August 10. DOI 10.17016/2380-7172.2618. Table 1 reports borrower sales, commitments and utilization by loan in 2018 Q4. The lognormal fit in §3 is a project calculation.
2. Internal Revenue Service, Statistics of Income. [Corporation Income Tax Returns, Complete Report (Publication 16)](https://www.irs.gov/statistics/soi-tax-stats-corporation-income-tax-returns-complete-report-publication-16). Table 3.1, columns 9–14, rows “Number of returns” and “Business receipts”, and footnote 1. Source files for [2021 (XLSX)](https://www.irs.gov/pub/irs-soi/21co31ccr.xlsx), [2022 (XLSX)](https://www.irs.gov/pub/irs-soi/22co31ccr.xlsx) and [2023 (XLSX)](https://www.irs.gov/pub/irs-soi/23co31ccr.xlsx). In each workbook, use `J7:L7` and `M7:O7` for the two groups in §5.1, and `M7:O7` and `M10:O10` for the counts and business receipts (USD thousands) in §4.
3. Stan Development Team. [Stan Reference Manual 2.21, §7.4, Sampling Statements](https://mc-stan.org/docs/2_21/reference-manual/sampling-statements-section.html). The continuous truncation formula gives the normalizing constant as the difference between the CDF values at the two bounds.
4. NIST/SEMATECH. [e-Handbook of Statistical Methods, §1.3.6.6.9, Lognormal Distribution](https://itl.nist.gov/div898/handbook/eda/section3/eda3669.htm). Lognormal density, quantiles, moments and coefficient of variation.
5. Axtell, R. L. (2001). [Zipf Distribution of U.S. Firm Sizes](https://doi.org/10.1126/science.1062081). *Science*, 293(5536), 1818–1820. [Figure 2, p. 1819](https://css1.gmu.edu/~axtell/Rob/Research/Pages/Firms_files/Science-2001-Axtell-1818-20.pdf#page=3) shows the upper tail of U.S. firm receipts in 1997 and motivates the choice of distribution family.
6. Aban, I. B., M. M. Meerschaert, and A. K. Panorska (2006). [Parameter Estimation for the Truncated Pareto Distribution](https://doi.org/10.1198/016214505000000411). *Journal of the American Statistical Association*, 101(473), 270–277. [Section 2, p. 271, equations (1) and (2)](https://www.stt.msu.edu/~mcubed/tpareto.pdf#page=2) gives the survival functions for the Pareto and upper-truncated Pareto distributions.
7. Broadcom Inc. [Form 10-K for the fiscal year ended November 2, 2025](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm). Part II, Item 8, Consolidated Statements of Operations and Note 10, Borrowings. Illustrative example for the revenue range in §4.3.
8. U.S. Census Bureau. [2022 Statistics of U.S. Businesses, Annual Data Tables by Establishment Industry](https://www.census.gov/data/tables/2022/econ/susb/2022-susb-annual.html). Use the U.S. total rows and the Firms column in the two enterprise receipts tables. Sum `D12:D20` from the [six-digit NAICS table](https://www2.census.gov/programs-surveys/susb/tables/2022/us_6digitnaics_rcptsize_2022.xlsx) and add `D6` from the [large receipts table](https://www2.census.gov/programs-surveys/susb/tables/2022/us_naicssector_large_rcptsize_2022.xlsx) for the lower band. Sum `D7:D10` from the latter for the upper band. The USD 100 million and above subtotal in `D21` of the first table equals the sum of `D6:D10` in the second.
9. Bräuning, F., J. Fillat, and G. Joaquim (2021). [Corporate Finance and the Transmission of Shocks to the Real Economy](https://www.bostonfed.org/-/media/Documents/Workingpapers/PDF/2021/wp2118.pdf#page=10). Federal Reserve Bank of Boston, Working Paper 21-18, Figures 2 and 4. The 2019 comparison covers observed relationships with Y-14 banks and may undercount relationships outside the sample.
10. Pinnacle Financial Partners (2024). [Annual Report](https://www.sec.gov/Archives/edgar/data/1115055/000111505525000065/lpnfp2024_ars.pdf#page=76). C&I loan balances and contractual maturity distribution at December 31, 2024. Figures in the filing are in USD thousands.
11. Board of Governors of the Federal Reserve System (2026). [Supervisory Stress Test Model Documentation, Fall 2026, Credit Risk Models](https://www.federalreserve.gov/supervisionreg/files/fall-2026-credit-risk-models-description.pdf#page=29). Corporate EAD, equation A7 and the discussion of the loan equivalent draw rate. The 50% illustration in §6.2 is specific to this comparison.
12. Pacific Premier Bancorp (2024). [First-quarter investor presentation](https://www.sec.gov/Archives/edgar/data/1028918/000102891824000079/exhibit9921q24ipvdist423.htm), slide 28. C&I loans and relationships at March 31, 2024. The reported portfolio excludes SBA and franchise loans.
13. Flagstar Bancorp. Shared national credits (SNCs), average unpaid principal balances and commitments. [2020 Q2, slide 26](https://www.sec.gov/Archives/edgar/data/1033012/000103301220000080/fbcinvestorpresentationu.htm), [2021 Q2, slide 29](https://www.sec.gov/Archives/edgar/data/1033012/000103301221000083/fbc_2q21xearningsxpresen.htm) and [2022 Q2, slide 28](https://www.sec.gov/Archives/edgar/data/1033012/000103301222000074/fbc-2q22earningspresenta.htm). Use the SNC borrower figures separately from the per-loan leveraged lending figures on those slides.
14. Chodorow-Reich, G., O. Darmouni, S. Luck, and M. Plosser (2022). [Bank liquidity provision across the firm size distribution](https://doi.org/10.1016/j.jfineco.2021.06.035). *Journal of Financial Economics*, 144, 908–932. Tables 1 and 7 cover firm commitments and revolving credit utilization by asset size.
15. Sufi, A. (2007). [Information Asymmetry and Financing Arrangements: Evidence from Syndicated Loans](https://doi.org/10.1111/j.1540-6261.2007.01219.x). *The Journal of Finance*, 62(2), 629–668. Table IV, especially column 6, relates borrower characteristics to the lead arranger's retained share.
