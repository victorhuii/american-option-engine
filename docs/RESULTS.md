# Numerical validation study

These are hypothetical constant-volatility model values. A residual measures the discrete algebraic solve; it does not bound grid, boundary or model error.

| Grid (space/time) | European value | Analytic error | American policy | American PSOR | Solver difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100 / 100 | 5.53363995 | 0.03988607 | 6.04342212 | 6.04342203 | 9.35e-08 |
| 200 / 200 | 5.56361058 | 0.00991544 | 6.07878280 | 6.07878275 | 5.25e-08 |
| 400 / 400 | 5.57105059 | 0.00247544 | 6.08736395 | 6.08736390 | 4.66e-08 |
| 800 / 800 | 5.57290738 | 0.00061865 | 6.08958630 | 6.08958561 | 6.88e-07 |

Analytic European price: 5.5735260223.

## Independent American lattice

| Steps | American put value |
| --- | ---: |
| 2000 | 6.0899899526 |
| 4000 | 6.0901807150 |

The lattice is a separate convergent numerical approximation, not an exact American-price oracle. Neither lattice convergence nor one finite-difference grid is universal proof of accuracy.

## Repeated solver timing

Three fresh processes per method/grid. Time includes PDE setup and solving; excludes compilation, process launch, JSON serialization and reference calculations. No CPU affinity, randomized execution order or cold-cache control.

| Grid | Policy median (ms) | PSOR median (ms) | Ratio PSOR / policy |
| --- | ---: | ---: | ---: |
| 100 | 0.934 | 3.595 | 3.85 |
| 200 | 3.237 | 10.395 | 3.21 |
| 400 | 12.645 | 36.302 | 2.87 |
| 800 | 49.500 | 206.405 | 4.17 |

## Domain sensitivity

The upper boundary is moved while keeping spatial spacing at one price unit and 400 full time intervals. This separates boundary truncation from a simple change in mesh spacing.

| Upper domain | Space intervals | American value |
| --- | ---: | ---: |
| 400 | 400 | 6.0873639510 |
| 600 | 600 | 6.0873639510 |
| 800 | 800 | 6.0873639510 |

## Limits

- Constant coefficients, continuous yield and a finite spatial domain; no calibrated market prices or executable quotes.
- Only puts, nonnegative rates/yields and positive tenor/volatility within declared bounds are supported.
- A small complementarity residual does not establish small spatial/time discretization or model error.
- Local quadratic Greeks can be inaccurate near the free boundary or poorly resolved payoff; convergence must be checked.
- Exercise frontiers are grid-resolved, not exact continuous optimal boundaries.
- Central convection differences switch to a positive-rate one-sided stencil where necessary; global second-order accuracy is not guaranteed.
- No stochastic volatility, jumps, discrete dividends, transaction costs, calibration, live trading or production pricing certification.

Complete inputs, all repeated timing samples, grid/frontier data and source/environment identities are in `evaluation.json`.
