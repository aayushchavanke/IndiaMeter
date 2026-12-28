# Contributing to IndiaMeter

IndiaMeter is an evidence-first public-interest data project. Contributions should improve reproducibility, transparency and public usefulness.

## Before submitting a dataset

Include:
- Publisher and original dataset URL.
- Exact release/version and publication date.
- Reference period and geographic resolution.
- Licence and redistribution terms.
- Data dictionary, units, denominator and target population.
- Survey design and uncertainty details where relevant.
- Known breaks, limitations and comparability issues.

## Data rules

- Never submit personally identifiable health or household data.
- Do not convert missing data to zero.
- Do not infer district values from state/national averages.
- Do not present a modelled estimate as observed data.
- Do not claim causality from correlation.
- Keep official and experimental index values separate.

## Code contributions

- Use TypeScript strict mode in the web app.
- Add tests for transformations and geography matching.
- Document new environment variables.
- Never commit secrets, raw restricted microdata or large unlicensed datasets.
- Include accessible labels and table alternatives for visualisations.

## Review

Dataset and methodology changes require review before publication. A successful build does not make an indicator statistically valid.
