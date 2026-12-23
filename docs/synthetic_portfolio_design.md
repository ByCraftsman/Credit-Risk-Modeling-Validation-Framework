# Synthetic Portfolio Design

**Version** 0.3.0 · **Status** Initial design baseline · **Date** 2026-12-23  

[Baseline](#1-shared-loan-portfolio) · [Borrowers](#2-from-a-borrower-to-a-loan-exposure) · [Facility mix](#23-facility-structure-and-allocation) · [Utilization and CCFs](#25-utilization-and-credit-conversion) · [Sectors](#26-sector-classification-and-allocation) · [Ratings and PD](#27-credit-rating-distribution-and-pd-mapping) · [LGD](#28-collateral-seniority-and-loss-given-default) · [Maturity](#29-facility-maturity) · [Limits and scaling](#3-exposure-limits-and-total-ead) · [Diagnostics](#4-portfolio-diagnostics) · [Verification](#5-verification-and-model-use) · [Appendices A–K](#guide-to-the-appendices) · [References](#references)

## 1. Shared loan portfolio

The reference portfolio represents one hypothetical U.S. commercial bank's share of performing commercial and industrial (C&I) loans. It lets different credit risk models use the same borrowers, facilities and starting balances. The bank provides term loans and revolving credit facilities to U.S. nonfinancial companies that rely on general corporate cash flows for repayment. Exclude specialized lending, financial institutions, public-sector borrowers, small businesses outside the revenue bands and the separate M10 bond portfolio.

**The bank limits total commitment to USD 75 million per borrower across all eligible facilities.** Section 3 applies this limit while targeting USD 10 billion of exposure at default (EAD). Numerical examples are design calculations.

| Decision | Setting |
| --- | --- |
| Portfolio size | 1,000 distinct borrowers and USD 10 billion of baseline loan EAD after credit conversion factors (CCFs) |
| Borrower count | 800 middle market (MM) and 200 large corporate (LC) |
| Primary industry | Ten selected U.S. industries, each with 80 MM and 20 LC borrowers |
| Borrower rating and PD | Four grades from A to B, with one physical one-year PD per grade |
| Commitment before limits | Revenue elasticity $\beta=0.30$ and log standard deviation $\sigma_C=0.30$ in both segments |
| Bank's commitment limit | USD 75 million per obligor |
| Facilities per obligor | One to three, with 1.40 expected per borrower |
| Drawn and undrawn balances | Fully funded term loans. Revolvers drawn 50% in MM and 25% in LC, with a 50% CCF on available undrawn amounts |
| Seniority and recovery | Senior lending with a common 25% fixed LGD per facility |
| Remaining contractual maturity | 1.5, 3.5 or 7 years per facility, with separate RCF and TL probabilities |
| Scale | Solve for one dollar amount using the EAD target and the commitment limit |
| Revenue ratios and concentration | Report distributions and large exposures without imposing additional targets |

The public observations differ in date, population and reporting unit. They inform the design of a synthetic book. Assessing predictive performance requires representative credit outcomes.

**How to read this document.** Sections 1–5 define the baseline rules and checks. The [appendix guide](#guide-to-the-appendices) links each decision to its evidence, calculations and limitations. See the [revision history](#committed-revision-history) for a summary of changes.

## 2. From a borrower to a loan exposure

### 2.1 Borrowers and revenue

Use the latest full fiscal year available for the borrowing entity on the snapshot date. Record annual revenue $Y_i$ in USD once for obligor $i$. Use $R_i=Y_i/10^6$ in the revenue formulas. All logarithms are natural. Classify borrowers before rounding.

| Segment | Count | Annual revenue in USD millions | Conditional revenue distribution |
| --- | ---: | --- | --- |
| MM | 800 | $10\le R_i\le250$ | Truncated lognormal with $\mu=\ln 45$ and $\sigma=1.75$ |
| LC | 200 | $250<R_i\le100{,}000$ | Upper-truncated Pareto with $\kappa=0.85$ |

Fix the counts first. Draw revenue independently within each segment using its conditional quantile and a uniform draw on the open unit interval. Measure how many LC borrowers exceed USD 1 billion in revenue without fixing that count. [Appendix A](#appendix-a-revenue-distributions) derives both distributions. [Appendix B](#appendix-b-borrower-mix-and-portfolio-size) explains the mix.

### 2.2 Relative commitment size

Draw one independent standard normal $X_i$ per borrower when the snapshot is created. Define the multiplier $\eta_i$ and a dimensionless size score $r_i$.

$$
\eta_i=\exp\!\left(\sigma_C X_i-\frac{\sigma_C^2}{2}\right),
\qquad
r_i=\left(\frac{R_i}{250}\right)^\beta\eta_i.
$$

The multiplier has mean one. At a fixed reference amount, ten times the sales gives about twice the expected commitment before limits. Keep the multiplier independent of revenue, other borrowers and the default factors. Include no additional rating or sector effect in this residual. Reuse the draw across facilities, model runs and stress scenarios for the same borrower snapshot.

The v0.2.0 dollar representation $C_i^{\mathrm{raw}}=C_{\mathrm{ref}}r_i$ remains useful for interpreting the raw distribution in [Appendix C](#appendix-c-commitment-size-and-dispersion). For generation, $r_i$ alone determines relative size before the cap. The final commitment depends on §3, so the raw elasticity and dispersion need not hold after scaling and limits.

### 2.3 Facility structure and allocation

Draw one product combination per borrower. The selected row determines both the number of facilities and the fraction of the bank's total commitment assigned to each. TL denotes a term loan and RCF a revolving credit facility. The allocation percentages follow the product order shown.

| Product combination | Facilities | MM probability | LC probability | Commitment allocation |
| --- | ---: | ---: | ---: | --- |
| TL only | 1 | 20% | 10% | 100% |
| RCF only | 1 | 45% | 55% | 100% |
| RCF + TL | 2 | 30% | 30% | 80% / 20% |
| RCF + TL + TL | 3 | 5% | 5% | 80% / 10% / 10% |

Each probability column sums to 100%. Both segments have a 65% / 30% / 5% distribution over one, two and three facilities. The only segment difference moves ten percentage points from TL only to RCF only for LC. This makes access to revolving credit more frequent for larger borrowers without assuming that this bank holds more contracts per LC borrower.

- **Draw once.** Use an independent categorical draw for each borrower conditional on its segment. Keep this draw separate from the revenue and commitment shocks. Do not redraw the number of facilities or force the sample frequencies to equal their probabilities.
- **Conserve the commitment.** The percentages divide the bank’s final commitment to a borrower across that borrower’s facilities. Apply them to the final commitment from §3. Do not apply the USD 75 million limit separately to each row of facility data.
- **Keep the product mix fixed when splitting term debt.** A third facility splits the term portion equally between two distinct contracts with separate facility IDs. Each TL receives its own remaining term in §2.9. A later recovery model may also distinguish the two contracts. If both loans have identical terms, the split alone must leave borrower risk unchanged.
- **Model at most one RCF per borrower at this bank.** This is a simplification of the synthetic lender's positions. A borrower may have credit lines elsewhere. Introduce multiple revolvers or several TLs without an RCF when their terms matter to an experiment. [Appendix G.1](#g1-what-a-single-revolver-preserves) describes when combining lines preserves EAD.

These probabilities and allocations are illustrative design choices. [Appendix F](#appendix-f-facility-design-and-concentration-checks) compares their implications with public observations and defines checks for the portfolio generator.

### 2.4 Facility terms and EAD

Define the bank's current commitment $C_i$ as the sum of its drawn balances and available undrawn amounts for that borrower. Take only the bank's participation in syndicated facilities. Exclude repaid principal that the borrower cannot redraw.

For facility $j$, let $a_{ij}$ be its share of the borrower's commitment and $d_{ij}$ the fraction drawn. Require $a_{ij}>0$, $\sum_j a_{ij}=1$, and $d_{ij},CCF_{ij}\in[0,1]$. Conditional on these terms, the fraction of commitment that enters EAD is

$$
u_i=\sum_j a_{ij}\big[d_{ij}+CCF_{ij}(1-d_{ij})\big].
$$

This fraction includes the funded balance and the converted undrawn balance. A fully drawn facility contributes its full allocation share. A fully undrawn revolver contributes its share times its CCF. Once §3 gives $C_i$, use the M06 facility calculation.

$$
\begin{aligned}
C_{ij}&=a_{ij} C_i, & B_{ij}&=d_{ij} C_{ij}, & U_{ij}&=(1-d_{ij})C_{ij},\\
EAD_{ij}&=B_{ij}+CCF_{ij} U_{ij}, &
EAD_i&=\sum_j EAD_{ij}=u_i C_i.
\end{aligned}
$$

Contractual remaining maturity must cover the one-year horizon under [§2.9](#29-facility-maturity). Select the combination and shares in §2.3 and the terms in §2.5 before computing $u_i$ and solving for the scale in §3.

### 2.5 Utilization and credit conversion

Utilization is the fraction of the current commitment already drawn at the snapshot. The CCF applies only to the balance still available for drawdown. Use fixed values within each row for the common baseline.

| Facility | Drawn fraction $d$ | Available undrawn fraction | Stored `ccf` | Facility EAD / commitment |
| --- | ---: | ---: | ---: | ---: |
| TL, either segment | 100% | 0% | 0.00 | 100% |
| MM revolver | 50% | 50% | 0.50 | 75% |
| LC revolver | 25% | 75% | 0.50 | 62.5% |

- **Term loans.** Include only fully funded loans without redraw rights or delayed draws. Current commitment equals remaining principal. Use zero as a numeric convention for `ccf` because the undrawn balance is zero. Its value cannot affect EAD.
- **Revolvers.** Treat the entire unused portion of the modeled commitment as available at the snapshot. Retain the RCF conversion factor even in a fully drawn test case. Leave covenant changes, cancellations and utilization dynamics to dedicated experiments.
- **Mixed borrowers.** With 80% allocated to the RCF and 20% to term debt, EAD equals 80% of total commitment in MM and 70% in LC. Splitting the term portion equally leaves those fractions unchanged.

These are educational assumptions informed by public comparisons. The RCF CCF is an economic input for M06. Keep regulatory treatment separate in M13. [Appendix G](#appendix-g-utilization-and-credit-conversion) explains the evidence, the variation in utilization that fixed rates omit and the effect of changing CCFs in M16.

### 2.6 Sector classification and allocation

Give each obligor one primary industry and keep it for the life of the snapshot. Use the ten selected sectors of the 2022 North American Industry Classification System (NAICS) for the United States below [20]. Store the exact string in the first column in the existing `obligors.sector_id` field. The ranges are single sector labels. All facilities inherit their owner's sector through the obligor key.

| `sector_id` | Industry |
| --- | --- |
| `23` | Construction |
| `31-33` | Manufacturing |
| `42` | Wholesale Trade |
| `44-45` | Retail Trade |
| `48-49` | Transportation and Warehousing |
| `51` | Information |
| `54` | Professional, Scientific, and Technical Services |
| `56` | Administrative and Support and Waste Management and Remediation Services |
| `62` | Health Care and Social Assistance |
| `72` | Accommodation and Food Services |

The generator represents these ten industries only. Apply the borrower and repayment criteria in §1 separately. A contractor's general working-capital facility can qualify under `23`. A loan serviced solely by one project's cash flows remains outside the book. Additional industries can enter a later design with a documented change in coverage.

1. **Fix counts within each segment.** Assign 80 MM and 20 LC borrowers to each sector. Each sector has 100 borrowers. The equal counts provide a controlled comparison across industries.
2. **Randomize membership once.** Within MM and LC separately, sort borrower IDs before applying a random permutation from a dedicated seeded stream. Allocate successive blocks of 80 or 20 in the table order. Keep assignments independent of revenue, commitment scores, facility choices and risk draws.
3. **Keep balances unchanged.** Leave the §3 calculation independent of sector. Report the resulting EAD shares. Do not rescale individual sectors, move large borrowers to balance EAD or redraw memberships across model runs.

Each sector has 10% of borrowers and an expected 10% of total EAD over assignments. Actual EAD shares can differ. This balanced teaching portfolio omits industry differences in the distribution of size, loan terms and credit quality. [Appendix H](#appendix-h-sector-design-and-checks) gives the evidence and the implications for experiments.

### 2.7 Credit rating distribution and PD mapping

Assign one synthetic borrower grade at the snapshot. M01 uses that grade to select a cumulative one-year physical probability of default (PD). The counts are educational choices. The PD column uses published first-year U.S. corporate default frequencies as an external benchmark [23, Table 25]. Applying those frequencies to this loan book is an empirically informed assumption.

| Grade | MM count (share) | LC count (share) | All borrowers | One-year PD | Stored `pd` |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 40 (5%) | 40 (20%) | 80 | 0.06% | 0.0006 |
| BBB | 200 (25%) | 80 (40%) | 280 | 0.18% | 0.0018 |
| BB | 360 (45%) | 60 (30%) | 420 | 0.67% | 0.0067 |
| B | 200 (25%) | 20 (10%) | 220 | 3.16% | 0.0316 |
| **Total** | **800** | **200** | **1,000** | | |

1. **Assign grades once.** Within each segment, independently shuffle the specified grade labels against the sorted obligor IDs with a dedicated seeded stream. Keep this permutation separate from the sector permutation, balances, products and default draws. Impose no grade quotas within sectors.
2. **Map the grade once per borrower.** Use the existing `rating_set_id` and `rating` keys to retrieve one `rating_parameters` row. Store the M01 candidate with its calibration metadata in `pd_estimates` and select its ID before joining facilities. Both segments use the same PD for a given grade. Size affects the grade mix only in this step.
3. **Keep the event consistent.** Start with performing borrowers. Count the first qualifying issuer default in the next year, including a selective default under the source convention. In the Bernoulli models, all facilities of that borrower share the event. Keep their loss severities separate. Hold grades and selected baseline PDs fixed across default simulations.

Only A, BBB, BB and B are available as starting grades in this design. These labels describe synthetic risk categories. See [Appendix I.1](#i1-rating-scale-and-default-event) for the population and event differences and [Appendix I.2](#i2-choosing-the-grade-mix) for the evidence behind the mix.

### 2.8 Collateral, seniority and loss given default

Treat the bank's term loans and revolvers as senior obligations. Set `facilities.fixed_lgd` to **0.25** for every facility in the reference book. This represents 75% nominal recovery conditional on default. Retain facility-level loss calculations so that experiments can vary the loss rate by contract.

| Decision | Scope of the baseline |
| --- | --- |
| Seniority | Exclude contractually subordinated debt. Senior status alone implies no specific lien or collateral coverage. |
| Collateral | Allow secured and unsecured lending within the population. Leave individual collateral status, liens, collateral values and guarantees unspecified. |
| Recovery | Use one fixed loss rate for both products and both segments. Apply it to final EAD, including the converted undrawn balance. Model no separate recovery timing, discount or workout expense. |

The common rate represents the combined recovery assumption. Do not deduct collateral proceeds again or reduce EAD for collateral. Keep the USD 75 million commitment limit and the USD 10 billion EAD target unchanged. [Appendix J.1](#j1-recovery-evidence-and-scope) explains the 25% choice and its limits.

### 2.9 Facility maturity

Measure `facilities.remaining_maturity_years` from the snapshot date to the contractual end of the facility. For an RCF, use the end of the committed line, even when a particular drawing is due sooner. For a TL, use the final contractual repayment date. Use the terms in force on the snapshot date. Assume no future renewal or refinancing.

| Remaining term | Value in years | RCF probability | TL probability |
| --- | ---: | ---: | ---: |
| 1 to 2 years, inclusive | 1.5 | 25% | 10% |
| Over 2 through 5 years | 3.5 | 72% | 51% |
| Over 5 years | 7.0 | 3% | 39% |

Each product column sums to 100%. Draw one value per facility after choosing its product in §2.3. Use a dedicated seeded stream in stable facility ID order. Draw independently across facilities conditional on product, including the two TLs of a three-facility borrower. Both borrower segments use the same product table. Keep the results fixed across simulation paths and model comparisons.

Use only facilities that cover the full one-year horizon. Exclude demand facilities and maturities below one year. The probabilities in the table apply to the eligible book. Draw directly from this table to preserve the borrower and facility mix. No portfolio rescaling depends on maturity.

The first two values represent interval midpoints. Seven years is an illustrative value for the open upper band. [Appendix K.1](#k1-remaining-term-evidence) derives the probabilities and explains the coverage limits. The one-year default horizon and M13 effective maturity are separate quantities.

## 3. Exposure limits and total EAD

### 3.1 One commitment limit per borrower

Set $H=75{,}000{,}000$ USD for the bank's combined eligible commitment to each obligor. Aggregation prevents a facility split from increasing the borrower's limit. The full commitment captures the amount the bank has agreed to make available, even when utilization is low. [Appendix D](#appendix-d-evidence-and-calculations-for-exposure-limits) gives the evidence for an internal limit [16–18].

This simplified internal policy applies to a single legal borrower within the modeled loan book. It omits connected-group aggregation, risk-grade tiers and discretionary exceptions. Regulatory exposure measures and M13 treatments remain separate.

Since the baseline restricts CCFs to $[0,1]$, $0\le EAD_i\le C_i\le H$. A separate EAD limit at the same amount would duplicate this constraint. The maximum possible share of the USD 10 billion baseline is 0.75%. A borrower at the limit with $u_i=0.80$ has USD 60 million of EAD and a 0.60% share.

### 3.2 Solve for commitments and EAD together

**Proposed change.** Project Specification §7.1 scales all initial balances by one factor. A final uniform increase can breach a binding limit. Apply the common scale to each size score **inside** the limit and solve for the target after CCFs. Let $E_\star=10{,}000{,}000{,}000$ USD and let $A$ be the scale in USD.

$$
C_i(A)=\min(A r_i,H),\qquad
F(A)=\sum_i u_i C_i(A),\qquad F(A)=E_\star.
$$

Hold allocation shares, draw fractions and CCFs fixed during this calculation. If they later depend on dollar size, revisit this equation before using it. In the earlier notation, $A=sC_{\mathrm{ref}}$. Only the product enters the solution. A fixed USD 15.5 million reference amount would add no independent control.

1. **Check capacity.** Require finite positive scores and valid facility inputs. If $E_\star>\sum_i u_iH$, report the shortfall and stop. A borrower with $u_i=0$ adds no EAD capacity.
2. **Try the unconstrained solution.** Set $A_0=E_\star/\sum_i u_i r_i$ for a positive denominator. If every $A_0r_i\le H$, use $A_0$. This reproduces common scaling.
3. **Resolve binding limits.** Otherwise find the smallest scale reaching the target. The function is continuous, increasing until capacity and constant thereafter. Bisection on $[A_0,\max_{i:u_i>0}(H/r_i)]$ is sufficient. At exact capacity the upper endpoint is the first scale reaching it.
4. **Reconcile the snapshot.** Use the resulting commitments in §2.4. Recompute EAD from the final balances, check the limits and compare the facility, borrower, segment and portfolio totals. Record capacity, the scale, the number at the limit and the residual $F(A)-E_\star$. Preserve the original scores and draws.

Only uncapped borrowers retain their relative commitment proportions. Omit any further portfolio-wide multiplier. Set numerical tolerances before testing and round only for presentation.

### 3.3 Worked example with a binding limit

Consider a three-borrower example with a USD 120 million EAD target and the same USD 75 million limit. All amounts in this example are USD millions. The size scores and terms were chosen for hand calculation.

| Borrower | Size score | EAD fraction | Final commitment | Final EAD | EAD share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 0.80 | 75 | 60 | 50% |
| 2 | 2 | 0.50 | 60 | 30 | 25% |
| 3 | 1 | 1.00 | 30 | 30 | 25% |
| **Total** | | | **165** | **120** | **100%** |

The unconstrained scale is $120/5.2\approx23.08$, which would give borrower 1 a commitment of about 92.31. Limiting it to 75 leaves 60 of EAD for the other two borrowers. Their combined EAD is $0.50(2A)+1.00(A)=2A$, so $A=30$.

Borrower 1 holds a fully drawn term loan of 15 and a revolver of 60, split into 30 drawn and 30 undrawn. At a revolver CCF of 0.50, the two facilities produce $15+30+0.50(30)=60$ of EAD. Borrower 2 could hold an undrawn revolver at the same CCF and borrower 3 a fully drawn term loan. These terms serve the example only.

## 4. Portfolio diagnostics

### 4.1 Commitment and EAD relative to sales

For each borrower, divide $C_i$ and $EAD_i$ by annual revenue $Y_i$, with all amounts in USD. Report the median, P90, P99 and maximum by segment. Identify the borrowers for which commitment exceeds annual revenue and their share of EAD. Inspect the lower end of MM separately because the raw mean commitment-to-sales ratio declines as $R^{-0.70}$.

Retain the pre-limit benchmark at the unconstrained scale and the final ratios so reviewers can see the effect of the limit. A large ratio calls for a review of product terms, utilization and the borrower’s size. Sales alone cannot establish repayment capacity [16]. Keep the balances unchanged. The baseline sets no 50% or 75% policy threshold. [Appendix D](#appendix-d-evidence-and-calculations-for-exposure-limits) illustrates what this choice implies.

### 4.2 Name concentration

Sum facility EAD by obligor before ranking. For a positive realized portfolio total $E$, let $w_i=EAD_i/E$ and let $w_{(1)}\ge\cdots\ge w_{(N)}$ denote the sorted shares.

$$
HHI=\sum_{i=1}^{N} w_i^2,\qquad
N_{\mathrm{eff}}=\frac{1}{HHI},\qquad
\mathrm{Top}(k)=\sum_{m=1}^{k}w_{(m)}.
$$

Use decimal shares for the Herfindahl–Hirschman index (HHI). Its reciprocal gives the number of equal exposures with the same HHI. The market competition measure in [1] uses lender market shares, so its thresholds do not apply to borrower EAD weights. Report the EAD shares of the largest name, the top five names and the top ten names. Use $k\le N$ for smaller test portfolios. Report sector HHI separately under §4.3.

| Check or comparison | Interpretation |
| --- | --- |
| Equal weights at 1,000 names | HHI is 0.001 and the effective count is 1,000. Top 1, Top 5 and Top 10 are 0.10%, 0.50% and 1.00%. |
| USD 75 million limit and USD 10 billion of EAD | Top 1, Top 5 and Top 10 cannot exceed 0.75%, 3.75% and 7.50%. Also $HHI\le w_{(1)}\le0.0075$. These bounds apply to the specified baseline only. |
| Three names in §3.3 | HHI is 0.375, effective count is about 2.67 and Top 2 is 75%. The example has its own denominator. |
| Realized segment mix | Compare HHI with the minimum for the observed MM and LC EAD shares, derived in [Appendix F.4](#f4-a-concentration-benchmark-for-a-given-segment-mix). This distinguishes the effect of segment mix from variation within segments. |
| Same draws, with and without the dollar limit | Reconcile each variant to the same target. Compare top shares, HHI, names at the limit and MM/LC shares across seeds. |

**How to judge concentration.** Investigate violations of mathematical bounds, broken aggregation or concentration changes after an economically identical facility split as errors. Review large exposures against the same inputs without the cap, the realized segment mix and the range across seeds. Report persistent reliance on a few names or a single sector and its implications for the intended experiment. No HHI or effective-count threshold automatically accepts the book.

Exposure weights measure the size of positions. Risk contributions also depend on PD, LGD and dependence. Leave risk allocation to M15 and finite-portfolio comparisons to E07. In E09, reuse draws and report changes in exposure-weighted PD, LGD and expected loss alongside the change in concentration.

### 4.3 Sector concentration

For each sector $g$, report distinct obligor counts by segment, total EAD $E_g$ and the share $W_g=E_g/E$. Sum obligor EAD once per sector. Use the actual total $E$ for the snapshot or scenario.

$$
HHI_{\mathrm{sector}}=\sum_{g=1}^{10} W_g^2
=0.10+\sum_{g=1}^{10}(W_g-0.10)^2.
$$

Report the largest sector and its share alongside sector HHI. Equal EAD gives the minimum of 0.10. Fixed counts alone do not guarantee that minimum. Check the sum of sector EAD against portfolio EAD. Review deviations against the largest borrowers and the sector mix of drawn and undrawn balances. [Appendix H.2](#h2-expected-variation-with-balanced-counts) provides a scale for variation under random assignment. The baseline imposes no sector EAD limit.

### 4.4 Rating mix and default exposure

For obligor $i$, let $p_i$ be the selected one-year PD and $w_i=EAD_i/E$ its share of the loan book. Report counts and EAD by grade and segment. Distinguish the following measures.

| Measure | Calculation | Interpretation |
| --- | --- | --- |
| Mean PD by borrower | $\sum_i p_i/N$ | Expected fraction of borrowers that default |
| Expected default count | $\sum_i p_i$ | Expected number of distinct defaulting borrowers in the Bernoulli models |
| EAD-weighted PD | $\sum_i w_i p_i$ | Expected fraction of starting EAD attached to defaulting borrowers |

The grade counts in §2.7 imply a mean PD of **1.0318%** and **10.318 expected defaults**. Recompute the EAD-weighted PD from the actual snapshot. Use §4.5 to incorporate LGD. [Appendix I.3](#i3-portfolio-checks-and-sensitivity) gives a numerical comparison and a sensitivity to the share of B borrowers.

### 4.5 Expected loss

For borrower $i$, add the facility losses conditional on default to obtain the event loss $v_i$. Apply the borrower's selected one-year PD $p_i$ once. With fixed facility inputs, the reference portfolio has

$$
v_i=\sum_j EAD_{ij}LGD_{ij},\qquad
EL=\sum_i p_i v_i,\qquad
\frac{EL}{E}=0.25\sum_i w_i p_i.
$$

The final equality uses the common 25% LGD. With the illustrative balances in G.3 and the grade mix in §2.7, one-year EL is approximately **USD 24.04 million**, or **24.04 basis points of EAD**. Report EL by borrower segment and grade. Recompute it from each snapshot's assigned grades and facility balances. The design figure is a comparison point. [Appendix J.2](#j2-loss-calculation-and-verification) gives a hand check and [J.3](#j3-sensitivity-and-model-use) separates LGD and rating effects.

### 4.6 Maturity profile

Report the number of facilities, drawn balance and EAD in each band of §2.9 by product and in total. Calculate each share using its own denominator. For facility remaining term $\tau_{ij}$ and portfolio EAD $E$, compute the EAD-weighted remaining term in years as

$$
\bar{\tau}_{EAD}=\frac{\sum_{i,j}EAD_{ij}\tau_{ij}}{E}.
$$

This describes the contractual maturity profile. Retain the one-year PD for every eligible facility of the same borrower. [Appendix K.2](#k2-portfolio-maturity-checks) gives design comparisons for the maturity distribution.

## 5. Verification and model use

### 5.1 Planned checks

| Purpose | Checks | Treatment |
| --- | --- | --- |
| Snapshot validity | Verify distinct IDs, 800/200 counts, revenue boundaries, one to three eligible facilities per borrower under §2.3, valid owners, units, maturity and facility terms. Check the limit on the sum of all facilities per borrower. | Reject an invalid baseline. Identify the offending record or failed condition. |
| Amount reconciliation | Match drawn plus undrawn balances to commitments. Recompute EAD by facility, borrower and segment. Verify the target, implied mean and equation in [Appendix B](#appendix-b-borrower-mix-and-portfolio-size). | Report any material residual and stop acceptance for the affected use. |
| Baseline facility terms | Check §2.5 amounts by product, including zero undrawn TLs. For mixed borrowers verify EAD fractions of 0.80 in MM and 0.70 in LC. | Apply these settings only to the reference generator. The Data Dictionary's independent test case and M06 boundary cases use their own valid inputs. |
| Remaining maturity | Require a finite term in years and `remaining_maturity_years >= horizon_years`. Check the three supported values and product probabilities in §2.9 separately for this generator. Reconcile EAD across maturity bands. | Reject invalid terms. Compare distributions across seeds without forcing exact counts. Use [Appendix K.3](#k3-boundary-cases-and-model-use) to test the horizon boundary and unchanged losses. |
| Sector assignment | Require exactly one recognized `sector_id` per borrower and 80 MM plus 20 LC in each sector. Reconcile 1,000 distinct names and sector EAD totals. Ensure a facility split leaves name and sector HHI unchanged when terms are identical. | Reject invalid mappings or counts in this baseline. Review EAD shares without forcing equality. E10 variants declare their own counts. |
| Ratings and PDs | Reconcile the §2.7 counts, map each grade to a unique decimal PD and verify the selected one-year physical candidate per borrower. Check increasing PD from A through B and the 10.318 expected count. | Reject invalid assignments and lookups. These numerical checks apply to the baseline grade mix and rating set. See [Appendix I.4](#i4-model-and-verification-boundaries). |
| Severity and expected loss | Require a finite `fixed_lgd` in [0, 1] for each facility and 0.25 for the baseline. Reconcile `loss_if_default`, `event_loss` and PD-weighted totals by grade, segment and portfolio. | Check the common-rate identity in §4.5 on the baseline and the separate mixed-LGD example in [Appendix J.2](#j2-loss-calculation-and-verification). Reject inconsistent results. |
| Facility construction | Require unique facility IDs, a single owner per facility, a supported combination, positive shares summing to one and the product allocations in §2.3. A split preserving terms and product totals must pass the test in [Appendix F.3](#f3-when-a-facility-split-changes-risk). | Reject inconsistent amounts or product assignments. Check sampling frequencies across seeds separately. |
| Mathematical verification | Check conditional CDFs, quantiles, raw moments, multiplier behavior, limiting cases and the worked examples. Verify that preserving drawn and CCF-adjusted undrawn totals preserves name weights. | Test the implementation separately from individual generated snapshots. See [Appendix E](#appendix-e-reference-cases-for-future-tests). |
| Economic review | Compare facility and obligor sizes, utilization, remaining terms, dispersion, ratios, sector shares and name concentration. Examine both tails and note population differences. | Investigate and document the implications before changing assumptions. Never redraw a book solely to improve a diagnostic. |

Set numerical and statistical tolerances before implementation testing. Across seeds, use sample sizes appropriate to each segment. The appendices provide analytical benchmarks. No portfolio generator or model test has been run at this stage.

### 5.2 Using a common snapshot

- Record the snapshot date and ID, reporting perimeter, generator version, input versions, configuration and seed. Separate revenue draws, commitment variation, facility draws, maturity draws, sector and rating permutations, and later default simulations. Record the industry list, grade counts, LGD assumption, product maturity probabilities and allocation settings in the generator configuration. Keep revenue, segment, size scores, product type, allocation shares and limit diagnostics local to generation until a consuming module requires shared fields.
- Export final `drawn_amount`, `undrawn_amount`, `ccf` and `remaining_maturity_years` under the Data Dictionary. M06 computes facility EAD. Use §2.7 for the baseline M01 selection. Preserve all alternative PD candidates. M05 supplies `fixed_lgd` under §2.8. Reuse the borrower mapping for event losses.
- Keep positions and risk inputs fixed when E02 compares dependence models. Within each Bernoulli model, a borrower's facilities share one default event. M11 uses an obligor event count. Keep M10 bonds separate and preserve economic inputs when M13 applies regulatory treatments.
- A change to positions or selected base inputs creates a distinct snapshot. Document the model or experiment that requires the variation. For M16, derive scenario inputs from the preserved baseline, report actual stressed EAD and use that total for stressed exposure shares. Do not rerun §3 to restore the baseline total after a shock.

---

## Guide to the appendices

Sections 1–5 describe the baseline portfolio and its checks. Use the appendices to trace the evidence, reproduce a calculation or find a test case. Worked examples and sensitivity cases use their own inputs. Only settings explicitly adopted in the main text apply to the baseline.

| Appendix | Main sections | What it explains |
| --- | --- | --- |
| [A. Revenue](#appendix-a-revenue-distributions) | §2.1 | Revenue bands, fitted parameters and how to sample each segment |
| [B. Borrower mix and scale](#appendix-b-borrower-mix-and-portfolio-size) | §§1–3 | The 800/200 split and the USD 10 billion EAD target |
| [C. Commitment size](#appendix-c-commitment-size-and-dispersion) | §2.2 | Revenue elasticity, borrower variation and the limits of the public comparisons |
| [D. Exposure limits](#appendix-d-evidence-and-calculations-for-exposure-limits) | §§3–4 | The USD 75 million limit and an illustrative common conversion fraction |
| [E. Test cases](#appendix-e-reference-cases-for-future-tests) | §5 | Hand calculations and boundary cases for future tests |
| [F. Facilities and concentration](#appendix-f-facility-design-and-concentration-checks) | §§2.3, 4.2 | Product combinations, splits and name concentration |
| [G. Utilization and CCFs](#appendix-g-utilization-and-credit-conversion) | §§2.4–2.5, 3 | Balances and limit frequency using the baseline facility terms |
| [H. Sectors](#appendix-h-sector-design-and-checks) | §§2.6, 4.3 | Industry coverage, balanced counts and variation in sector EAD |
| [I. Ratings and PD](#appendix-i-ratings-and-default-probabilities) | §§2.7, 4.4 | Historical default rates, illustrative grade counts and sensitivity to the B share |
| [J. Recovery and expected loss](#appendix-j-recovery-and-expected-loss) | §§2.8, 4.5 | Seniority, the 25% LGD benchmark, loss by grade and separate LGD and rating sensitivities |
| [K. Facility maturity](#appendix-k-facility-maturity-and-model-boundaries) | §§2.9, 4.6 | Product weights, the one-year screen, maturity profiles and the distinction from M13 effective maturity |

[Sources and references](#references) · [Committed revision history](#committed-revision-history)

## Appendix A. Revenue distributions

### A.1 Conditional distributions and sampling

Let $X$ have continuous cumulative distribution function (CDF) $F$ and density $f$. Keep only values between $a$ and $b$, with $a<b$. The probability retained is $D=F(b)-F(a)>0$. For $a\le r\le b$, the conditional CDF follows directly from conditional probability [3].

$$
G(r)=P(X\le r\mid a<X\le b)
=\frac{P(a<X\le r)}{P(a<X\le b)}
=\frac{F(r)-F(a)}{D}.
$$

Differentiation gives the density $g(r)=f(r)/D$ inside the interval. Its integral is one because the original density integrates to $D$ on that interval. Outside the interval the density is zero. The CDF is zero below $a$ and one above $b$. Endpoint inclusion has zero probability effect for a continuous law. The boundary rule in §2.1 still applies to recorded values.

Solving $G(r)=p$ gives the conditional quantile for $0<p<1$.

$$
Q(p)=F^{-1}\!\left(F(a)+pD\right).
$$

This maps a percentile in the selected segment back to a percentile in the original distribution. To sample from the distribution, draw $U$ uniformly on the open unit interval and use $Q(U)$. Clipping would pile all out-of-range observations at the two boundaries.

### A.2 Middle market

#### A.2.1 Why a lognormal distribution?

Benson and Onishi [1, Table 1] report sales for 77,070 outstanding C&I loans in 2018 Q4. The average borrower sales figure exceeds the median, and the upper quartile is more than four times the lower quartile. A uniform distribution from 10 to 250 would put the median at 130. A log-uniform alternative puts it at 50 but implies a 90th percentile of 181.19. The truncated lognormal distribution fits the reported central and upper quantiles more closely.

The source counts loans. Borrowers with several loans can receive more weight. Applying its distribution to distinct borrowers is a modeling assumption. No adjustment to current-year prices or to a specific bank's customer mix has been made.

#### A.2.2 Distribution and worked example

Assume $\ln X=\mu+\sigma Z$, where $Z$ is standard normal [4]. Write $\Phi$ for its CDF, $\phi$ for its density and $z_r=(\ln r-\mu)/\sigma$. Taking logs preserves order, so $F(r)=P(Z\le z_r)=\Phi(z_r)$. The chain rule contributes $dz_r/dr=1/(r\sigma)$.

Within this appendix, $z_a$ and $z_b$ are the standardized log bounds. With $D=\Phi(z_b)-\Phi(z_a)$, the conditional density and quantile are

$$
g(r)=\frac{\phi(z_r)}{r\sigma D},
\qquad
Q(p)=\exp\!\left(\mu+\sigma\Phi^{-1}\!\left[\Phi(z_a)+pD\right]\right).
$$

For $a=10$, $b=250$, $e^\mu=45$ and $\sigma=1.75$, the parent CDF is 0.19504 at 10, 0.52400 at 50 and 0.83643 at 250. The retained probability is 0.64139. Within the segment, the probability of sales at or below USD 50 million is approximately $0.32896/0.64139=51.29\%$.

The parent median is 45. After truncation the midpoint of the retained CDF interval is $(0.19504+0.83643)/2\approx0.51573$. The corresponding parent quantile is 48.22. The median rises because the lower bound removes more probability than the upper bound. The parameter $\sigma$ measures dispersion of log revenue before truncation.

#### A.2.3 Parameter selection and analytical checks

Use the five published quantiles $q_p$ as approximate targets. Compare candidate quantiles in log units so that similar proportional errors carry similar weight across the range.

$$
J(m,\sigma)=\sum_{p\in\{0.10,0.25,0.50,0.75,0.90\}}
\left[\ln\!\left(\frac{Q(p)}{q_p}\right)\right]^2,\qquad m=e^\mu.
$$

A grid with $m$ from 30 to 50 in steps of 0.25 and $\sigma$ from 1.60 to 3.50 in steps of 0.025 gave the smallest score at $(44.75,1.75)$. Rounding $m$ to 45 changes the conditional median by less than USD 0.10 million. The rounded parameters approximate the published grouped statistics.

| Statistic | Published loan-level sales [1] | Baseline distribution |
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
\frac{\Phi(z_b-k\sigma)-\Phi(z_a-k\sigma)}{D}.
$$

The mean is $M_1$ and the standard deviation is $\sqrt{M_2-M_1^2}$.

### A.3 Large corporates

#### A.3.1 Why a Pareto tail?

The large-corporate segment needs a model for how quickly the number of firms falls as revenue rises. A Pareto tail expresses this in multiples of revenue. Axtell [5, Figure 2] reports a power-law pattern in historical U.S. firm receipts. The paper motivates the family. The shape used here comes from a separate calculation with IRS data.

For the parent Pareto law, assume that raising a threshold by a factor $c\ge1$ multiplies the probability of exceeding it by $c^{-\kappa}$. At the lower bound $a$, the exceedance probability is one. Setting $c=r/a$ gives [6, equations 1–2]

$$
P(X>r)=(a/r)^\kappa,\qquad
F(r)=1-(a/r)^\kappa,\qquad r\ge a,\quad \kappa>0.
$$

The symbol $\kappa$ denotes the tail shape. The parent specification reserves $\alpha$ for risk confidence. With $F(a)=0$ and $D=1-(a/b)^\kappa$, applying Appendix A.1 yields

$$
G(r)=\frac{1-(a/r)^\kappa}{D},
\qquad
g(r)=\frac{\kappa a^\kappa}{D r^{\kappa+1}},
\qquad
Q(p)=a(1-pD)^{-1/\kappa}.
$$

In the parent law, doubling a threshold multiplies the remaining share by $2^{-0.85}\approx0.555$. Truncation changes this ratio near the upper bound. At $\kappa=0.85$, the unbounded mean would involve the divergent integral of $r^{-0.85}$ from $a$ to infinity. A finite upper limit ensures finite moments and defines the bank's assumed coverage of very large firms.

#### A.3.2 Selecting the shape from IRS return counts

Use the share of returns in the USD 1 billion and above band among the three largest receipts bands in IRS Table 3.1 [2]. Pooling tax years 2021–2023 reduces reliance on any single year's mix. These years document the source of the assumption. The generator needs only the two bounds and the shape to draw large-corporate revenue for a single snapshot.

| Tax year | 250 to below 500 | 500 to below 1,000 | 1,000 and above | Total ≥250 | Share ≥1,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2021 | 4,594 | 2,322 | 2,963 | 9,879 | 29.99% |
| 2022 | 5,156 | 2,799 | 3,454 | 11,409 | 30.27% |
| 2023 | 5,278 | 2,853 | 3,638 | 11,769 | 30.91% |
| **Pooled** | **15,028** | **7,974** | **10,055** | **33,057** | **30.42%** |

Band limits are in nominal USD millions. Counts are IRS estimates. Sum the counts across years before taking the ratio, so each year's weight reflects its number of eligible returns. A corporation may appear in multiple years.

Fix $a=250$ and $b=100{,}000$ for the hypothetical bank. Match the bounded model's probability of reaching USD 1 billion to the pooled share.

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

#### A.3.3 Why a USD 100 billion ceiling?

The ceiling allows the bank to serve borrowers with revenue above USD 50 billion while excluding firms above USD 100 billion. For example, Broadcom reported FY2025 consolidated net revenue of USD 63.887 billion and a USD 7.5 billion revolving facility with no borrowings outstanding at year-end [7]. This illustrates why the project models revenue, commitments and drawn balances separately. The full facility amount cannot be attributed to a single lender from these figures.

The ceiling is a portfolio design choice. The open-ended IRS top band cannot identify both the ceiling and the shape. To isolate the effect of the ceiling, hold $\kappa=0.85$ fixed in the comparison below.

For $\kappa\ne1$, integrate $r g(r)$ over the retained interval to obtain the mean.

$$
E[R]=\frac{\kappa a}{\kappa-1}
\frac{1-(a/b)^{\kappa-1}}{1-(a/b)^\kappa}.
$$

At $\kappa=1$, use $a\ln(b/a)/(1-a/b)$. All amounts below are in USD millions. The bold row shows the baseline.

| Upper bound | Median | Mean | P90 | Share at or above 1,000 |
| ---: | ---: | ---: | ---: | ---: |
| 10,000 | 537.46 | 1,094.56 | 2,544.99 | 27.63% |
| 20,000 | 549.43 | 1,349.46 | 2,978.76 | 29.07% |
| 50,000 | 557.79 | 1,738.92 | 3,356.51 | 30.00% |
| **100,000** | **561.00** | **2,076.06** | **3,523.09** | **30.35%** |

Raising the ceiling from USD 50 billion to USD 100 billion increases the theoretical mean by 19.39% and the median by 0.58%. Only about 0.496% of large-corporate draws exceed USD 50 billion. A small portfolio can therefore contain no such borrower. Do not force a minimum count.

As a separate check, divide total business receipts for the three bands across 2021–2023 by 33,057. After converting thousands of USD to millions, the result is USD 2,425.25 million per return [2]. The model mean falls below this figure. The IRS population includes firms beyond the ceiling, and its reporting units differ from the project's borrowers. The comparison supports a plausibility review only.

## Appendix B. Borrower mix and portfolio size

### B.1 Evidence for the borrower mix

Among businesses reporting at least USD 10 million in receipts, about 5% reach USD 250 million in each source. The units differ, so the calculations keep the two sources separate.

| Source and unit | USD 10M to below 250M | USD 250M and above | Share at or above USD 250M |
| --- | ---: | ---: | ---: |
| Census SUSB 2022, U.S. employer firms [8] | 270,067 | 14,940 | 5.24% |
| IRS 2021–2023, pooled active corporation returns [2] | 623,613 | 33,057 | 5.03% |

Both sources include industries outside the portfolio and firms above the USD 100 billion ceiling. They put exactly USD 250 million in the upper band. Section 2.1 puts it in MM. The IRS counts can include the same corporation in several tax years. These figures describe broad populations and cannot identify the borrower mix at one bank.

Bank lending data show why the mix can differ. Among the MM loans in [1, Table 1], the 75th percentile of borrower sales was USD 100.7 million. In the pooled IRS data, only 44,583 of 623,613 returns in the lower band (7.15%) reached USD 100 million. The comparison is approximate because the periods differ and a borrower can have several loans. Bräuning, Fillat and Joaquim [9, Figure 4] also find that larger firms tend to borrow from more banks, especially through syndicated lending. A firm can therefore appear in several banks' portfolios while counting once at each bank.

The **80/20 split is an empirically informed design choice**. It gives larger firms more weight than the population comparison would suggest. The ratio of LC to MM borrowers is $(200/800)/(33{,}057/623{,}613)\approx 4.72$ times the corresponding ratio of IRS returns. This is a consequence of the chosen mix. The data do not establish a 4.72-fold difference in the probability of borrowing from this bank.

### B.2 Density at the segment boundary

The USD 250 million cutoff separates commercial segments. The calculation below asks what mix would give a smooth join if customer selection were continuous at that point. A bank can change its lending policy at the cutoff. The two distributions can be mixed with any segment weight between zero and one.

Let $q=N_{\mathrm{LC}}/N$ be the fraction of **distinct borrowers** in LC. Write $g_{\mathrm{MM}}$ and $g_{\mathrm{LC}}$ for the conditional densities from Appendix A. The revenue density for a uniformly selected borrower is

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
= \frac{\phi(z_b)}{c\sigma[\Phi(z_b)-\Phi(z_a)]}
\approx 0.00087965,\\
d_{\mathrm{LC}} &= g_{\mathrm{LC}}(c^+)
= \frac{\kappa}{c[1-(c/100{,}000)^\kappa]}
\approx 0.00342101.
\end{aligned}
$$

Here $z_a$ and $z_b$ are the standardized log bounds in Appendix A.2. Equating the **weighted** densities gives the reference share $q^\star$.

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

Of the five candidates, 80/20 gives the smallest discontinuity. Use **200 LC borrowers** for generation. The 20.45% reference share is a diagnostic. The calculation provides context for the fixed mix. Changes to the revenue laws do not automatically change the borrower counts.

### B.3 Fixed counts and exposure shares

Fixing the counts removes one source of variation across generated portfolios. Independent segment draws with probability 0.20 would give an LC count with mean 200 and standard deviation $\sqrt{1{,}000(0.20)(0.80)}\approx 12.65$. With fixed counts, revenue still varies within each segment. For example, Appendix A.3.2 implies about $200\times 0.3035=60.7$ LC borrowers with revenue of at least USD 1 billion on average. Leave that count random.

Aggregate facility EAD by obligor before calculating the segment means $\bar E_{\mathrm{MM}}$ and $\bar E_{\mathrm{LC}}$. For positive total portfolio EAD, the realized LC exposure share is

$$
w_{\mathrm{LC}}=
\frac{q\bar E_{\mathrm{LC}}}
{(1-q)\bar E_{\mathrm{MM}}+q\bar E_{\mathrm{LC}}}.
$$

For example, if mean LC EAD were four times mean MM EAD, 20% of borrowers would account for 50% of exposure. Both the multiple and the resulting exposure share are illustrative. Report the realized share alongside the borrower counts, largest obligor weights and obligor-level HHI. Leave segment EAD shares unconstrained.

### B.4 Reconciliation at the target

Retain the Project Specification §7.1 target of $\sum_i EAD_i=10{,}000{,}000{,}000$ USD for the baseline loan snapshot. Exclude the separate M10 bond portfolio. The mean per facility depends on the realized number of facilities. Neither a segment mean nor a borrower receives a fixed allocation.

If $m$ and $\ell$ denote the realized mean EADs in USD millions for MM and LC, respectively, the fixed counts imply

$$
800m+200\ell=10{,}000,\qquad \ell=50-4m.
$$

For example, means of USD 8 million and USD 18 million would put 36% of EAD in LC. Use this identity to reconcile results. It does not determine either mean on its own.

In the special case of uniform scaling with no binding limit, holding default events, PDs, LGDs and dependence fixed, multiplying all loan balances by a common positive factor multiplies default-only losses by that factor. Relative loss rates and EAD weights stay unchanged. A one-basis-point loss on the baseline is USD 1 million. Absolute facility sizes and exposure relative to revenue still need review after scaling.

### B.5 Evidence for the scale

Pinnacle Financial Partners reported USD 13.82 billion in C&I loan balances at year-end 2024, of which about USD 10.31 billion had contractual maturities beyond one year [10]. These are funded balances for a broader portfolio. They provide context for the size of the hypothetical bank's book.

For a second check, approximate exposure as $B+0.50(C-B)$, using the Federal Reserve's corporate stress-test loan equivalent draw rate as a reference [11]. This comparison uses reported aggregates. The baseline RCF assumption in §2.5 uses the same number for a separate purpose. All amounts in the table are nominal USD millions per stated unit.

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

The USD 10 billion target falls within these illustrative cases. The calculation combines different years, lenders, products and borrower definitions. Pacific Premier also serves smaller businesses, a relationship can cover multiple entities, and Flagstar's shared credits include non-C&I lending. These comparisons establish neither a confidence interval nor the facility-count distribution. Appendix G.3 revisits the scale with the baseline facility mix.

The scale check here and the elasticity comparison in Appendix C share the same loan-to-relationship conversion and several reference portfolios. Their agreement is a consistency check. The ratio $h$ does not prescribe a facility count for the synthetic bank.

## Appendix C. Commitment size and dispersion

### C.1 Conditional mean

Larger firms can use several banks and other sources of finance [9]. A single bank's commitment may therefore grow more slowly than the borrower's revenue. Use one constant elasticity across both segments to keep the mean continuous at the boundary.

Let $C_i^{\mathrm{raw}}$ denote the bank's total commitment to borrower $i$ before any limits or portfolio scaling. With $R$ in USD millions, set $R_{\mathrm{ref}}=250$ and define

$$
m_C(R)=E[C_i^{\mathrm{raw}}\mid R_i=R]
=C_{\mathrm{ref}}\left(\frac{R}{R_{\mathrm{ref}}}\right)^\beta,
\qquad \beta=0.30.
$$

Here $C_{\mathrm{ref}}>0$ is the conditional mean commitment in USD at the reference revenue. The elasticity $d\ln m_C/d\ln R=\beta$ is a scalar used only for generation. A tenfold difference in revenue implies a ratio of conditional mean commitments of $10^{0.30}\approx2.00$. Expected commitment relative to sales declines as $R^{-0.70}$. Review that ratio especially at the bottom of MM. Section 3.2 explains when the choice of dollar scale cancels out.

### C.2 Choosing the elasticity

For segment $s$, write $M_s(t)=E[R^t\mid s]$. The ratio of population mean commitments before limits and scaling is

$$
G_C(\beta)=\frac{M_{\mathrm{LC}}(\beta)}{M_{\mathrm{MM}}(\beta)}.
$$

Average the powered revenues within each segment. Raising each segment's mean revenue to the power $\beta$ would ignore dispersion within the segment. Use the formula in Appendix A.2.3 at $k=t$ for MM. Integrating $r^t g(r)$ from Appendix A.3.1 gives the LC moment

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

Solving $G_C(\beta)=c/(7.10h)$ with the Appendix B.5 reference commitments $c=20$ and $25$ gives about 0.250 and 0.325. If $h$ were 1.20 or 1.50 instead, the corresponding pairs would be 0.298–0.371 and 0.222–0.298. The project selects **0.30** as an empirically informed assumption and uses 0.25 and 0.35 for sensitivity checks. The comparisons cannot identify a bank-specific elasticity.

The sublinear relationship also reduces sensitivity to the upper tail. Raising the LC revenue ceiling from USD 50 billion to USD 100 billion increases the mean raw LC commitment by about 1.31% at $\beta=0.30$, compared with 19.39% under proportional allocation. Hold $C_{\mathrm{ref}}$ fixed for this comparison.

### C.3 Why EAD shares can differ

For a segment with positive commitments, let $u_s=\sum_{i\in s}EAD_i/\sum_{i\in s}C_i$. This ratio includes the effect of CCFs. With positive MM EAD, the following identity holds for realized segment means.

$$
\frac{\bar E_{\mathrm{LC}}}{\bar E_{\mathrm{MM}}}
=\frac{\bar C_{\mathrm{LC}}}{\bar C_{\mathrm{MM}}}
\frac{u_{\mathrm{LC}}}{u_{\mathrm{MM}}}.
$$

Use the population commitment ratio of 2.3631 as an illustration. Equal conversion ratios imply an LC EAD share near 37.14%. With $u_{\mathrm{MM}}=0.80$ and $u_{\mathrm{LC}}=0.70$, it falls to 34.08%, or approximately USD 8.24 million per MM borrower and USD 17.04 million per LC borrower at the baseline total. Observed credit line utilization varies by firm size [14, Table 7]. The example ratios are illustrative. Derive EAD from facilities under M06.

### C.4 One multiplier per obligor

A revenue-only rule would give borrowers with the same sales identical commitments. Working capital needs, collateral and the bank's role can vary even at similar sales. Sufi [15, Table IV] finds differences in the share retained by lead arrangers after controlling for firm sales and loan size. The MM commitment percentiles in [1] span USD 1.1 million at P10 to USD 17 million at P90 per loan. Chodorow-Reich et al. [14, Table 1] aggregate credit across lenders within asset bands. These sources do not estimate the residual dispersion of one bank's commitment conditional on sales.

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

Combining the raw conditional mean with the multiplier gives the following dollar representation for any chosen reference amount. Compute revenue in USD millions and commitments in USD.

$$
C_i^{\mathrm{raw}}=C_{\mathrm{ref}}
\left(\frac{R_i}{250}\right)^{0.30}
\exp(0.30X_i-0.045).
$$

These conditional moments apply **before** limits and portfolio scaling. A finite snapshot need not have a sample mean multiplier of exactly one. Do not normalize the multipliers separately by segment.

### C.5 Choosing the dispersion

The project uses two illustrative criteria. They make the implications of $\sigma_C$ explicit without claiming an empirical estimate.

**Variation within segments.** From Appendix A, compute $V_s=\operatorname{Var}(\ln R\mid s)$ by integrating the first two moments of log revenue. The resulting variances are 0.76979 for MM and 1.16090 for LC. Within a segment,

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

### C.6 A dispersion check for the facility allocation

Using the moments in Appendix C.2, the raw MM commitment has a coefficient of variation given by

$$
CV_{MM}^2=e^{\sigma_C^2}\frac{M_{MM}(2\beta)}{M_{MM}(\beta)^2}-1.
$$

At the retained settings, $CV_{MM}\approx0.4122$. A borrower mean of USD 9.82 million would therefore imply a standard deviation of about USD 4.05 million. The Federal Reserve reports a **loan-level** mean of USD 7.10 million and standard deviation of USD 12.90 million [1]. The units differ.

A conditional check illustrates the difference. Suppose the same group of borrowers averaged $h=4{,}160/3{,}009$ loans per borrower, as approximated in Appendix B.5, and the borrower mean were $7.10h$ million. Since commitments are nonnegative, $\sum_j C_{ij}^2\le C_i^2$. Summing over borrowers and dividing by the number of loans gives the following bound for the standard deviation across loans in USD millions.

$$
SD_{\mathrm{loan}}\le 7.10\sqrt{h(1+CV_{MM}^2)-1}\approx 5.58.
$$

Under these assumptions, allocating a borrower total across facilities cannot by itself reproduce the published spread. The two sources cover different lenders and populations. Appendix G.3 revisits this calculation. Recheck the final commitment and EAD distributions at both levels, including their tails, before deciding whether to change $\sigma_C$. The published standard deviation is a comparison point only.

## Appendix D. Evidence and calculations for exposure limits

### D.1 Why USD 75 million?

Basel credit risk management principles discuss aggregate limits for individual borrowers and connected groups [16]. BankUnited reported internal borrower limits of USD 75–100 million in 2017 [17]. Its 2025 filing reports USD 125–150 million by loan type, subject to additional risk-based limits [18]. These examples place the decision in context. They do not identify an appropriate limit for this bank or establish regulatory compliance.

The project chooses USD 75 million to constrain the largest names while preserving most of the pre-limit distribution. To illustrate the trade-off, use 800 MM and 200 LC borrowers, $\beta=\sigma_C=0.30$ and a **hypothetical** common $u_i=0.80$. With no cap, the amount that matches USD 10 billion of **expected** EAD is about USD 15.50 million. The resulting LC commitment P99 is about USD 73.21 million. The baseline limit lies close to this percentile.

| Candidate limit | Expected number of LC borrowers above it before capping | Probability that at least one of 200 LC borrowers exceeds it |
| --- | ---: | ---: |
| USD 50 million | 7.98 | 99.97% |
| USD 75 million | 1.81 | 83.73% |
| USD 100 million | 0.44 | 35.92% |

A limit can affect few borrowers and still change the maximum in most portfolios. These calculations hold the unconstrained scale fixed. They give a reference for the choice of limit. For each generated book, §3.2 instead solves for the realized target with the limit in place.

### D.2 How to reproduce the design calculations

Write $m(R)=A(R/250)^\beta$ and $t(L,R)=[\ln(L/m(R))+\sigma_C^2/2]/\sigma_C$ for positive $\sigma_C$ and positive dollar threshold $L$. The probability of crossing $L$ before applying a limit is $\Phi(-t(L,R))$ conditional on revenue. Average over the LC density in Appendix A to obtain $p$. The two columns in D.1 use $200p$ and $1-(1-p)^{200}$ under independent draws.

For the capped comparison, the conditional mean is

$$
E[\min(m(R)\eta,H)\mid R]
=m(R)\Phi(t(H,R)-\sigma_C)+H\Phi(-t(H,R)).
$$

Integrate this mean within each segment, multiply by its borrower count and the assumed EAD fraction, and solve for the expected portfolio target. With $H$ at USD 75 million and $u_i=0.80$, $A$ is about USD 15.54 million. The ratio $C_i/Y_i$ exceeds $g$ only when $gY_i<H$ and the unconstrained amount exceeds $gY_i$. Integrating those probabilities gives the illustrative counts below.

| Commitment relative to annual revenue | Expected number above the ratio out of 1,000 |
| --- | ---: |
| 50% | 61.19 |
| 75% | 8.58 |
| 100% | 1.00 |

The rows overlap. No ratio cap or forced count enters the calculation. A different exposure conversion fraction, commitment dispersion or borrower population changes the results. Appendix G.3 gives the updated counts using the baseline facility terms. These figures describe population calculations. Generating a finite portfolio will introduce sampling variation.

## Appendix E. Reference cases for future tests

### E.1 Balance and limit checks

- **No binding limit.** This legacy test uses its own facility shares to isolate the scaling calculation. In USD millions, split a raw commitment of 10 into a fully drawn term loan of 6 and a revolver with 1 drawn and 3 undrawn. With a revolver CCF of 0.50, EAD is 8.5. If the raw book EAD is USD 8 billion and every scaled amount stays within the limit, the common factor is 1.25. Final commitment is 12.5 and EAD is 10.625. The EAD weight is unchanged.
- **Binding limit.** Reproduce §3.3, including the facility aggregation and the HHI in §4.2. Confirm that the two borrowers below the limit retain a two-to-one commitment ratio. A change in the unit used for the common raw reference amount must leave final balances unchanged when facility terms stay fixed.
- **Capacity.** In §3.3 the maximum EAD is $75(0.80+0.50+1)=172.5$ million. A target of 172.5 is feasible. A target of 180 gives a shortfall of 7.5. Reject positive targets when all conversion fractions are zero.
- **Stress.** In §3.3 increase only the CCF of the undrawn portion of borrower 1's revolver from 0.50 to 1. Its EAD rises to 75, the total rises to 135 and its share becomes $75/135$. Keep the three commitments unchanged.

### E.2 Distribution and boundary checks

| Check | Expected behavior |
| --- | --- |
| Borrower count and revenue | Reject a 799/201 split. Accept USD 10 million and USD 250 million as MM. Accept USD 250 million plus one dollar and USD 100 billion as LC. Reject a dollar outside the combined range. |
| Conditional distributions | Check $G(a)=0$, $G(b)=1$, unit probability, monotonicity and $G(Q(p))=p$ at central and tail probabilities. Compare moments with independent integration. |
| Raw commitment | At $R=250$ the raw conditional mean equals $C_{\mathrm{ref}}$. Check $G_C(0.30)\approx2.3631$. At $\sigma_C=0$, require $\eta_i=1$. At $\sigma_C=0.30$ and $X_i=0$, require $\eta_i=e^{-0.045}$. |
| Reproducibility and sampling | Reproduce fixed inputs and seed. Across independent draws, compare the raw conditional means, quantiles, ordering probabilities and revenue bands with their analytical values. Use the rounded generation parameters. |
| Source calculations | Reproduce the pooled ratio $10{,}055/33{,}057$ and the implied $\kappa\approx0.84836$ when reviewing the fit. The generation benchmark at $\kappa=0.85$ is 30.35%. The density join in Appendix B is a separate design diagnostic. |

## Appendix F. Facility design and concentration checks

### F.1 Evidence and limitations

Pacific Premier reported 4,160 C&I loans and 3,009 relationships in 2024 Q1 [12]. The resulting 1.38 loans per relationship is a scale check. One relationship can cover multiple legal borrowers, and the bank serves a different customer mix. An average alone cannot identify three probabilities.

Greenwald, Krainer and Paul [19, Table 3.1] report credit lines at 58% of facility observations, 78% of commitments and 53% of used credit in 2012 Q3–2019 Q4. Figure 3.3 shows a higher prevalence of credit lines among larger firms. The study ranks firms by assets and uses large-bank data across reporting quarters. Its coverage, minimum reporting size and classification of mixed facilities differ from the project's revenue bands, one-year eligibility screen and one-bank snapshot. The published credit-line category provides an approximate comparison for the synthetic RCF category.

The facility mix reflects the direction of the size relationship and the difference between count and dollar shares. The ten-point shift, the three-facility probability and the fixed allocations are modeling choices. The data do not identify product combinations for individual borrowers. No adjustment to a generated portfolio should force a match to the published percentages.

### F.2 Counts and commitment shares

The product probabilities in §2.3 follow three design choices.

1. Use 1.40 as the mean number of facilities per borrower, close to the relationship comparison in F.1. For a count on $\{1,2,3\}$ with probabilities $p_1,p_2,p_3$, this gives $p_2+2p_3=0.40$. Allow a small three-facility group, $p_3=0.05$, to exercise separate contracts. Then $p_2=0.30$ and $p_1=0.65$.
2. With at most one RCF per borrower, a 58% share of facility observations would imply borrower access of about $1.40(0.58)=81.2\%$ in this design. Use round access rates of 80% for MM and 90% for LC. The 800/200 mix gives 82% overall.
3. Multiple-facility combinations already account for 35 percentage points of RCF access in each segment. That leaves 45% RCF only in MM and 55% in LC. The remaining 20% and 10% hold a TL only.

The four rows in §2.3 imply the following expected counts.

| Measure | MM | LC | Total |
| --- | ---: | ---: | ---: |
| TL-only borrowers | 160 | 20 | 180 |
| RCF-only borrowers | 360 | 110 | 470 |
| RCF + TL borrowers | 240 | 60 | 300 |
| RCF + TL + TL borrowers | 40 | 10 | 50 |
| **Distinct borrowers** | **800** | **200** | **1,000** |
| RCF facilities | 640 | 180 | 820 |
| TL facilities | 480 | 100 | 580 |
| **All facilities** | **1,120** | **280** | **1,400** |

Under this mix, 82% of borrowers have access to an RCF in expectation. The ratio of expected RCF count to expected total count is $820/1{,}400=58.57\%$. The number of borrowers with a TL is 530 in expectation. The extra 50 TL contracts come from the third facility. Under independent draws, the total count has variance $1{,}000[0.65+4(0.30)+9(0.05)-1.40^2]=340$. Its standard deviation is about 18.44 facilities.

Let $b$ be the RCF share of a mixed borrower's commitment. The expected RCF fractions within MM and LC are $0.45+0.35b$ and $0.55+0.35b$. At $b=0.80$ these equal 73% and 83%. For the pre-limit calculation, use the LC share of expected raw commitment totals $q_C=0.3714$ from Appendix C.2. Independence of product choice and raw commitment within each segment gives

$$
\frac{E[\text{RCF commitments}]}{E[\text{all commitments}]}
=(1-q_C)(0.45+0.35b)+q_C(0.55+0.35b).
$$

| RCF allocation in a mixed relationship | RCF share of expected raw commitments |
| ---: | ---: |
| 50% | 66.21% |
| 70% | 73.21% |
| **80%** | **76.71%** |
| 90% | 80.21% |

Of the candidate allocations shown, 80% gives the closest dollar share to the 78% comparison. The resulting 80/10/10 split is easy to reconcile. This is one of several ways to obtain similar aggregates. Recalculate the realized share after limiting and scaling. Report RCF shares of borrowers, facility count, commitments, drawn balances and EAD separately. Use each quantity's own portfolio total as denominator. If a denominator is zero, report the measure as undefined.

### F.3 When a facility split changes risk

Consider a USD 10 million commitment. Apply the baseline MM terms with fully drawn TLs, a 50% draw fraction on each RCF and a 50% CCF on its unused portion. The RCF contributes 0.75 of each committed dollar to EAD.

| Structure | Drawn, USD millions | Undrawn, USD millions | EAD, USD millions |
| --- | ---: | ---: | ---: |
| TL only | 10 | 0 | 10 |
| RCF only | 5 | 5 | 7.5 |
| RCF 8 + TL 2 | 6 | 4 | 8 |
| RCF 8 + TL 1 + TL 1 | 6 | 4 | 8 |

With the same terms, splitting TL 2 into two loans of 1 leaves EAD unchanged. If both loans carry the original LGD, the loss per default is also unchanged. A change in the RCF allocation changes EAD whenever the two products have different conversion fractions. Under these example terms, changing the RCF share from 50% to 80% reduces mixed-borrower EAD from 8.75 to 8.00 million at the same total commitment. Recompute the common scale when building a new baseline variant. Leave commitments fixed for a stress shock.

### F.4 A concentration benchmark for a given segment mix

Let $x$ be the **realized LC share of EAD**. At a fixed $x$, concentration is lowest when exposure is equal within each segment. Applying the sum-of-squares bound separately to the two groups gives

$$
HHI\ge H_{\min}(x)=\frac{(1-x)^2}{800}+\frac{x^2}{200}.
$$

At an illustrative $x=0.37$, the floor is 0.001180625, so the effective count cannot exceed approximately 847. This example assigns no target EAD share to LC. The difference $HHI-H_{\min}(x)$ measures within-segment variation in name weights. A material negative difference indicates an aggregation or denominator error. Compare this difference across like-for-like snapshots before attributing changes to borrower dispersion.

For the example in §3.3, splitting the term loan into two equal, otherwise identical loans keeps the three borrowers' shares at 50%, 25% and 25%. HHI must remain 0.375. Calculating HHI on individual facilities would give a spurious diversification benefit.

## Appendix G. Utilization and credit conversion

### G.1 What a single revolver preserves

A modeled borrower can have zero or one RCF at this bank. This keeps the product draw in §2.3 simple. To check the scope of this simplification, consider several lines with total commitment $C>0$, drawn amount $B$ and available undrawn amount $U$. An equivalent line for current M06 exposure has

$$
d_{\mathrm{eq}}=\frac{B}{C},\qquad
k_{\mathrm{eq}}=\frac{\sum_j CCF_j U_j}{U}\quad(U>0).
$$

Use **undrawn** amounts as the weights for the CCF. For example, undrawn amounts of 1 and 3 at CCFs of 25% and 75% give 2.5 of additional exposure. The equivalent CCF is 62.5%. A simple average would give only 2. When $U=0$, EAD equals $B$ for every finite CCF in the allowed range.

This identity preserves borrower EAD and its concentration weight. With a common fixed LGD and a shared default, it also preserves loss on default. Separate the contracts if recovery terms, maturities, draw restrictions or facility-specific shocks matter. M13 may require finer contract detail. Aggregation changes facility counts, so revisit Appendix F.2 if the generator starts combining or separately modeling multiple lines.

### G.2 Evidence for the baseline inputs

| Evidence | Implication for this design |
| --- | --- |
| Greenwald, Krainer and Paul [19, Figure 3.3c] report about 40–50% utilization below the 80th percentile of asset size and very little utilization at the largest firms. | Use a higher RCF draw fraction for MM. The study's asset percentiles do not define the revenue segments in §2.1. |
| Chodorow-Reich et al. [14, Table 7] report that 35% of observations for firms with USD 50–250 million of assets had utilization below 10% in 2019 Q4. The share was 77% above USD 5 billion of assets. | A fixed segment value misses substantial variation. The fraction below a threshold measures a different quantity from average utilization. |
| Benson and Onishi [1, Table 1] report USD 355 billion used against USD 549 billion committed for MM in 2018 Q4, about 64.7% across products. | With 73% of MM commitment in RCFs, fully funded TLs and a 50% RCF draw fraction, the comparable modeled ratio is $0.27+0.73(0.50)=63.5\%$. |
| The Federal Reserve corporate stress-test model [11, equation A7] uses a 50% loan equivalent draw rate on unfunded commitments for performing facilities. The cited approaches produced 41–55% estimates under stress. | Use the functional form as a reference and 50% as a round economic scenario input. The stress estimates do not calibrate a normal-year rate for this portfolio. |

The LC group includes many firms smaller than the largest firms in [19]. The 25% choice gives an intermediate case between little use and the 50% MM setting. Both are illustrative. Two fixed inputs preserve a size effect without estimating a utilization distribution. This approach omits unused and fully drawn RCFs within the generated baseline, reduces within-segment dispersion and creates a step at the revenue boundary. At the same USD 10 million commitment, a mixed borrower has USD 8 million of EAD in MM and USD 7 million in LC. Review that difference if an experiment depends on borrowers near USD 250 million of revenue.

### G.3 A portfolio calculation before sampling

Write $f_s$ for the expected fraction of a borrower's commitment allocated to RCFs in segment $s$. Under §2.3 that share is independent of the size score within each segment. For a fixed scale $A$, let $d_s$ be RCF utilization and $k$ its CCF. The mean drawn fraction $\bar d_s$ and EAD fraction $\bar u_s$ across product choices are

$$
\bar d_s=1-f_s(1-d_s),\qquad
\bar u_s=1-f_s(1-d_s)(1-k).
$$

| Segment | $f_s$ | RCF utilization | All-product drawn fraction | All-product EAD fraction |
| --- | ---: | ---: | ---: | ---: |
| MM | 73% | 50% | 63.50% | 81.750% |
| LC | 83% | 25% | 37.75% | 68.875% |

Use the conditional capped mean in Appendix D.2. Integrate over each segment's log revenue and solve $\sum_s N_s\bar u_s E[C_i(A)\mid s]=10{,}000$ in USD millions. The result is $A\approx16.156$ million. The table gives population amounts at this fixed scale. A generated book uses its own product choices and scores to solve §3.2. Its totals by segment will vary.

| USD millions | Commitment | Drawn | Undrawn | Baseline EAD | EAD share |
| --- | ---: | ---: | ---: | ---: | ---: |
| MM | 8,189.65 | 5,200.43 | 2,989.22 | 6,695.04 | 66.95% |
| LC | 4,798.49 | 1,811.43 | 2,987.06 | 3,304.96 | 33.05% |
| **Portfolio** | **12,988.14** | **7,011.86** | **5,976.28** | **10,000.00** | **100.00%** |

- **Capacity.** The smallest baseline EAD fraction is 0.625. Even using that fraction for all names gives $1{,}000(75)(0.625)=46{,}875$ million of capacity. Positive size scores and the continuous scaling rule allow the USD 10 billion target for every supported combination.
- **Limit and revenue checks.** The expected count at USD 75 million is about 2.15. Using the ratio calculation in Appendix D.2, approximately 70.00, 10.88 and 1.39 borrowers exceed 50%, 75% and 100% of annual revenue, respectively. These overlapping counts warrant review of the smallest MM borrowers. They impose no additional limit.
- **Facility sizes.** MM commitment per facility is about USD 7.31 million with an implied standard deviation of USD 4.92 million. For this check, divide the first moment of borrower commitments by 1.40 and the second moment times $0.65+0.30(0.8^2+0.2^2)+0.05(0.8^2+2(0.1^2))$ by 1.40. Obtain the capped second moment in D.2 by replacing its conditional mean with $m^2 e^{\sigma_C^2}\Phi(t-2\sigma_C)+H^2\Phi(-t)$, where $t=t(H,R)$. The spread remains well below the USD 12.90 million comparison in Appendix C.6.
- **Product and name concentration.** The RCF shares of commitments, drawn amounts and EAD are about 76.69%, 56.83% and 69.73%. Apply the floor in Appendix F.4 to the realized EAD mix when measuring HHI. With the 33.05% illustrative LC share the floor is about 0.001106. Actual name concentration depends on individual balances.

### G.4 CCF changes on the same snapshot

Keep balances fixed. When a common RCF CCF changes by $\Delta k$, the change in total EAD is $\Delta k\sum_{\mathrm{RCF}} U_{ij}$. A move from 50% to 75% adds about USD 1,494.07 million in G.3, giving USD 11,494.07 million. LC accounts for about 49.98% of the increase because it holds that share of unused commitments, compared with 33.05% of starting EAD. Its share of stressed EAD rises to 35.25%. This is a sensitivity illustration. M16 will define its own scenarios.

For the MM mixed borrower in Appendix F.3, the same change gives $6+0.75(4)=9$ million. At a 0% CCF, EAD equals drawn balances. At 100%, it equals commitments. Verify separately that a fully drawn RCF always gives its drawn balance and an entirely undrawn RCF gives $kC$. These boundary tests use dedicated inputs outside the baseline generator settings.

## Appendix H. Sector design and checks

### H.1 Industry evidence and scope

The U.S. Census Bureau classifies establishments by economic activity [20]. A legal borrower may operate several establishments. The Federal Reserve's corporate PD model groups obligors by their principal business [11, p. 18]. The project borrows that unit of analysis and uses its own ten-sector coverage. Each synthetic borrower receives its primary business directly in §2.6. There is no need to invent detailed establishment codes or classify the same firm again for a second loan.

The selection covers production, trade, distribution and several distinct services. It keeps wholesale and retail separate, for example, so a retail demand scenario can target retail borrowers without directly shocking all wholesalers. Its scope omits sectors such as utilities and extraction. A study of oil producers would need explicit coverage of those firms.

| U.S. bank, 31 December 2024 | Manufacturing | Wholesale trade | Denominator |
| --- | ---: | ---: | --- |
| Synovus [21, Table 7] | 5.4% | 5.2% | Reported C&I loan balances |
| PNC [22, Table 16, 2024 column] | 16% | 10% | Reported C&I loan balances |

Both disclosures include lending outside §1, including financial businesses. They show variation across banks. They cannot identify counts of distinct eligible borrowers by industry or the post-CCF EAD mix. The equal counts and the choice of the ten industries are educational assumptions. Holding the MM/LC split constant reduces incidental exposure differences between sectors. It also makes the baseline unusually diversified and limits its use for estimating real bank concentration.

### H.2 Expected variation with balanced counts

Conditional on the existing balances, every borrower has probability $p=0.10$ of joining any particular sector. The allocation samples without replacement within each segment. For $N_s$ borrowers in segment $s$, let $S_s^2$ be the sample variance of their obligor EADs with denominator $N_s-1$. Write $\mathcal E$ for all borrower balances and segment labels. The variance of a sample total with a fixed sampling fraction gives

$$
\mathbb E[W_g\mid\mathcal E]=p,\qquad
V=\operatorname{Var}(W_g\mid\mathcal E)
=\frac{p(1-p)}{E^2}\sum_{s\in\{\mathrm{MM},\mathrm{LC}\}}N_s S_s^2.
$$

The ten shares sum to one and are dependent. Summing their second moments gives $\mathbb E[HHI_{\mathrm{sector}}\mid\mathcal E]=0.10+10V$. No assumption of independent sectors is needed for this identity.

For a design approximation, use the fixed scale of Appendix G.3 and USD millions. The sector assignment does not enter the scale. Within each segment, the facility mix is independent of the capped commitment at that fixed scale, so $\mathbb E[EAD_i^2\mid s]=\mathbb E[C_i^2\mid s]\mathbb E[u_i^2\mid s]$. Use the capped second moment from Appendix G.3 and the three EAD fractions for TL only, RCF only and mixed borrowers.

| Segment | Probabilities | EAD fractions | Mean obligor EAD | Standard deviation |
| --- | --- | --- | ---: | ---: |
| MM | 0.20, 0.45, 0.35 | 1, 0.75, 0.80 | 8.369 | 3.603 |
| LC | 0.10, 0.55, 0.35 | 1, 0.625, 0.70 | 16.525 | 8.819 |

Using these population variances in place of $S_s^2$ and $E=10{,}000$ gives about USD 48.3 million of standard deviation around USD 1 billion per sector. This corresponds to a standard deviation of **0.48 percentage points** around a 10% share and an approximate mean sector HHI of **0.10023**. The standard deviation describes one preselected sector across assignments. The largest of ten sectors requires a separate comparison. Use realized sample variances to check a fixed portfolio.

### H.3 Checks and downstream use

- **Hand calculation.** Start with ten sectors of USD 1 billion each. Swap the sector labels of two MM borrowers with EADs of USD 5 million and USD 25 million in different sectors. The affected weights become 10.2% and 9.8%. HHI rises from 0.100000 to 0.100008. Name HHI, all balances, borrower counts and the USD 75 million commitment check remain unchanged. This is a controlled example only.
- **Model comparisons.** At fixed borrower inputs, changing the labels alone leaves M07 and a sector-blind M08 unchanged. M09 and a multi-sector M11 can use these labels to assign factor exposures. Specify loadings, factor correlations and any alternative grouping in the model documents. E02 keeps the original assignments for all engines.
- **Concentration and stress.** Use the same borrower mapping for M15 and M16. For E10, generate a separate variant with unequal sector weights while holding borrower-level EAD, PD and LGD fixed where feasible. Vary factor loadings separately to isolate the source of a change in losses. For an E11 sector shock, retain membership and calculate stressed shares using the actual stressed total.

## Appendix I. Ratings and default probabilities

### I.1 Rating scale and default event

**Historical input.** Use the U.S. panel of Table 25 in S&P Global Ratings' 2024 study [23], column Y1. The study tracks issuer cohorts over 1981–2024 and weights experience by issuer counts. Read the four broad categories at the start of the horizon and divide the percentages by 100. For example, BB maps to $0.67/100=0.0067$. Keep the source vintage and region together in the rating set. These historical frequencies provide a physical benchmark. They do not forecast a particular year's defaults.

**Scope of the proxy.** The source includes financial and nonfinancial issuers. Its U.S. regional definition also groups Bermuda and the Cayman Islands with the United States. This differs from the domestic, nonfinancial borrowers in §1, many of whom may lack public ratings. The synthetic labels are project assignments. The external data cannot establish how well they predict defaults among this bank's customers.

**Default definition.** For the historical comparison, use the study's issuer event. It includes D, selective default (SD) and the historical R category for regulatory intervention. The study also covers distressed exchanges. It dates default at the earliest qualifying rating action, missed payment, distressed exchange announcement or bankruptcy filing under its rules. A withdrawal alone does not constitute a default. The study continues to track subsequent defaults for issuers already in a cohort.

The loan model simplifies selective default by applying the same event to all facilities. A real selective default can leave other obligations current. This simplification matters for M05 severity and for comparisons with loan-specific or regulatory definitions.

**Design boundary.** Two grades on each side of the investment-grade boundary retain material differences in PD without requiring a full migration scale. The reference book omits the strongest grades and the distressed tail. A performing firm can still have a rating below B. Introduce such borrowers in an explicitly specified variant if needed. Unsupported or missing grades must fail the baseline lookup.

Record a distinct rating set and calibration ID for this source, scale, event, one-year horizon and physical measure. The study was published on 27 March 2025. For an earlier as-of exercise, choose a source available on that date or label the calculation as retrospective. The revenue reference years are separate from the PD observation window.

### I.2 Choosing the grade mix

Greenwald, Krainer and Paul [19, Figure E.1b] show a tendency toward stronger bank ratings among the largest firms. The figure sorts firms by assets and weights ratings by used credit. It does not identify grade probabilities for our revenue bands. Grades A and BBB together account for 30% of MM borrowers and 60% of LC borrowers. This choice leaves BB as the most common MM grade and BBB as the most common LC grade. No additional revenue or sector multiplier enters M01.

For a separate comparison, Darst and Zhang [24, Table 1] report U.S. private nonfinancial firm borrowing in 2022 Q2. Remove the unrated amounts from both denominators for this comparison only. Investment-grade commitments equal $(91.48+330.95)/(1{,}019.12-111.11)$ and investment-grade drawn balances equal $(34.62+139.48)/(492.73-40.59)$, in USD billions.

| Investment-grade share | Public comparison | Baseline book |
| --- | ---: | ---: |
| Rated commitments | 46.27% | 41.08% |
| Rated drawn balances | 38.51% | 37.75% |
| Distinct borrowers | Unavailable from that table | 36.00% |

For any balance measure with MM and LC totals $X_M$ and $X_L$, the expected investment-grade share over random assignments is $(0.30X_M+0.60X_L)/(X_M+X_L)$. The table uses the illustrative balances from [Appendix G.3](#g3-a-portfolio-calculation-before-sampling). The public categories extend above A and below B, and the public sample covers a different population. The gap is larger for commitments than for drawn balances. Do not infer exact borrower counts from either comparison or tune a seed to narrow the gap.

### I.3 Portfolio checks and sensitivity

**Count check.** Multiply each fixed grade count by its decimal PD. Only the counts and mapped probabilities enter this calculation.

| Grade | Borrowers | Expected defaults in one year |
| --- | ---: | ---: |
| A | 80 | 0.048 |
| BBB | 280 | 0.504 |
| BB | 420 | 2.814 |
| B | 220 | 6.952 |
| **Total** | **1,000** | **10.318** |

MM contributes 9.116 and LC contributes 1.202 expected defaults. Their borrower-weighted PDs are 1.1395% and 0.6010%. In M07 the independent default count has standard deviation $\sqrt{\sum_i p_i(1-p_i)}\approx3.175$. Dependence in M08 and M09 can change dispersion while preserving the expected count if marginal PDs remain fixed.

**Exposure check.** Under uniform grade assignment within each segment, the expected EAD-weighted PD conditional on segment balances is the EAD-weighted mean of those two segment PDs. Substituting the design amounts from G.3 in USD millions gives

$$
\frac{6{,}695.04(0.011395)+3{,}304.96(0.006010)}{10{,}000}
\approx 0.9615\%.
$$

LC carries about 33% of EAD and only 20% of borrowers. Its lower mean PD pulls down the exposure-weighted measure. The calculation implies about USD 96.15 million of exposure to defaulting borrowers in expectation before recoveries. Section 4.5 uses the facility-level identity $EL=\sum_i p_i\sum_j EAD_{ij}LGD_{ij}$. Use each borrower's actual assignment for a generated book.

**Sensitivity to B.** The B grade accounts for 22% of names and about 67.38% of expected defaults. In an illustrative alternative, transfer five percentage points of each segment from B to BB, or 40 MM and 10 LC names. Keep their facilities fixed. Expected defaults fall by $50(0.0316-0.0067)=1.245$ to **9.073**. The exact change in exposure-weighted PD depends on the selected names. The example creates no additional baseline rule.

### I.4 Model and verification boundaries

- **M01 and M07.** Verify a unique mapping for every supported grade and a single selected candidate per borrower. Reject missing or duplicate mappings, inconsistent candidates and incompatible horizons, measures or events. Leave the existing two-facility test case at its own 2% PD.
- **M02–M04.** Keep alternative PD candidates separate. A prediction of a synthetic grade assignment cannot validate a real-world PD estimator.
- **M10 and M11.** M10 needs its own transition universe and withdrawal policy. Reconcile the default column only for matching definitions and calibration bases. M11 must specify how the Bernoulli probability relates to its Poisson intensity.
- **M13 and M16.** Apply any regulatory floor in the regulatory calculation. Keep the original economic mapping for baseline comparisons. Apply stress to derived inputs, avoiding a second shock through a grade change that represents the same deterioration.

## Appendix J. Recovery and expected loss

### J.1 Recovery evidence and scope

Global Credit Data [25] reports nominal recoveries for resolved corporate defaults. The denominator is the balance outstanding at default. The overall sample of 186,364 facilities and the North American subset of 59,587 facilities each show 75% recovery. The table separates the regional comparison from the collateral and seniority breakdown across all regions.

| Group in [25] | Observed recovery | Implied nominal loss fraction |
| --- | ---: | ---: |
| North America, all covered categories | 75% | 25% |
| All regions, secured | 76% | 24% |
| All regions, senior unsecured | 74% | 26% |
| All regions, subordinated unsecured | 60% | 40% |

The historical recovery rate informs the baseline LGD assumption. Choosing $1-0.75=0.25$ for every synthetic facility is an educational assumption. The regional pool covers a broader set of borrowers and contracts. Its observed recoveries do not establish an EAD-weighted LGD for U.S. C&I exposures, and our EAD uses a CCF to approximate the balance at default. The one-year horizon applies to the default event. Recovery can take longer than one year.

**What the average hides.** In [25], primary and secondary collateral groups show recoveries of 82% and 72%. These are collateral categories, separate from first- and second-lien ranking. Differences across observed groups can reflect borrower and contract selection. The Federal Reserve corporate LGD model [11, equations A5–A6] uses collateral, lien position, revolving status and credit spreads. Its recoveries are discounted to the default date. A stressed, discounted loss rate would require separate assumptions.

Chodorow-Reich et al. [14, Table 6] report unsecured shares of 9.2% and 32% for non-demand credit lines to firms with USD 50–250 million and USD 1–5 billion in assets, respectively. The corresponding term-loan shares are 2.6% and 26%. Those asset bands and product samples differ from the revenue segments and horizon screen here. Assigning collateral from a product label would obscure these differences. The baseline leaves the split open and cannot quantify the value of additional collateral.

### J.2 Loss calculation and verification

**One borrower.** Use the MM mixed borrower in [Appendix F.3](#f3-when-a-facility-split-changes-risk) and assign grade BB. In USD millions, the RCF contributes $4+0.50(4)=6$ of EAD and the fully drawn TL contributes 2. Their losses on default are 1.5 and 0.5. M07 therefore produces either zero loss or USD 2 million for this borrower. The one-year EL is $0.0067(2{,}000{,}000)=13{,}400$ USD. Splitting the TL into two identical loans of 1 preserves this result.

**Keep a heterogeneous test.** Because a common LGD can hide an aggregation error, retain the Data Dictionary's independent example. The two EADs of USD 100,000 and USD 55,000 carry LGDs of 40% and 60%. Together they give an event loss of USD 73,000 and EL of USD 1,460 at a 2% PD. A routine that always applies 25% would fail this case.

**Portfolio benchmark.** Use the segment EADs from [G.3](#g3-a-portfolio-calculation-before-sampling) and the segment mean PDs from [I.3](#i3-portfolio-checks-and-sensitivity). The amounts below average over random assignments within each segment at these illustrative balances.

| Segment | EAD (USD millions) | Mean PD | Expected defaulted EAD (USD millions) | EL at 25% (USD millions) |
| --- | ---: | ---: | ---: | ---: |
| MM | 6,695.04 | 1.1395% | 76.290 | 19.072 |
| LC | 3,304.96 | 0.6010% | 19.863 | 4.966 |
| **Total** | **10,000.00** | **0.9615% EAD-weighted** | **96.153** | **24.038** |

The count-weighted PD of 1.0318% answers a different question. For the table, multiply the unrounded expected defaulted EAD by 0.25. Reconcile totals before rounding. Each basis point on USD 10 billion equals USD 1 million.

| Grade | Share of borrowers | EL (USD millions) | Share of EL |
| --- | ---: | ---: | ---: |
| A | 8% | 0.149 | 0.62% |
| BBB | 28% | 1.348 | 5.61% |
| BB | 42% | 6.707 | 27.90% |
| B | 22% | 15.834 | 65.87% |

For grade $r$, multiply its PD by $0.25\sum_s E_s n_{sr}/N_s$, where $E_s$ is segment EAD and $n_{sr}$ is the segment's count in that grade. The B share of expected defaults is 67.38%. Its share of EL is lower because loan sizes differ across segments.

### J.3 Sensitivity and model use

Vary one input at a time and keep exposure balances fixed. Values are design calculations in USD millions.

| Comparison | Lower case | Reference | Higher case |
| --- | ---: | ---: | ---: |
| Common LGD, with the §2.7 mix | 20% | 25% | 30% |
| One-year EL | 19.23 | 24.04 | 28.85 |
| B share, with 25% LGD | 17% | 22% | 27% |
| One-year EL | 20.93 | 24.04 | 27.15 |

The rating comparison transfers five percentage points between BB and B in each segment, holding the other grades fixed. These are means over assignments. An actual change depends on which borrowers move.

**Value of a more detailed split.** If an alternative used only 24% and 26% LGD from the two broad categories in J.1, every allocation would put EL between USD 23.08 million and USD 25.00 million at the same USD 96.153 million of expected defaulted EAD. The bound follows by multiplying that exposure by each rate. It applies only to that two-rate comparison. More granular collateral classes or a change in recovery timing could produce a wider range.

- **M05 and E05–E06.** Use 25% as the default-conditioned mean in a matched stochastic comparison. Under dependence, check severity among defaults. An unconditional mean of 25% alone cannot guarantee equal EL.
- **M07–M09 and M14.** With fixed marginal PDs, EADs and LGDs, changing default dependence preserves EL. Compare loss dispersion and tail measures separately. A uniform change in LGD scales every default-only loss on unchanged paths.
- **M10, M13 and M16.** Specify bond recovery, regulatory LGD and stress assumptions separately. If a stress changes only LGD, keep EAD fixed. When a scenario also changes CCF, recompute EAD without restoring the baseline total.

## Appendix K. Facility maturity and model boundaries

### K.1 Remaining term evidence

Chodorow-Reich et al. [14, Table 5] report remaining terms on 31 December 2019. Table 3 in the same paper covers terms at origination or renewal. Use Table 5 for the snapshot. The data include exposures outside this book, such as owner-occupied commercial real estate loans. Firms are grouped by assets, while the project uses revenue.

**Eligibility.** Use the columns for 2021, 2022–24 and later maturities. These correspond to more than one through two years, more than two through five years, and more than five years. The source groups the exact one-year boundary with shorter maturities in the second half of 2020. Exclude that entire column and all earlier and demand categories from the reference calculation. The project still accepts an exact one-year contractual term. The three-point generator places no mass at that boundary.

**Pooling.** Within each product $p$, multiply each published asset-size row's observation count $n_{ps}$ by its reported fraction $f_{psb}$ for band $b$. Sum across the five size rows and divide by the sum across all three eligible bands $\mathcal B$.

$$
q_{pb}=
\frac{\sum_s n_{ps} f_{psb}}
{\sum_{c\in\mathcal B}\sum_s n_{ps}f_{psc}}.
$$

| Product and Table 5 panel | All observations | Over 1 to 2 years | Over 2 to 5 years | Over 5 years |
| --- | ---: | ---: | ---: | ---: |
| RCF, Panel A | 74,275 | 25.56% | 71.87% | 2.56% |
| TL, Panel B | 41,689 | 9.56% | 51.01% | 39.43% |

The counts cover all terms. The percentages use only the retained bands and are approximate because the paper rounds the source fractions. For §2.9, round the middle and long shares to whole percentages and assign the balance to the short band. Do not apply these conditional probabilities to a book that includes demand or shorter facilities.

**Design choices.** The source supports a larger long-term share for TLs. Pooling removes size-specific maturity differences, particularly the shorter lines of smaller firms. The representative values compress the distribution into three points. The data cannot identify the mean of the open upper band. Home BancShares describes commercial loan terms generally ranging from one to seven years [27]. This provides scale context only. The 7.0-year choice represents all eligible maturities above five years, including those longer than seven. It is unsuitable for estimating a detailed refinancing schedule.

### K.2 Portfolio maturity checks

The probabilities in §2.9 imply mean remaining terms of $1.5(0.25)+3.5(0.72)+7(0.03)=3.105$ years for an RCF and $1.5(0.10)+3.5(0.51)+7(0.39)=4.665$ years for a TL.

For a given measure, let $x$ be the RCF share of that measure and $P_{pb}$ the probabilities in §2.9. The expected band share for fixed positions is $xP_{\mathrm{RCF},b}+(1-x)P_{\mathrm{TL},b}$. Apply the same weighting to the two product means. The table uses the expected counts in [F.2](#f2-counts-and-commitment-shares) and the design balances in [G.3](#g3-a-portfolio-calculation-before-sampling).

| Weighting basis | RCF share | 1 to 2 years | Over 2 to 5 years | Over 5 years | Mean years |
| --- | ---: | ---: | ---: | ---: | ---: |
| Facility count | 58.57% | 18.79% | 63.30% | 17.91% | 3.75 |
| Drawn balance | 56.83% | 18.52% | 62.93% | 18.54% | 3.78 |
| EAD | 69.73% | 20.46% | 65.64% | 13.90% | 3.58 |

The ratios use design totals. Sample frequencies and balances will vary. Displayed percentages may differ from 100% in total due to rounding. At USD 10 billion of EAD the bands account for approximately USD 2,046 million, USD 6,564 million and USD 1,390 million. An RCF adds converted undrawn amounts to EAD. A fully funded TL has no unused portion. This gives the shorter RCF profile more weight in EAD than in drawn balances.

**External check.** Regions Financial [26, Table 9] reports USD 32,630 million, USD 6,938 million and USD 1,099 million of C&I loan balances due after one through five years, after five through fifteen years and after fifteen years, respectively. Among balances due after one year, $(6{,}938+1{,}099)/(32{,}630+6{,}938+1{,}099)=19.76\%$ mature after five years. Compare this with the **18.54% drawn-balance** result. Bank mix, reporting date and eligibility differ. This check cannot validate the selected values within each band.

### K.3 Boundary cases and model use

- **Contract and generator.** The common contract requires a finite remaining term in years at least as long as the risk horizon. With a one-year horizon, reject 0.99 and accept 1.00 and 1.01 before rounding. The baseline generator must assign 1.5, 3.5 or 7.0 years. Never extend an ineligible term to satisfy the minimum.
- **Same exposure, different term.** Use the two-facility BB borrower in [J.2](#j2-loss-calculation-and-verification). Assign 1.5 years to its USD 6 million RCF EAD and 7 years to its USD 2 million TL EAD. The weighted term is 2.875 years. Changing only the RCF term to 3.5 years raises it to 4.375 years. In both cases EAD is USD 8 million, loss on default is USD 2 million and one-year EL is USD 13,400.
- **Default-only comparisons.** With the same eligible exposures, marginal PDs, LGDs and default draws, a change in term alone leaves M07–M09 path losses unchanged. The baseline ignores interim amortization, early repayment, rollover and discounting. A runoff or refinancing experiment would require additional cash-flow assumptions. M04 term structures and M10 bond maturities follow their own specifications.
- **M13.** Preserve the remaining contractual term in the snapshot. Determine IRB effective maturity $M$ in the regulatory specification using the applicable approach [28, CRE32.44–32.50]. Where facility-specific measurement applies, a scheduled instrument can require contractual cash flows, while a revolver uses the maximum contractual termination date. A term in years alone does not supply a TL cash-flow schedule. Keep any regulatory floor or cap out of the common snapshot.

## Committed revision history

| Version | Date | Scope |
| --- | --- | --- |
| 0.1.0 | 2026-12-19 | Borrower segments, revenue distributions and evidence for the parameters. |
| 0.2.0 | 2026-12-22 | Fixed borrower counts, baseline loan EAD, revenue elasticity, borrower variation and reconciliation checks. |
| 0.3.0 | 2026-12-23 | Added borrower commitment limits, EAD scaling with caps, facility terms, sector and rating allocations, PD and LGD assumptions, and concentration diagnostics. |

## References

1. Benson, D., and K. Onishi (2020). [Are There Competitive Concerns in “Middle Market” Lending?](https://www.federalreserve.gov/econres/notes/feds-notes/are-there-competitive-concerns-in-middle-market-lending-20200810.html) *FEDS Notes*, Board of Governors of the Federal Reserve System, August 10. DOI 10.17016/2380-7172.2618. Table 1 reports borrower sales, commitments and utilization by loan in 2018 Q4. The lognormal fit in Appendix A.2 is a project calculation.
2. Internal Revenue Service, Statistics of Income. [Corporation Income Tax Returns, Complete Report (Publication 16)](https://www.irs.gov/statistics/soi-tax-stats-corporation-income-tax-returns-complete-report-publication-16). Table 3.1, columns 9–14, rows “Number of returns” and “Business receipts”, and footnote 1. Source files for [2021 (XLSX)](https://www.irs.gov/pub/irs-soi/21co31ccr.xlsx), [2022 (XLSX)](https://www.irs.gov/pub/irs-soi/22co31ccr.xlsx) and [2023 (XLSX)](https://www.irs.gov/pub/irs-soi/23co31ccr.xlsx). In each workbook, use `J7:L7` and `M7:O7` for the two groups in Appendix B.1, and `M7:O7` and `M10:O10` for the counts and business receipts (USD thousands) in Appendix A.3.
3. Stan Development Team. [Stan Reference Manual 2.21, §7.4, Sampling Statements](https://mc-stan.org/docs/2_21/reference-manual/sampling-statements-section.html). The continuous truncation formula gives the normalizing constant as the difference between the CDF values at the two bounds.
4. NIST/SEMATECH. [e-Handbook of Statistical Methods, §1.3.6.6.9, Lognormal Distribution](https://itl.nist.gov/div898/handbook/eda/section3/eda3669.htm). Lognormal density, quantiles, moments and coefficient of variation.
5. Axtell, R. L. (2001). [Zipf Distribution of U.S. Firm Sizes](https://doi.org/10.1126/science.1062081). *Science*, 293(5536), 1818–1820. [Figure 2, p. 1819](https://css1.gmu.edu/~axtell/Rob/Research/Pages/Firms_files/Science-2001-Axtell-1818-20.pdf#page=3) shows the upper tail of U.S. firm receipts in 1997 and motivates the choice of distribution family.
6. Aban, I. B., M. M. Meerschaert, and A. K. Panorska (2006). [Parameter Estimation for the Truncated Pareto Distribution](https://doi.org/10.1198/016214505000000411). *Journal of the American Statistical Association*, 101(473), 270–277. [Section 2, p. 271, equations (1) and (2)](https://www.stt.msu.edu/~mcubed/tpareto.pdf#page=2) gives the survival functions for the Pareto and upper-truncated Pareto distributions.
7. Broadcom Inc. [Form 10-K for the fiscal year ended November 2, 2025](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm). Part II, Item 8, Consolidated Statements of Operations and Note 10, Borrowings. Illustrative example for the revenue range in Appendix A.3.3.
8. U.S. Census Bureau. [2022 Statistics of U.S. Businesses, Annual Data Tables by Establishment Industry](https://www.census.gov/data/tables/2022/econ/susb/2022-susb-annual.html). Use the U.S. total rows and the Firms column in the two enterprise receipts tables. Sum `D12:D20` from the [six-digit NAICS table](https://www2.census.gov/programs-surveys/susb/tables/2022/us_6digitnaics_rcptsize_2022.xlsx) and add `D6` from the [large receipts table](https://www2.census.gov/programs-surveys/susb/tables/2022/us_naicssector_large_rcptsize_2022.xlsx) for the lower band. Sum `D7:D10` from the latter for the upper band. The USD 100 million and above subtotal in `D21` of the first table equals the sum of `D6:D10` in the second.
9. Bräuning, F., J. Fillat, and G. Joaquim (2021). [Corporate Finance and the Transmission of Shocks to the Real Economy](https://www.bostonfed.org/-/media/Documents/Workingpapers/PDF/2021/wp2118.pdf#page=10). Federal Reserve Bank of Boston, Working Paper 21-18, Figures 2 and 4. The 2019 comparison covers observed relationships with Y-14 banks and may undercount relationships outside the sample.
10. Pinnacle Financial Partners (2024). [Annual Report](https://www.sec.gov/Archives/edgar/data/1115055/000111505525000065/lpnfp2024_ars.pdf#page=76). C&I loan balances and contractual maturity distribution at December 31, 2024. Figures in the filing are in USD thousands.
11. Board of Governors of the Federal Reserve System (2026). [Supervisory Stress Test Model Documentation, Fall 2026, Credit Risk Models](https://www.federalreserve.gov/supervisionreg/files/fall-2026-credit-risk-models-description.pdf#page=29). [Corporate PD model, p. 18](https://www.federalreserve.gov/supervisionreg/files/fall-2026-credit-risk-models-description.pdf#page=18) for the primary activity of the obligor. [Corporate LGD model, pp. 23–26](https://www.federalreserve.gov/supervisionreg/files/fall-2026-credit-risk-models-description.pdf#page=23), equations A5–A6 and Tables A6–A7. Corporate EAD, equation A7 and the discussion of the loan equivalent draw rate. See Appendix G.2 for the distinction between the stress-test estimate and the baseline portfolio input.
12. Pacific Premier Bancorp (2024). [First-quarter investor presentation](https://www.sec.gov/Archives/edgar/data/1028918/000102891824000079/exhibit9921q24ipvdist423.htm), slide 28. C&I loans and relationships at March 31, 2024. The reported portfolio excludes SBA and franchise loans.
13. Flagstar Bancorp. Shared national credits (SNCs), average unpaid principal balances and commitments. [2020 Q2, slide 26](https://www.sec.gov/Archives/edgar/data/1033012/000103301220000080/fbcinvestorpresentationu.htm), [2021 Q2, slide 29](https://www.sec.gov/Archives/edgar/data/1033012/000103301221000083/fbc_2q21xearningsxpresen.htm) and [2022 Q2, slide 28](https://www.sec.gov/Archives/edgar/data/1033012/000103301222000074/fbc-2q22earningspresenta.htm). Use the SNC borrower figures separately from the per-loan leveraged lending figures on those slides.
14. Chodorow-Reich, G., O. Darmouni, S. Luck, and M. Plosser (2022). [Bank liquidity provision across the firm size distribution](https://doi.org/10.1016/j.jfineco.2021.06.035). *Journal of Financial Economics*, 144, 908–932. Tables 1 and 7 cover firm commitments and revolving credit utilization by asset size. [Tables 5 and 6, p. 919](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Darmouni-Bank_liquidity_provision_across_the_firm_size_distribution-journal_article.pdf#page=12) report remaining contractual maturity and collateral use by facility type and firm size at 31 December 2019.
15. Sufi, A. (2007). [Information Asymmetry and Financing Arrangements: Evidence from Syndicated Loans](https://doi.org/10.1111/j.1540-6261.2007.01219.x). *The Journal of Finance*, 62(2), 629–668. Table IV, especially column 6, relates borrower characteristics to the lead arranger's retained share.
16. Basel Committee on Banking Supervision. [General credit risk management](https://www.bis.org/committees/bcbs/basel-consolidated-guidelines/module/cri/10), Principles 4 and 5. Credit assessment and aggregate borrower limits.
17. BankUnited, Inc. [2017 Form 10-K](https://www.sec.gov/Archives/edgar/data/1504008/000150400818000004/document-20171231.htm), Item 1, in-house borrower lending limits.
18. BankUnited, Inc. [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1504008/000150400826000011/bku-20251231.htm), Item 1, credit risk management and in-house lending limits.
19. Greenwald, D. L., J. Krainer, and P. Paul (2023). [The Credit Line Channel](https://www.frbsf.org/wp-content/uploads/wp2020-26.pdf). Federal Reserve Bank of San Francisco Working Paper 2020-26, August. Section 2 and footnote 6 describe the sample and reporting unit. Table 3.1 reports credit-line shares by count and amount. Figure 3.3 relates credit characteristics to firm size. [Figure E.1b](https://www.frbsf.org/wp-content/uploads/wp2020-26.pdf#page=69) plots internal ratings by firm size. [DOI 10.24148/wp2020-26](https://doi.org/10.24148/wp2020-26).
20. Office of Management and Budget (2022). [North American Industry Classification System, United States, 2022](https://www.census.gov/naics/reference_files_tools/2022_NAICS_Manual.pdf). See the introduction on establishments and enterprises and the sector summary in the [2022 NAICS United States structure](https://www.census.gov/naics/reference_files_tools/2022_NAICS_Manual.pdf#page=26).
21. Synovus Financial Corp. [2024 Annual Report](https://www.sec.gov/Archives/edgar/data/18349/000001834925000059/a2024annualreport-glossy.htm). Table 7, Commercial and Industrial Loans by Industry, 31 December 2024.
22. The PNC Financial Services Group, Inc. [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/713676/000071367626000020/pnc-20251231.htm). Table 16, Commercial and Industrial Loans by Industry, comparative amounts and percentages at 31 December 2024.
23. S&P Global Ratings (2025). [2024 Annual Global Corporate Default and Rating Transition Study](https://maalot.co.il/Publications/FTS20250331162126.pdf#page=56), 27 March. Table 25, U.S. panel, column Y1, 1981–2024. [Methodology and definitions](https://maalot.co.il/Publications/FTS20250331162126.pdf#page=63) cover issuer selection, geography, default events and the treatment of withdrawals.
24. Darst, M., and M. Zhang (2023). [Private Firm Repayment Vulnerabilities and Adverse Economic Conditions](https://www.federalreserve.gov/econres/notes/feds-notes/private-firm-repayment-vulnerabilities-and-adverse-economic-conditions-20230516.html). Board of Governors of the Federal Reserve System, FEDS Notes, 16 May. Table 1, 2022 Q2, committed and utilized exposure.
25. Global Credit Data (2025). [Corporates, Annual Observed Recovery Rate Trends](https://globalcreditdata.org/wp-content/uploads/2025/06/rr-corporates-1.pdf#page=1). June, p. 1. Regional and collateral classifications, nominal recoveries and the resolved-default sample.
26. Regions Financial Corporation. [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1281761/000128176126000019/rf-20251231.htm). Table 9, Loan Maturities, commercial and industrial loans as of 31 December 2025. Amounts in USD millions.
27. Home BancShares, Inc. [2025 Annual Report](https://www.sec.gov/Archives/edgar/data/1331520/000133152026000074/a2025annualreport.htm). Commercial and Industrial Loans discussion. General contractual terms provide context for the long-band illustration.
28. Basel Committee on Banking Supervision. [Basel Framework, CRE32, IRB approach, risk components](https://www.bis.org/committees/bcbs/basel-framework/standard/cre/32/inforce/2023-01-01/published/2020-03-27). Effective maturity, paragraphs 32.44–32.50. Reference for the M13 design boundary.
