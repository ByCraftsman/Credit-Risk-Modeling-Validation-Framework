# Credit Risk Modeling and Validation Framework

I started this project to deepen my understanding of corporate credit risk by implementing and testing models in Python. My long-term goal is to make this repository a useful reference for others who want to understand how these models work and what their results mean in practice.

## Development plan

1. **Build a synthetic loan portfolio.** Assign each borrower a one-year probability of default (PD) and each loan facility a loss given default (LGD) and an exposure at default (EAD).
2. **Model portfolio losses.** Compare independent and correlated defaults on the same portfolio to see how default dependence affects the risk of large losses.
3. **Compare models and explore applications.** Study alternative PD and LGD models, credit migration, capital requirements, concentration risk, and stress testing.

The [project specification](docs/project_specification.md) covers the full scope and [development roadmap](docs/project_specification.md#12-development-roadmap).

## Current work

**Phase 1 is underway.** The first milestone is a reproducible [synthetic loan portfolio](docs/synthetic_portfolio_design.md) with 1,000 U.S. corporate borrowers. The EAD calculation is implemented, and the [fixed LGD specification](docs/model_specifications/m05_lgd.md) is available for review.

**Why might drawing USD 10,000 on an existing credit line increase EAD by only USD 5,000?** The [EAD specification](docs/model_specifications/m06_ead.md#21-sensitivities-and-drawdowns) explains the effect of a 50% credit conversion factor. You can follow the same example through the [Python implementation](src/credit_risk/ead.py) and [tests](tests/test_ead.py).

## Further reading

- [Data dictionary](docs/data_dictionary.md) for field definitions and units
- [Validation framework](docs/validation_framework.md) for implementation checks and empirical validation
- [Development guide](docs/development.md) for environment setup and test commands
