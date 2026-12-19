# Credit Risk Modeling and Validation Framework

| Document control | Value |
| --- | --- |
| Version | 0.2.0 |
| Status | Draft for review — synthetic loan portfolio design |
| Last updated | 2026-12-19 |
| Document path | `docs/project_specification.md` |

This specification defines the project scope, shared modeling conventions, architecture, development roadmap and acceptance principles. The [Data Dictionary](data_dictionary.md) defines the shared records. The [Validation Framework](validation_framework.md) defines the checks and reporting policy.

**Project status.** Phase 0 setup is documented in [Development environment](development.md). All 16 models remain planned. The current review covers the proposed loan portfolio (§3.1), the evidence for its assumptions (§6.3) and the provisional settings (§7).

## 1. Project Overview

The Credit Risk Modeling and Validation Framework is an independent Python project for the estimation, simulation, measurement, and validation of corporate credit risk. It is grounded in established credit risk theory, including the FRM Part II Credit Risk Measurement and Management curriculum, and selected banking risk management methodologies.

The framework focuses on corporate lending portfolios and includes a fixed-rate bond portfolio for credit migration analysis. It covers both obligor-level risk estimation and portfolio-level loss modeling, with extensions to economic capital, regulatory capital, concentration risk, and stress testing.

The project is intended for education, technical skill development, and professional portfolio demonstration.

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
- Fixed and stochastic LGD, with deterministic drawn and undrawn exposure with credit conversion factors (CCFs).
- Default-only and credit migration loss distributions.
- Analytical, Monte Carlo, and recursive loss distribution methods.
- Economic capital, selected Basel corporate IRB risk-weight functions, concentration risk, and credit stress testing.
- Data validation, implementation verification, benchmarking, sensitivity analysis, and empirical validation where feasible.

Retail credit, full accounting impairment (IFRS 9/CECL), counterparty risk and XVA, full credit derivatives pricing, securitization, advanced machine learning, and production regulatory reporting are outside the current scope.

Hazard-rate calibration may use a simplified credit instrument repricing method.

### 3.1 Proposed Loan Portfolio

The proposed portfolio consists of USD-denominated commercial and industrial (C&I) loans held by a hypothetical U.S. commercial bank. Middle-market firms would account for most borrowers. A smaller group of large corporates would allow the project to examine how much a few large exposures contribute to portfolio risk.

| Dimension | Proposed scope |
| --- | --- |
| Borrowers | U.S. nonfinancial companies performing on the as-of date |
| Facilities | Term loans and revolving credit facilities. Measure only the bank’s own share of each commitment. |
| Repayment | Focus on general corporate cash flows. Exclude specialized lending such as project finance and income-producing real estate finance. |
| Portfolio boundary | Exclude small-business, financial institution and public-sector lending from this loan sample. CreditMetrics uses a separate bond portfolio. |
| Horizon | Hold the initial positions fixed over one year under the conventions in §7.2. |

**Borrower mix is measured by distinct obligor count.** Count a borrower with three facilities once and sum the three facility EADs to obtain its exposure. Report each segment’s share of borrowers and share of total EAD separately. The size measure, cutoffs and proportions remain open. A commercial segment label alone does not determine an IRB classification.

These scope choices apply to the proposed synthetic loan book. M02–M04 may use separate observed samples under the compatibility rules in §5.3.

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

```text
Reference Data / Synthetic Data / Public Observations
                         |
                Data & Portfolio Layer
                         |
         Parameter Estimation / Selection
                         |
            Baseline Portfolio Snapshot
                         |
          Baseline or Derived Stress Inputs
                         |
        +----------------+------------------+
        |                |                  |
 Loan Portfolio     Bond Portfolio     Analytical / IRB
 Default Loss       CreditMetrics      Capital Models
 Engines            Valuation Path     (Loan Portfolio)
        |                |                  |
        +------- Risk Measurement      Capital / RWA
                         |                  |
                         +------------------+
                         |
         Concentration / Scenario Comparisons
                         |
              Experiments & Reporting

 Validation applies across every layer.
```

### 5.2 Module Responsibilities

| Module | Responsibility |
| --- | --- |
| `data` | Load, generate, validate and prepare reference and portfolio data |
| `pd`, `lgd`, `ead` | Estimate individual credit risk parameters |
| `portfolio` | Generate default-only or migration-based loss distributions |
| `valuation` | Revalue fixed-rate bonds under rating and recovery scenarios |
| `risk` | Calculate common risk measures and concentration indicators |
| `capital` | Calculate ASRF benchmarks and illustrative IRB capital |
| `stress` | Apply scenario assumptions and rerun compatible models |
| `validation` | Provide reusable diagnostics, benchmarks and statistical checks |

### 5.3 Integration Rules

- In Bernoulli-based default models, each obligor has one binary default indicator per scenario shared by all its facilities. CreditRisk+ instead uses one Poisson event count per obligor with aggregated loss severity. LGD and EAD are facility-level quantities.
- A selected PD estimate must be associated with an obligor, as-of date, horizon, probability measure, model and calibration metadata. Alternative PD estimates must not overwrite each other.
- Default-only loan models use a common performing-obligor portfolio snapshot with physical one-year PDs, unless an explicitly separate experiment specifies otherwise. Alternative PD estimates may enter only when obligor identity, horizon, measure and calibration basis are compatible.
- Independent and Gaussian factor models share simulation and risk measurement utilities where appropriate. CreditRisk+ retains its Poisson approximation and distinct distribution engine.
- Simulation engines return portfolio loss samples. Recursive engines return loss support and associated probability masses. Common risk functions support both representations without treating probability masses as equally weighted observations. Record loss definition, portfolio/snapshot identifier, as-of date, currency, horizon, probability measure, model and scenario with each result.
- CreditMetrics uses a separate bond portfolio and valuation path. Compare default-only and migration-inclusive losses on the same bond positions and compatible horizon valuation basis. Do not combine the bond and loan portfolios without an explicit reconciliation.
- ASRF and Basel IRB use analytical capital calculations that can run independently of simulation engines. Regulatory parameter transformations must not silently alter the economic-risk inputs.
- Stress scenarios use copies or derived configurations of the baseline portfolio. Preserve the original data. Each model must declare supported parameter shocks and scenario types and flag unsupported shocks explicitly.

Detailed table schemas belong in `data_dictionary.md`. Model interfaces belong in the relevant model specification.

## 6. Data Strategy

### 6.1 Data Sources and Use

| Dataset | Planned source | Purpose |
| --- | --- | --- |
| Rating statistics and transition matrices | Public rating-agency research or explicitly synthetic tables | Rating-based PD, CreditMetrics |
| Corporate market and balance-sheet data | Publicly accessible market and financial data or synthetic examples | Merton Model |
| Corporate bankruptcy / default observations | Suitable public labeled data, if available | Logistic Regression estimation and empirical assessment |
| Credit spread / instrument data | Public data where suitable, otherwise synthetic term structures | Hazard-rate calibration and repricing |
| Corporate loan portfolio | Reproducible synthetic data | Shared default-only modeling, capital, concentration and stress experiments |
| Corporate bond portfolio | Synthetic contractual cash flows and reference yield curves | CreditMetrics |
| Macroeconomic observations | Public economic data, where justified | Optional scenario calibration and context |

Availability, licenses, definitions, historical coverage, and representativeness must be checked before using external datasets. A bankruptcy label is not automatically equivalent to a regulatory default label. If empirical estimation is infeasible, a clearly labeled synthetic demonstration may be used without claiming predictive validity.

### 6.2 Shared Data Entities

Initial entities include `obligors`, `facilities`, `rating_parameters`, `pd_estimates`, `transition_matrix`, `bond_positions`, `rating_yield_curves`, and `stress_scenarios`. Model-specific market data and training observations remain separate where appropriate.

All external data must retain source and reference-period information. Synthetic data must retain generation settings, seed, and version. Raw, reference, synthetic, and processed data are distinguished. Data derived from different populations must not be joined solely to create an artificial matched sample. For empirical models, define the observation date, default or bankruptcy event, prediction window and sample selection rules. Prevent look-ahead and target leakage. Use obligor-aware or temporal sample splits where the data permit, and disclose any limits on calibration.

### 6.3 Evidence for Portfolio Assumptions

Use public observations where they fit the modeled population. When a source supports only a pattern or range, record what the project chose and why. The evidence for a value and the decision to adopt it are separate.

| Basis | When to use it | Example |
| --- | --- | --- |
| Empirically supported | A documented estimate matches the intended population, unit, event and horizon closely enough for the stated use. | A one-year default rate computed for a specified grade and cohort. |
| Empirically informed | Evidence supports a relationship or plausible range. The project chooses the exact specification. | Allowing unused commitments to vary with borrower size while selecting a synthetic distribution. |
| Illustrative assumption | The setting serves a controlled comparison, a teaching example or a computational test. | A target of 1,000 obligors for a controlled comparison. |

For material inputs, document the source and period where applicable, the unit of observation, any transformation, the remaining judgment and the effect on model comparisons. Prioritize sensitivity checks for PD, LGD, CCF, large exposures and dependence. Keep prescribed regulatory treatments in M13 separate from economic estimates.

Distinguish a facility commitment from a borrower’s total commitments across lenders and from the bank’s own EAD (§14.1). Likewise, a historical default rate may be well supported for rated issuers while its application to synthetic bank borrowers remains an assumption.

## 7. Common Modeling Assumptions

### 7.1 Initial Baseline Configuration

All settings below are provisional. They serve the planned experiments and carry no claim of bank-specific calibration or regulatory approval. The current shared conventions apply until a revision is documented in the affected specifications and tests. Configuration files will hold the executable settings.

| Parameter | Working assumption | Review focus |
| --- | --- | --- |
| Portfolio | Synthetic U.S. C&I loan portfolio (§3.1) | Borrower eligibility, segment definitions and product mix |
| Number of obligors | 1,000 | Largest obligor weights and portfolio granularity |
| Facilities per obligor | 1–3 | Frequency of each count and product combinations |
| Total baseline loan EAD | USD 10 billion after CCF application | Implied borrower and facility sizes |
| Number of sectors | 10 | Industry mapping, sector weights and factor structure |
| Base currency | USD | Consistent units across the loan snapshot |
| Risk horizon | 1 year | Default observation window and remaining maturity |
| Default-only probability measure | Physical (P) | Compatibility of selected PDs with the loss model |
| Baseline PD | Rating-based one-year PD | Grade mix, default definition and calibration population |
| Baseline LGD | Fixed at the facility level | Variation across facilities and the treatment of collateral and seniority |
| Baseline EAD | Drawn exposure plus CCF-adjusted undrawn exposure | Utilization and undrawn availability by product |
| Baseline dependence | Independent defaults | Analytical benchmark for M07 and controlled comparison in E02 |
| Risk confidence levels | 95%, 99%, 99.9% | Precision of each VaR and ES estimate |
| Initial Monte Carlo paths | 100,000 | Increase as needed to meet tail precision criteria |
| Initial random seed | 42 | Reproduce a run and assess stability with other seeds |

Dividing USD 10 billion by 1,000 obligors gives a mean EAD of USD 10 million per obligor. Mean facility EAD depends on the actual number of facilities. The range of one to three facilities per borrower leaves the probabilities of each count open. Review both means alongside the median, upper quantiles and largest exposure weights before accepting the design.

If the USD 10 billion target is retained, apply a common scale factor to the initial drawn and undrawn balances using total loan EAD after CCF application. Recheck the resulting facility sizes. Exclude bond positions from the target and size them separately. Preserve the actual change in EAD after a stress shock without rescaling.

### 7.2 Shared Conventions

- Store probabilities, rates and correlations as decimals, monetary amounts in USD, and maturities in years. Report percentages or scaled monetary units only at the presentation layer.
- Report losses as positive amounts, with larger values indicating greater losses. Migration-based losses may be negative when credit improvement produces a gain.
- For the baseline default-only model, include obligors that are performing at the start of the horizon. Ignore interim default timing, discounting, and contractual amortization initially. Restrict baseline facilities to those with contractual remaining maturities covering the full risk horizon, or document an explicit alternative exposure treatment. Define the default event and observation window in each relevant data/model specification.
- Treat default as absorbing for rating migration. Transition probabilities must be nonnegative, all rows must sum to one, and the default row must be absorbing. Document the treatment of withdrawn or unrated observations before normalizing any reference matrix. Align rating-based PDs with the default column when those inputs represent the same horizon, population and calibration basis.
- In the simplified baseline, LGD and CCF lie in [0, 1]. Empirical estimates and regulatory treatments can follow different bounds.
- Distinguish physical and risk-neutral probabilities. Do not substitute a spread-implied PD into a physical capital model without an explicit and justified mapping.
- Distinguish unconditional PD from scenario-conditional PD and point-in-time from through-the-cycle concepts when supported by data. Higher Gaussian credit factors indicate better credit conditions. Adverse shocks lower those factors.
- The one-year risk horizon is distinct from contractual maturity and IRB effective maturity. Hazard-rate term structures and bond valuation may use longer maturities.
- For CreditMetrics, use physical rating-transition probabilities for economic loss simulation and consistently specified market discount curves for valuation. Define the horizon valuation reference, cash flows, recovery convention and discount curves before comparing migration scenarios.

### 7.3 Baseline Assumptions Review

Review the proposed design from three perspectives before selecting the reference configuration. Revisit decisions when later experiments reveal material sensitivities.

| Perspective | What to assess | Implications for the project |
| --- | --- | --- |
| Economic realism | Compare borrower counts, facility sizes, utilization, rating mix and exposure concentration with relevant reference data. Explain differences in population and measurement. | Check whether the proposed segment mix and exposure distribution can coexist with the aggregate EAD target. |
| Theoretical and modeling justification | State which mechanism each simplification isolates and which inputs stay fixed. | Use a common snapshot for dependence comparisons. Use separate controlled variants for granularity, concentration and stress experiments. |
| Numerical and computational feasibility | Assess path counts, memory, repeated runs and loss discretization at the required precision. | With 100,000 equally weighted paths, the 99.9% ES tail has the weight of only 100 paths. Assess VaR and ES stability separately in E12. |

Keep borrower size and facility type in the portfolio design and generation diagnostics until another module needs them. When a detail becomes a shared input, define its unit, allowed values and validation rules in the Data Dictionary and update the affected tests.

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

- The ASRF benchmark represents asymptotic loss risk under a single systematic factor, conditional independence and vanishing obligor concentration. The homogeneous Vasicek formula is a special case. Heterogeneous portfolios use exposure-weighted conditional losses. It is not a full finite-portfolio loss engine.
- For the selected IRB scope, report facility-level $K_{ij}$, illustrative required capital ($K_{ij}EAD_{ij}^{IRB}$), and RWA ($12.5K_{ij}EAD_{ij}^{IRB}$) separately. Sum currency amounts across facilities. Regulatory inputs, including effective maturity and applicable parameter rules, remain separate from economic-risk inputs. These calculations do not represent actual bank capital holdings or total regulatory capital requirements.
- For concentration analysis, compute exposure-based HHI at obligor and sector levels using normalized EAD shares, alongside top-N exposure shares. Define any risk contribution allocation in its model specification.
- CreditMetrics losses must use a separately documented horizon valuation reference. Do not aggregate migration loss with default-only loss without reconciling the definitions.

## 10. Experiment Design

| ID | Experiment | Main comparison or control |
| --- | --- | --- |
| E01 | PD estimation | Model-specific estimation, sensitivity and diagnostics. Compare absolute PDs only when population, horizon and measure are compatible |
| E02 | Default dependence | Independent vs. one-factor vs. multi-factor, holding marginal PD, LGD and EAD fixed |
| E03 | Alternative loss engines | Gaussian factor models vs. CreditRisk+. Align portfolio inputs and match dependence or loss moments where feasible. Disclose remaining differences |
| E04 | Credit migration | Default-only vs. migration effects under a clearly reconciled valuation basis |
| E05 | Stochastic severity | Fixed vs. random LGD. Hold default-conditioned mean severity and other risk inputs fixed where feasible |
| E06 | Adverse PD–LGD dependence | Independent vs. systematic-factor-dependent severity. Monitor changes in conditional severity and EL |
| E07 | Portfolio granularity | Finite simulation vs. Vasicek/ASRF using comparable parameters and increasingly granular exposures |
| E08 | Capital comparison | Economic capital vs. ASRF and illustrative IRB capital. Reconcile confidence levels, inputs and maturity treatment |
| E09 | Name concentration | Vary obligor weights while controlling total EAD, exposure-weighted PD/LGD mix and EL where feasible |
| E10 | Sector concentration | Vary sector weights and factor exposure while controlling other portfolio characteristics |
| E11 | Credit stress | Isolated and combined parameter shocks and sector-specific scenarios |
| E12 | Numerical stability | Simulation count, seed variation, discretization and recursive computation accuracy |

Report realized controls, deviations, and uncertainty. Use common random numbers when appropriate for paired experiments. CreditRisk+ may assign multiple Poisson events to one obligor and has a different support from Bernoulli losses. Explicitly assess the effect of this approximation, especially for high-PD obligors.

Scenario-conditional loss distributions and distributions computed under stressed unconditional parameters are distinct. Avoid double-counting the same macroeconomic shock through both conditional PD and an unconditional PD multiplier. Scenario assumptions are illustrative unless supported by documented empirical calibration. Compare baseline and stressed results with consistent loss definitions and report actual stressed EAD alongside changes in risk amounts and rates. For fixed-factor scenarios, label conditional risk measures separately from stressed unconditional risk measures.

## 11. Validation Principles

Validation applies throughout development.

- Data integrity, key uniqueness, referential integrity, admissible values and units.
- Mathematical verification against analytical solutions and independently constructed examples.
- Numerical accuracy, convergence, reproducibility, solver diagnostics and boundary cases.
- Statistical verification of simulated marginals, dependence and distribution properties with suitable sampling tolerances.
- Benchmarking against alternative methods under compatible assumptions.
- Empirical discrimination, calibration and stability assessment when representative observations and suitable sample designs are available.
- Documentation of limitations, failures, unresolved discrepancies and permitted uses.

Synthetic data can support implementation verification and behavior analysis, but cannot establish real-world predictive accuracy. Simple independent-default statistical tests must not be applied without considering default dependence and sampling design. Tail estimates require explicit convergence assessment rather than reliance on a fixed simulation count. For discrete loss engines, check probability mass, truncation error, nonnegativity and discretization sensitivity. For empirical PD estimation, distinguish ranking performance from probability calibration and account for sampling design and class prevalence.

Each model must define its acceptance criteria before implementation testing. The shared validation policy is defined in `validation_framework.md`. Individual model specifications will document tests and tolerances. Material failed checks block acceptance. Non-material exceptions and unavailable empirical validation must be recorded with their implications and limits on use. Passing implementation checks alone does not establish empirical validity.

## 12. Development Roadmap

Preparation for Phase 1 covers the baseline review in §7.3 and the synthetic portfolio design. Resolve the inputs needed by M01, M05 and M06 before implementing the generator. Later phases will assess simulation convergence and model-specific tolerances.

| Phase | Development scope | Exit condition |
| --- | --- | --- |
| 0 | Project specification, data dictionary, validation policy and repository setup | Shared design and conventions documented |
| 1 | Rating-based PD, fixed LGD, CCF and synthetic portfolio | Validated common portfolio and reproducible generation |
| 2 | Independent defaults, common simulation and risk measures | Analytical moments and risk measure tests pass |
| 3 | One-factor, multi-factor and Vasicek/ASRF | Marginal, dependence and analytical benchmark checks completed |
| 4 | Merton, logistic regression and hazard rates | Model-specific estimation and validation documented with data limitations disclosed |
| 5 | Stochastic LGD, PD–LGD dependence and CreditRisk+ | Severity checks and loss-distribution benchmarks completed |
| 6 | CreditMetrics and fixed-rate bond valuation | Transition, pricing and migration loss checks completed |
| 7 | Basel IRB and concentration analysis | Formula checks and controlled capital comparisons completed |
| 8 | Credit stress testing | Scenario consistency and baseline reconciliation completed |
| 9 | Integrated validation, experiments and final reporting | Reproducible results, limitations and final README documented |

The roadmap prioritizes a working baseline engine before advanced PD models. Model-specific documentation and tests are created incrementally, immediately before or alongside implementation.

## 13. Technical Standards

### 13.1 Planned Repository Structure

```text
Credit-Risk-Modeling-Validation-Framework/
├── docs/
│   ├── project_specification.md
│   ├── data_dictionary.md
│   ├── development.md
│   ├── model_specifications/
│   └── validation_framework.md
├── config/
├── data/
│   ├── raw/
│   ├── reference/
│   ├── synthetic/
│   └── processed/
├── src/credit_risk/
│   ├── data/
│   ├── pd/
│   ├── lgd/
│   ├── ead/
│   ├── portfolio/
│   ├── valuation/
│   ├── risk/
│   ├── capital/
│   ├── stress/
│   └── validation/
├── tests/
├── notebooks/
├── outputs/
├── reports/
├── pyproject.toml
├── .gitignore
└── README.md
```

Create modules in this target layout as they are needed.

### 13.2 Implementation and Reproducibility

- Use Python, NumPy, pandas, SciPy, scikit-learn and/or statsmodels, Matplotlib, and pytest as needed. Record the supported Python version and dependency versions during environment setup.
- Use functions and modules with clear responsibilities. Prefer shared utilities and simple interfaces to unnecessary abstraction. Keep core calculation logic out of notebooks.
- Use English names, code comments, docstrings, and project documentation. Use type hints and explicit input/output contracts for public functions where practical.
- Separate configuration from calculation logic. Validate inputs rather than silently coercing invalid data or clipping values unless the model explicitly requires it.
- Pass an explicit random generator or seed into stochastic routines. Avoid resetting the seed inside simulation batches. Record configuration, seed, data version and code version for reported experiments.
- Use batched simulation where needed to bound memory consumption. Avoid retaining full scenario-by-obligor matrices unless required for diagnostics or allocation.
- Use version control with focused commits. Do not commit credentials, restricted datasets or unnecessarily large generated outputs.

### 13.3 Documentation and Development Workflow

For each model, specify theory and assumptions, define input/output contracts, implement, test, validate, run experiments, interpret results, document limitations, and commit changes.

This specification governs scope and shared conventions. Use `data_dictionary.md` for schemas, `validation_framework.md` for common validation policy, `model_specifications/` for model details and configuration files for executable values. Update related documents and tests whenever a shared contract changes. Resolve conflicts explicitly before treating revised results as comparable.

Model specifications should include purpose, mathematical formulation, assumptions, inputs and outputs, implementation method, validation, experiments, applications, limitations and references. The README remains a concise external overview and will be expanded once meaningful results exist.

## 14. Project Limitations

- Synthetic portfolios cannot reproduce proprietary institution-specific default, recovery or drawdown behavior without calibration data.
- Public datasets may have selection bias, inconsistent default definitions, incomplete histories or nonrepresentative default frequencies.
- Structural, reduced-form, factor and actuarial models rely on distinct simplifying assumptions. No single model is presumed universally superior.
- Tail risk estimates are sensitive to dependence, severity, parameter uncertainty, discretization and finite simulation samples.
- The baseline omits dynamic lending behavior, interim default timing, full cash-flow evolution and many real-world credit mitigants.
- The Basel implementation is educational and limited to selected corporate IRB calculations. The applicable Basel text version, effective date, eligibility rules and parameter treatments must be identified in the IRB model specification. Domestic implementation, supervisory approval, output floors, buffers and institution-wide capital requirements are outside the initial scope.
- Stress scenarios describe conditional outcomes or illustrative parameter shocks. Forecasts require a separately justified and validated forecasting model.

### 14.1 Initial References

- Global Association of Risk Professionals (GARP), [FRM Study Materials](https://www.garp.org/frm/study-materials), Credit Risk Measurement and Management. Individual specifications will record detailed model references.
- Basel Committee on Banking Supervision (BCBS), [Basel Framework — Calculation of RWA for credit risk](https://www.bis.org/committees/bcbs/basel-framework/standard/cre), particularly CRE31 and CRE32. The exact applicable version will be pinned before IRB implementation.

#### U.S. corporate lending references

| Source | Use in the portfolio design | Limit on interpretation |
| --- | --- | --- |
| KeyCorp, [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/91576/000162828026010546/key-20251231.htm), commercial and industrial loans | A bank can serve middle-market and large corporate clients in the same C&I book. | The disclosed portfolio also includes small businesses. It does not establish the proposed segment weights. |
| Regions Financial, [2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1281761/000128176126000019/rf-20251231.htm), Table 9 and commercial lending discussion | Facility types and contractual maturity bands | Reported loan balances include short maturities and differ from modeled EAD. |
| Benson and Onishi (2020), [Are There Competitive Concerns in “Middle Market” Lending?](https://www.federalreserve.gov/econres/notes/feds-notes/are-there-competitive-concerns-in-middle-market-lending-20200810.html), Table 1 | Loan-level commitments and drawn balances in 2018 Q4 for a sales-defined segment | Loan counts cannot identify the number of distinct borrowers. |
| Chodorow-Reich et al. (2022), [Bank liquidity provision across the firm size distribution](https://doi.org/10.1016/j.jfineco.2021.06.035), Table 1 | Borrower counts and commitment sizes by total assets in 2019 Q4 | Commitments span lenders. Asset bands and sales bands classify firms differently. |
| Greenwald, Krainer and Paul (2023), [The Credit Line Channel](https://www.frbsf.org/wp-content/uploads/wp2020-26.pdf), Figure 3.2 | Concentration of unused credit by firm size, 2012 Q3–2019 Q4 | Unused credit shares alone cannot establish a CCF or the EAD mix of this portfolio. |

### 14.2 Open Design Decisions

| Decision | Status |
| --- | --- |
| Rating, default, spread and recovery data sources | Pending access and suitability review |
| Borrower segments and loan eligibility | Confirm the scope in §3.1, size measure, cutoffs and borrower shares. Check the resulting EAD shares separately. |
| Portfolio size and exposure distribution | Review obligor count, facility count distribution, loan sizes, aggregate EAD and concentration together. |
| Facility terms and risk inputs | Specify product mix, utilization, maturities, rating mix, LGD, CCF and any conditional relationships. |
| Industry structure and dependence | Review sector classification and weights. Specify factor loadings in the relevant models. |
| Default definitions, as-of dates and empirical sample designs | Pending data and model specifications |
| Model-specific statistical tolerances and minimum tail precision | Pending validation specifications |
| CreditMetrics horizon valuation and recovery timing convention | Pending model specification |
| CreditRisk+ discretization and recursive numerical method | Pending model specification |
| Basel IRB reference version and eligible corporate subclass | Pending model specification |
| Python environment and exact dependency versions | Initial development environment established and verified. See `docs/development.md`. Exact dependency locking for reference experiments remains pending. |

### 14.3 Revision History

| Version | Date | Description |
| --- | --- | --- |
| 0.1.0 | 2026-12-16 | Initial project specification covering scope, model inventory, architecture, shared conventions, validation principles and development roadmap |
| 0.2.0 | 2026-12-19 | Proposed a U.S. C&I loan portfolio, distinguished evidence from design choices and added review criteria for the provisional baseline. |
