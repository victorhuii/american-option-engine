# American Option Engine

<!-- project-navigation:start -->
[Architecture](docs/ARCHITECTURE.md) · [Design choices](docs/DECISIONS.md) · [Portfolio](docs/PORTFOLIO.md) · [Demo and deployment](docs/DEPLOYMENT.md) · [Recorded demo](https://american-option-engine.pages.dev)
<!-- project-navigation:end -->

A C++20 numerical engine for European and American **put** options under a constant-volatility Black–Scholes model. It compares policy iteration and projected SOR for early exercise, measures complementarity residuals, and validates prices/Greeks against independent references.

Original implementation. No live option quotes, calibration, paid data or brokerage connection. Outputs are hypothetical model values, not executable prices or trading recommendations.

## Run

A C++20 compiler, Make and Python 3.10+ are sufficient. No downloaded runtime packages.

```sh
make
build/option --style american --solver policy
build/option --style american --solver psor
build/option --style european
make test
make sanitize
python3 scripts/study.py
```

Custom hypothetical inputs:

```sh
build/option --spot 120 --strike 100 --rate .04 --yield .03 --volatility .3 --tenor 1 --upper 400 --space 800 --time 800 --grid
```

Rates/yields are continuously compounded annual fractions; tenor is in years; volatility is annualized. `--grid` includes the final value grid and American exercise frontier in JSON. Every result includes its input parameters, mesh, residual, iterations and measured runtime. Input/grid/work limits and solver convergence are enforced; failure exits with an error rather than an unconverged price.

## Numerical design

Finite differences in stock-price space with four backward-Euler half steps replacing the first two time intervals, followed by Crank–Nicolson. Central convection switches to a positive-rate one-sided stencil near nodes where necessary. European systems use a tridiagonal direct solve. American systems solve the discrete obstacle problem using policy iteration or projected SOR, stopping on the actual complementarity residual.

A local quadratic interpolant provides value, Delta and Gamma. Exercise frontiers are sampled grid boundaries. A tiny algebraic residual says the discrete system was solved; it is not a guarantee of pricing/Greek accuracy. Grid resolution, time steps, domain size and model assumptions must be evaluated separately.

See [scope](PROJECT_SCOPE.md), [method](docs/METHOD.md) and the numerical study under `docs/`.

## Verification

Nine test groups check European values/Greeks against a separate analytic formula, American values against a Python binomial lattice, agreement between both LCP algorithms, grid refinement/domain sensitivity, obstacle and monotonicity/convexity properties, exercise-region Greeks, continuation-region finite differences, and invalid inputs/nonconvergence. The same suite runs with address and undefined-behavior sanitizers.

## Recorded numerical study

In the fixed baseline case, European absolute price error fell from 0.039886 on a 100-grid to 0.000619 on an 800-grid. Both American solvers agreed within 0.000000688 at the finest declared grid. [Full results](docs/RESULTS.md), [raw evidence](docs/evaluation.json), and [website/resume material](docs/PORTFOLIO.md).

![Numerical convergence and frontier](docs/assets/numerical-study.png)

## Attribution

Original MIT-licensed code; no upstream implementation was copied. The methods are established numerical-finance techniques, not new financial theory.

- [Reisinger and Witte, On the Use of Policy Iteration as an Easy Way of Pricing American Options](https://arxiv.org/abs/1012.4976): policy iteration for the discrete obstacle problem.
- [Feng, Linetsky, Morales and Nocedal, On the Solution of Complementarity Problems Arising in American Options Pricing](https://users.iems.northwestern.edu/~nocedal/PDFfiles/ameropt.pdf): complementarity/PSOR context and implicit startup motivation. This project does not implement their two-phase solver; its startup uses four half steps across two intervals rather than their illustrated four quarter steps across one.

Supported scope excludes calls, negative rates, zero volatility/tenor, discrete cash dividends, jumps and stochastic volatility. Boundary truncation and Greek error can dominate solver residuals. No production pricing certification is claimed.
