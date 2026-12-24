# Credit Risk Modeling and Validation Framework

| Document control | Value |
| --- | --- |
| Last committed version | 0.3.0 · 2026-12-24 |
| Status | Initial design baseline |
| Reference portfolio | [Synthetic Portfolio Design v0.3.0](synthetic_portfolio_design.md) |

**Project status.** [Phase 0 setup](development.md#5-phase-0-verification-record) is complete. The loan portfolio design is in place. Phase 1 preparation covers the shared data contract, validation criteria and implementation order. The generator and all 16 models remain at the design stage.

[Portfolio scope](#31-reference-loan-portfolio) · [Models](#4-model-inventory) · [Baseline](#71-reference-portfolio-and-model-settings) · [Risk measures](#9-risk-measurement-standards) · [Roadmap](#12-development-roadmap) · [Open decisions](#142-open-design-decisions)

## 1. Project Overview

This independent Python project covers corporate credit risk estimation, simulation, measurement and validation. It draws on established credit risk theory, the FRM Part II curriculum and selected banking practices.

The framework uses a shared loan portfolio to compare default losses, capital, concentration and stress scenarios. A separate fixed-rate bond portfolio supports credit migration analysis. The project supports independent study, technical training and professional portfolio work.

## 2. Project Objectives

- Implement and explain established credit risk models and their mathematical foundations.
- Estimate probability of default (PD) and model loss given default (LGD) and exposure at default (EAD) under explicit assumptions, distinguishing calibrated estimates from illustrative parameters.
- Model portfolio loss distributions under alternative default dependence and loss severity structures.
- Quantify expected loss, unexpected loss, tail risk, economic capital, and illustrative regulatory capital.
- Evaluate the effects of credit migration, portfolio concentration, and adverse scenarios.
- Compare models under controlled and sufficiently comparable assumptions to identify model risk.
- Verify numerical and mathematical correctness, assess empirical performance where suitable data exist, and document limitations.
- Maintain modular, interpretable, reproducible, and testable Python code.

## 3. Project Scope

- Corporate obligors, lending facilities, and a simplified fixed-rate corporate bond portfolio.
- Physical and risk-neutral default probability estimation, with explicit separation of probability measures.
- Fixed and stochastic LGD. Deterministic EAD based on drawn balances, available undrawn amounts and credit conversion factors (CCFs).
- Default-only and credit migration loss distributions.
- Analytical, Monte Carlo, and recursive loss distribution methods.
- Economic capital, selected Basel corporate IRB risk-weight functions, concentration risk, and credit stress testing.
- Data validation, implementation verification, benchmarking, sensitivity analysis, and empirical validation where feasible.

Retail credit, full accounting impairment (IFRS 9/CECL), counterparty risk and XVA, full credit derivatives pricing, securitization, advanced machine learning, and production regulatory reporting are outside the current scope.

Hazard-rate calibration may use a simplified credit instrument repricing method.

### 3.1 Reference Loan Portfolio

The reference book covers one hypothetical U.S. commercial bank’s share of USD-denominated commercial and industrial (C&I) loans. Eligible borrowers are U.S. nonfinancial companies that are performing on the snapshot date and rely on general corporate cash flows for repayment. Use annual revenue from the latest full fiscal year available on that date.

| Segment | Annual revenue | Distinct borrowers |
| --- | --- | ---: |
| Middle market (MM) | USD 10 million through USD 250 million, inclusive | 800 |
| Large corporate (LC) | Over USD 250 million and up to USD 100 billion | 200 |

Include term loans and revolving credit facilities, both senior. Exclude borrowers outside these bands, financial institutions, public-sector borrowers and specialized lending such as project finance and income-producing real estate finance. Commercial segments do not determine IRB eligibility.

Count each borrower once and aggregate its facilities before measuring exposure shares. M02–M04 may use separate samples under §5.3. M10 uses its own bond positions.

## 4. Model Inventory

The following 16 workstreams define the agreed project scope. The implementation depth and data sources may be refined in the individual model specifications without silently expanding the scope.

| ID | Domain | Model / Methodology | Planned implementation |
| --- | --- | --- | --- |
| M01 | PD | Rating-based PD | Historical rating-to-PD mapping for a one-year physical PD benchmark |
| M02 | PD | Merton Structural Model | Asset value and volatility estimation, distance to default, physical PD under an explicit asset-drift assumption and risk-neutral PD |
| M03 | PD | Logistic Regression | Financial features, estimation, discrimination and calibration assessment |
| M04 | PD | Reduced-form / Hazard Rate Model | Constant and piecewise constant hazard rates, survival curves, marginal and conditional PD term structures, spread-implied calibration and repricing |
| M05 | LGD | Fixed LGD / Stochastic LGD | Facility-level fixed LGD, beta-distributed LGD and systematic-factor-dependent severity |
| M06 | EAD | Drawn Exposure + CCF | Facility-level drawn and undrawn exposure and CCF-based EAD |
| M07 | Portfolio | Independent Default Model | Bernoulli defaults, analytical moments and Monte Carlo simulation |
| M08 | Portfolio | One-factor Gaussian Copula | Systematic factor, conditional PD, correlated defaults |
| M09 | Portfolio | Multi-factor Gaussian Model | Market and sector factors, factor loadings and correlated defaults |
| M10 | Portfolio | CreditMetrics | Rating transition thresholds, correlated migration, recovery and bond revaluation |
| M11 | Portfolio | CreditRisk+ | Poisson-Gamma mixture (single-sector baseline and multi-sector extension), loss bucketing, probability-generating functions, recursive computation and Monte Carlo benchmark |
| M12 | Capital | Vasicek / ASRF Model | Homogeneous Vasicek benchmark and heterogeneous ASRF approximation under one systematic factor and asymptotic granularity |
| M13 | Capital | Basel IRB Capital Model | Selected performing corporate exposure risk-weight functions, regulatory parameter treatment, maturity adjustment and RWA |
| M14 | Risk | Credit VaR / Expected Shortfall | Common distribution-based risk measures, including discrete-tail treatment |
| M15 | Risk | Concentration Risk | Obligor and sector concentration, HHI and risk contribution analysis |
| M16 | Stress | Credit Stress Testing | Individual and combined PD, LGD, CCF and dependence shocks and sector scenarios |

## 5. System Architecture

### 5.1 Logical Workflow

```mermaid
flowchart TD
    A["Loan records and reference data"] --> B["Select PD, assign LGD and calculate EAD"]
    B --> C["Reference loan snapshot"]
    C --> D["Baseline or stressed loan inputs"]
    D --> E["Default losses"]
    D --> F["ASRF and IRB capital"]
    G["Bond positions and market data"] --> H["CreditMetrics revaluation"]
    H --> I["Risk measures by portfolio"]
    E --> I
    I --> J["Experiments and reporting"]
    F --> J
```

Validation applies at every stage. The loan and bond paths share risk measurement methods and retain separate loss distributions.

### 5.2 Module Responsibilities

| Module | Responsibility |
| --- | --- |
| `data` | Prepare reference data, generate borrowers and facilities, and validate portfolio records |
| `pd`, `lgd`, `ead` | Map or estimate PD, assign or model LGD, and calculate facility EAD |
| `portfolio` | Generate default-only or migration-based loss distributions |
| `valuation` | Revalue fixed-rate bonds under rating and recovery scenarios |
| `risk` | Calculate common risk measures and concentration indicators |
| `capital` | Calculate ASRF benchmarks and illustrative IRB capital |
| `stress` | Apply scenario assumptions and rerun compatible models |
| `validation` | Provide reusable diagnostics, benchmarks and statistical checks |

### 5.3 Integration Rules

- **PD selection.** Preserve each estimate with its model and calibration metadata. For the reference snapshot, select one compatible one-year physical PD per borrower before joining facilities. Check identity, as-of date, horizon, measure, event, population and calibration basis.
- **Snapshot identity.** Reuse the same snapshot across engines, simulation seeds and path counts when inputs are unchanged. Changes to positions, base inputs or selected PDs create a new snapshot. Record the reason for each variant.
- **Default events.** In M07–M09, one obligor default indicator applies to all of its facilities on each path. M11 uses one Poisson count per obligor. Aggregate facility losses at the obligor level in both cases (§9.1).
- **Loss distributions.** Reuse simulation utilities across M07–M09 where practical. Simulations return loss samples. Recursive methods return loss amounts and probability masses. Preserve weights and record the loss definition, portfolio and snapshot IDs, as-of date, currency, horizon, measure, model and scenario.
- **Bond valuation.** Compare default-only and migration losses on the same bonds using a consistent horizon valuation basis. Any combined analysis of loans and bonds requires explicit reconciliation.
- **Capital.** M12 and M13 can run independently of simulation. Keep regulatory transformations separate from economic inputs.
- **Stress.** Derive scenario inputs from a preserved baseline. Declare supported shocks and flag unsupported ones. Report actual stressed EAD and use it for stressed exposure shares. Never rescale a stressed book to the baseline target.

## 6. Data Strategy

### 6.1 Data Sources and Use

| Use | Source and scope |
| --- | --- |
| Reference loans | See [Synthetic Portfolio Design, §§1–5](synthetic_portfolio_design.md#1-shared-loan-portfolio) for reproducible construction and diagnostics. |
| M01 physical PD | S&P Global Ratings’ 2024 default study, Table 25, U.S. panel, Y1. The [rating map](synthetic_portfolio_design.md#27-credit-rating-distribution-and-pd-mapping) applies historical issuer frequencies to synthetic grades. |
| M02–M04 estimation | Market and financial data, labeled corporate outcomes and credit spreads where suitable. Label any synthetic demonstration explicitly. |
| M10 migration | Separate bond cash flows and reference yield curves. Select a compatible public or synthetic transition matrix. The M01 grade map alone cannot determine migration probabilities. |
| M16 stress | Public macroeconomic series may inform scenarios where justified. |

Check access, licensing, coverage, definitions and representativeness before using external data. For empirical studies, specify the observation date, event, prediction window and sample selection. Distinguish bankruptcy from regulatory default. Limit predictors to information available on the observation date. Use time-based or obligor-based splits where feasible to prevent leakage. Avoid artificial matches across unrelated populations.

### 6.2 Shared Data Entities

The [Data Dictionary](data_dictionary.md#3-core-records) defines the initial contract for `obligors`, `facilities`, `rating_parameters` and `pd_estimates`. Planned extensions include `transition_matrix`, `bond_positions`, `rating_yield_curves` and `stress_scenarios`.

Keep revenue, segment, product type, allocation shares, size scores and limit diagnostics local to the generator until another module needs them. Document any new shared field and its checks in the Data Dictionary.

Distinguish raw, reference, synthetic and processed data. Record sources and reference periods for observations. Record the generator version, settings and seed for synthetic data. Source periods and the snapshot date serve different purposes.

### 6.3 Evidence for Portfolio Assumptions

| Basis | Example |
| --- | --- |
| Empirically supported | The reported one-year default frequency for a specified historical issuer cohort |
| Empirically informed | Applying that frequency to a synthetic bank borrower with the corresponding grade |
| Illustrative assumption | Fixing borrower counts by sector to control comparisons |

The [design appendices](synthetic_portfolio_design.md#guide-to-the-appendices) document the sources and transformations. Federal Reserve stress estimates inform the [economic CCF](synthetic_portfolio_design.md#g2-evidence-for-the-baseline-inputs). Global Credit Data recoveries inform the [fixed LGD assumption](synthetic_portfolio_design.md#j1-recovery-evidence-and-scope). Assess sensitivity to PD, LGD, CCF, large exposures and dependence. Keep M13 regulatory treatments separate.

## 7. Common Modeling Assumptions

### 7.1 Reference Portfolio and Model Settings

| Reference loan book | Baseline |
| --- | --- |
| Borrowers and facilities | 1,000 distinct borrowers (§3.1), each with one to three facilities |
| Industry allocation | Ten selected 2022 U.S. NAICS sectors, each with 80 MM and 20 LC borrowers |
| Bank commitment | USD 75 million limit per obligor on drawn plus available undrawn balances across all eligible facilities |
| Total loan EAD | USD 10 billion after credit conversion, excluding M10 bonds |
| PD (M01) | One cumulative one-year physical PD per obligor, mapped from A, BBB, BB or B |
| LGD (M05) | Fixed at 25% for each reference facility, applied to its full EAD |
| EAD (M06) | Drawn balance plus the CCF-adjusted available undrawn amount (§9.1) |

**Portfolio construction.** Keep [facility terms](synthetic_portfolio_design.md#24-facility-terms-and-ead) fixed while solving for a common scale. Apply the cap to each borrower’s combined commitment at every trial scale. Recompute EAD from final balances and reconcile it to the target. Stop if the target is infeasible. Do not apply a second multiplier to final balances. This adopts the [scaling rule in Synthetic Portfolio Design §3.2](synthetic_portfolio_design.md#32-solve-for-commitments-and-ead-together).

**Realized exposures.** Within each segment, fix sector counts and grade counts separately. Assign grades without sector quotas. Facility counts follow the [product probabilities](synthetic_portfolio_design.md#23-facility-structure-and-allocation). Report realized EAD shares without forcing them to match borrower shares. Compute expected loss from the actual snapshot.

**Model comparisons.** M07 provides the independent-default benchmark. Report risk at 95%, 99% and 99.9% confidence. The initial Monte Carlo settings are 100,000 paths and seed 42. Assess precision separately for VaR and ES and increase paths as needed. At 99.9%, the ES tail has the weight of only 100 equally weighted paths in the initial run.

### 7.2 Shared Conventions

- **Units and signs.** Store amounts in USD, maturities in years, and probabilities, rates and correlations as decimals. Scale only for presentation. Positive losses reduce value. Migration gains produce negative losses.
- **Default event.** For the performing reference borrowers, use the first qualifying issuer default over the next year, including selective default under the [source convention](synthetic_portfolio_design.md#i1-rating-scale-and-default-event). Apply the same event to all facilities in Bernoulli models. Document other populations and event definitions separately.
- **Exposure and maturity.** Hold positions fixed over the year. Require at least one year of remaining contractual maturity. A term of exactly one year qualifies. Ignore interim default timing, amortization and discounting in baseline loan losses. Distinguish the risk horizon, contractual term and M13 effective maturity.
- **Parameter bounds.** Baseline LGD and CCF lie in [0, 1]. Product terms and the common LGD apply to the reference book. Independent test cases and model variants use their own specified inputs. Empirical and regulatory treatments can have different bounds.
- **Probability measures.** Keep physical and risk-neutral PDs separate. A spread-implied PD requires a justified mapping before use in a physical model. Distinguish unconditional from scenario-conditional PD and, where supported, point-in-time from through-the-cycle PD.
- **Factors.** Higher Gaussian credit factors represent better conditions. Adverse shocks lower them.
- **Migration.** Use physical transition probabilities and market discount curves. Require nonnegative probabilities, unit row sums and an absorbing default state. Address withdrawn and unrated observations before normalization. Align the default column with M01 only for matching horizons, populations, events and calibration bases. Specify cash flows, recovery and the horizon valuation reference before comparing losses.

### 7.3 Baseline Review and Reassessment

| Perspective | Review question |
| --- | --- |
| Economic realism | Are exposure sizes, utilization and concentration plausible given the source populations and reporting units? |
| Theoretical and modeling justification | Does each comparison isolate its intended mechanism and disclose changes in other inputs? |
| Numerical and computational feasibility | Can the solver and loss engines meet the required accuracy within available memory and runtime? |

Investigate material inconsistencies or sensitivities before revising assumptions. Retain the original draws when diagnosing a snapshot. Report differences from design illustrations without resampling to improve the fit.

## 8. Mathematical Notation

| Symbol | Definition |
| --- | --- |
| $i$, $j$ | Obligor and facility indices |
| $N$, $n_i$ | Number of obligors and facilities of obligor $i$ |
| $T$ | Risk horizon in years |
| $PD_i$ | Default probability over the stated horizon and measure |
| $LGD_{ij}$ | Facility loss given default |
| $EAD_{ij}$ | Facility exposure at default |
| $CCF_{ij}$ | Facility credit conversion factor |
| $D_i$ | Bernoulli default indicator, equal to 1 on default and 0 otherwise |
| $N_i$ | Poisson event count in CreditRisk+ |
| $v_i$ | Aggregate loss severity for one default event of obligor $i$ |
| $L_i$, $L$ | Obligor loss and aggregate portfolio loss |
| $Z$, $\mathbf{Z}$ | Scalar or vector of systematic risk factors |
| $\epsilon_i$ | Idiosyncratic risk factor |
| $\rho_i$ | One-factor systematic variance share (asset correlation parameter) |
| $\boldsymbol{\beta}_i$ | Vector of factor loadings |
| $\lambda_i(t)$, $S_i(t)$ | Hazard rate and survival probability |
| $\Phi$, $\Phi^{-1}$ | Standard normal CDF and quantile function |
| $\alpha$ | Risk confidence level |
| $M$ | IRB effective maturity |
| $K_{ij}$ | IRB capital requirement per unit of regulatory EAD for facility $j$ of obligor $i$ |
| $F_L$ | Cumulative distribution function of portfolio loss |

In a one-factor model, the latent-variable correlation between two distinct obligors is $\sqrt{\rho_i\rho_k}$ under independent idiosyncratic factors. This is not the same as default indicator correlation.

## 9. Risk Measurement Standards

### 9.1 Exposure and Default-only Loss

Compute baseline exposure for each facility from its drawn amount and its converted undrawn amount.

$$
EAD_{ij}=Drawn_{ij}+CCF_{ij}\times Undrawn_{ij}.
$$

Bernoulli models aggregate facility losses by obligor before applying the shared default indicator.

$$
v_i=\sum_{j=1}^{n_i}EAD_{ij}LGD_{ij}, \qquad L_i=D_i v_i, \qquad L=\sum_{i=1}^{N}L_i.
$$

CreditRisk+ uses a Poisson count, giving $L^{CR+}=\sum_i N_i v_i$ before loss discretization. The mean event count is set to the input PD. The probability of at least one event generally differs from that PD.

For Bernoulli models with fixed LGD and EAD, weight each obligor’s loss on default by its PD to obtain expected loss.

$$
EL=\mathbb{E}[L]=\sum_{i=1}^{N}PD_i\sum_{j=1}^{n_i}EAD_{ij}LGD_{ij}.
$$

When LGD or EAD is stochastic, use the joint expectation of default, exposure and severity. Do not assume the product of unconditional means is valid under dependence. LGD denotes severity conditional on default. A severity sampled for all obligors need not have the same mean among defaulted obligors when the common factor drives both default and recovery.

### 9.2 Distribution-based Measures

| Measure | Definition |
| --- | --- |
| Expected Loss (EL) | $\mathbb{E}[L]$ |
| Unexpected Loss (UL) | $\sqrt{\operatorname{Var}(L)}$ |
| Credit VaR | $\inf\{\ell:F_L(\ell)\geq\alpha\}$ |
| Credit ES | $\frac{1}{1-\alpha}\int_{\alpha}^{1}VaR_u(L)\,du$ |
| Economic Capital (EC) | $VaR_{\alpha}(L)-EL$ |

UL refers to standard deviation throughout this project. EC refers to the VaR-minus-EL definition. The empirical VaR estimator uses the generalized inverse of the empirical CDF without interpolation. ES must account for partial probability mass at the VaR threshold in discrete distributions. Capital based on ES, if reported, must be separately labeled. EC is reported as the defined statistic without silently flooring it. Use the actual probability mass or sample weights for risk measures. Document any truncated PMF mass before normalization. Report USD amounts and, for loan comparisons, loss rates with an explicitly identified EAD denominator.

### 9.3 Capital and Concentration

- The ASRF benchmark represents asymptotic loss risk under a single systematic factor, conditional independence and vanishing obligor concentration. The homogeneous Vasicek formula is a special case. Heterogeneous portfolios use exposure-weighted conditional losses. Use finite-portfolio engines to capture residual name concentration.
- For the selected IRB scope, report facility-level $K_{ij}$, illustrative required capital ($K_{ij}EAD_{ij}^{IRB}$), and RWA ($12.5K_{ij}EAD_{ij}^{IRB}$) separately. Sum currency amounts across facilities. Regulatory inputs, including effective maturity and applicable parameter rules, remain separate from economic-risk inputs. These calculations do not represent actual bank capital holdings or total regulatory capital requirements.
- Aggregate facility EAD by obligor before ranking exposures. Report name and sector HHI using normalized EAD shares, plus top-N name shares. These [portfolio diagnostics](synthetic_portfolio_design.md#4-portfolio-diagnostics) start in Phase 1. M15 defines risk contribution allocation.
- CreditMetrics losses must use a separately documented horizon valuation reference. Do not aggregate migration loss with default-only loss without reconciling the definitions.

## 10. Experiment Design

| ID | Experiment | Main comparison or control |
| --- | --- | --- |
| E01 | PD estimation | Model-specific estimation, sensitivity and diagnostics. Compare absolute PDs only when population, horizon and measure are compatible |
| E02 | Default dependence | Compare M07–M09 on one snapshot with fixed sector assignments, marginal PDs, LGDs and EADs |
| E03 | Alternative loss engines | Gaussian factor models vs. CreditRisk+. Align portfolio inputs and match dependence or loss moments where feasible. Disclose remaining differences |
| E04 | Credit migration | Default-only vs. migration effects under a clearly reconciled valuation basis |
| E05 | Stochastic severity | Fixed vs. random LGD. Hold default-conditioned mean severity and other risk inputs fixed where feasible |
| E06 | Adverse PD–LGD dependence | Independent vs. systematic-factor-dependent severity. Monitor changes in conditional severity and EL |
| E07 | Portfolio granularity | Finite simulation vs. Vasicek/ASRF using comparable parameters and increasingly granular exposures |
| E08 | Capital comparison | Economic capital vs. ASRF and illustrative IRB capital. Reconcile confidence levels, inputs and maturity treatment |
| E09 | Name concentration | Reuse draws and vary name weights at fixed total EAD. Control the EAD-weighted PD/LGD mix and EL where feasible and report any drift |
| E10 | Sector concentration | Vary sector weights in a separate snapshot, preserving obligor EAD, PD and LGD where feasible. Change factor loadings separately |
| E11 | Credit stress | Isolated and combined parameter shocks and sector-specific scenarios |
| E12 | Numerical stability | Simulation count, seed variation, discretization and recursive computation accuracy |

Report realized controls, deviations and uncertainty. Use common random numbers for paired comparisons where appropriate. Assess the effect of multiple Poisson events in CreditRisk+, particularly for high-PD obligors.

Distinguish conditional loss distributions at fixed factors from distributions under stressed unconditional parameters. Avoid counting the same shock twice. Label scenarios as illustrative unless calibrated. Compare changes in risk amounts and rates using consistent loss definitions, and report the actual stressed EAD (§5.3).

## 11. Validation Principles

Apply the [Validation Framework](validation_framework.md) throughout development. Define expected results, tolerances and failure criteria before testing.

- **Data integrity.** Check keys, joins, dates, units and ranges. Reconcile balances and exposures across levels. Apply the [portfolio checks](synthetic_portfolio_design.md#51-planned-checks) to the reference generator.
- **Mathematical verification.** Use independent examples, analytical results and boundary cases. Preserve tests with heterogeneous inputs even when the reference book uses a common value.
- **Numerical and statistical checks.** Assess solver residuals, reproducibility, convergence and tail precision. Check simulated marginals and dependence using the appropriate sampling design. For discrete distributions, check nonnegativity, total mass, truncation and discretization error.
- **Benchmarking.** Align inputs, horizons, measures and loss definitions. Explain residual differences.
- **Empirical validation.** Assess discrimination, calibration and stability separately on suitable observed outcomes, accounting for sampling and class prevalence. Synthetic experiments can verify behavior but cannot establish predictive accuracy.

Record planned checks separately from completed results. Material failures block acceptance for the affected use. Document exceptions, limitations and any unavailable empirical evidence.

## 12. Development Roadmap

The first implementation milestone is a reproducible loan snapshot. Select one M01 estimate per borrower, obtain facility LGD from M05 and compute EAD from final balances with M06. Phase 1 checks the resulting exposures and losses on default before Phase 2 simulates defaults.

| Phase | Development scope | Exit condition |
| --- | --- | --- |
| 0 | Project specification, data dictionary, validation policy and repository setup | Shared design and conventions documented |
| 1 | Rating-based PD (M01), fixed LGD (M05), EAD (M06) and portfolio generation | Reproduce the snapshot, reconcile exposures and event losses, and pass the specified generator and contract checks |
| 2 | Independent defaults, common simulation and risk measures | Analytical moments and risk measure tests pass |
| 3 | One-factor, multi-factor and Vasicek/ASRF | Marginal, dependence and analytical benchmark checks completed |
| 4 | Merton, logistic regression and hazard rates | Model-specific estimation and validation documented with data limitations disclosed |
| 5 | Stochastic LGD, PD–LGD dependence and CreditRisk+ | Severity checks and loss-distribution benchmarks completed |
| 6 | CreditMetrics and fixed-rate bond valuation | Transition, pricing and migration loss checks completed |
| 7 | Basel IRB and concentration analysis | Formula checks and controlled capital comparisons completed |
| 8 | Credit stress testing | Scenario consistency and baseline reconciliation completed |
| 9 | Integrated validation, experiments and final reporting | Reproducible results, limitations and final README documented |

## 13. Technical Standards

### 13.1 Planned Repository Structure

| Location | Purpose |
| --- | --- |
| `docs/` | [Project specification](#credit-risk-modeling-and-validation-framework), [synthetic portfolio design](synthetic_portfolio_design.md), [data dictionary](data_dictionary.md), [validation framework](validation_framework.md) and [development guide](development.md) |
| `docs/model_specifications/` | Individual model specifications as development proceeds |
| `src/credit_risk/`, `tests/` | Reusable modules from §5.2 and their tests |
| `config/`, `data/` | Executable settings and separate `raw/`, `reference/`, `synthetic/` and `processed/` data |
| `notebooks/`, `outputs/`, `reports/` | Experiments, generated results and reports |
| Repository root | `README.md`, `pyproject.toml` and `.gitignore` |

Create directories and modules as needed.

### 13.2 Implementation and Reproducibility

- Declare supported Python versions, runtime dependencies and pytest settings in `pyproject.toml`. Add NumPy, pandas, SciPy, scikit-learn, statsmodels and Matplotlib as needed. Record exact versions for reference experiments.
- Keep core calculations outside notebooks. Prefer simple interfaces and shared utilities. Use English for names, comments, docstrings and documentation. Use type hints and explicit public contracts where practical.
- Separate settings from calculations. Reject invalid inputs. Document any intentional transformations or clipping.
- Pass an explicit random generator or seed. Separate portfolio draws and assignments as specified in the [snapshot design](synthetic_portfolio_design.md#52-using-a-common-snapshot). Keep default simulation on a separate stream. Preserve stable ID order and avoid resetting seeds between batches.
- Bound memory with batched simulation where needed. Record configuration, seeds, data and code versions for reported runs. Keep credentials, restricted data and unnecessarily large generated outputs out of version control.

### 13.3 Documentation and Development Workflow

This specification governs scope, common assumptions and integration. The portfolio design covers generation rules and diagnostics. The Data Dictionary defines shared fields and the Validation Framework sets acceptance policy.

For each model, document its purpose, theory, assumptions, equations, interfaces, benchmarks and tolerances. Implement, test and validate it before interpreting experiments. Record applications, limitations and sources. Keep commits focused and update each document’s version when committing its revision.

When a shared definition changes, update the affected specifications, configurations and tests together. Resolve discrepancies before comparing results.

## 14. Project Limitations

- Balanced sector counts, four starting grades, fixed utilization within product and segment, and a common LGD simplify the loan book. Public inputs differ in population, period and reporting unit. They cannot establish a particular bank’s risk profile.
- Static exposures omit interim default timing, amortization, dynamic lending and many credit mitigants. Tail estimates remain sensitive to dependence, severity, parameter uncertainty and numerical precision.
- Model comparisons depend on their assumptions. Stress results describe specified scenarios. Forecasting requires a separately validated model.
- M13 covers selected educational corporate IRB calculations. Domestic implementation, supervisory approval, output floors, buffers and institution-wide capital requirements remain outside scope.

### 14.1 Project References

- GARP, [FRM Study Materials](https://www.garp.org/frm/study-materials), Credit Risk Measurement and Management.
- BCBS, [Basel Framework, CRE31 and CRE32](https://www.bis.org/committees/bcbs/basel-framework/standard/cre). M13 will identify the applicable version and effective date.
- KeyCorp, [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/91576/000162828026010546/key-20251231.htm). Its C&I business illustrates coverage of both middle-market and large corporate customers. The project chooses the borrower mix.
- [Portfolio sources and calculations](synthetic_portfolio_design.md#references) support the choices in §§3.1 and 7.1. Individual model specifications will record model-specific sources.

### 14.2 Open Design Decisions

| When | Decisions still open |
| --- | --- |
| Phase 1 | Select the reference snapshot date and input versions. Set numerical and sampling tolerances for the generator and initial model checks. |
| Phase 2 onward | Define minimum tail precision and model-specific tolerances as each engine enters development. |
| Phases 3–4 | Specify factor loadings and correlations. Select empirical samples, events, market inputs and calibration periods for M02–M04. |
| Phases 5–6 | Specify stochastic severity, CreditRisk+ discretization and recursion, and the CreditMetrics transition data, horizon valuation and recovery timing. |
| Phase 7 | Select the applicable Basel text, eligible corporate exposures and regulatory parameter treatments. |
| Reference experiments | Pin the exact dependency versions for reproducible runs. |

### 14.3 Revision History

| Version | Date | Description |
| --- | --- | --- |
| 0.1.0 | 2026-12-16 | Initial project specification covering scope, model inventory, architecture, shared conventions, validation principles and development roadmap |
| 0.2.0 | 2026-12-19 | Proposed a U.S. C&I loan portfolio, distinguished evidence from design choices and added review criteria for the provisional baseline. |
| 0.3.0 | 2026-12-24 | Aligned the loan baseline with Synthetic Portfolio Design v0.3.0, reconciled the EAD target with borrower commitment limits, and clarified snapshot reuse and Phase 1 checks. |
