# American Option Engine

Original C++20 numerical-finance project: European and American **put** prices under a constant-volatility Black–Scholes model with continuous dividend yield. Add a numerical PDE/free-boundary capability distinct from the existing research, risk, feed and matching projects.

Deliver finite differences with Rannacher startup/Crank–Nicolson time stepping, two complementarity solvers (projected SOR and policy iteration), direct European tridiagonal solves, residual diagnostics, grid-derived Delta/Gamma, a grid-resolved exercise frontier, and convergence/domain-sensitivity evidence. Validate European values/Greeks against an independently implemented analytic formula and American values against a separate Python binomial lattice. Compare both LCP algorithms on identical grids.

No options-chain ingestion, empirical volatility calibration, trading recommendation, exchange prices, broker integration or live orders. Constant rate/yield/volatility, positive tenor/volatility, nonnegative rates/yields; no discrete cash dividends, calls, jumps, stochastic volatility or negative rates. Quotes are model values, not executable prices. Grid and truncated-domain error must remain explicit; a small algebraic residual does not bound pricing error.

Fixed study: spot/strike=100, rate=.05, yield=0, volatility=.2, tenor=1 year; grid sizes 100/200/400/800 with equally many full time intervals; domain upper bound 400. Compare independent binomial levels 2000/4000, domain bounds 400/600/800 at comparable spatial spacing, and an additional continuous-yield case. Report all results, runtimes and residuals without claiming universal convergence order or production speed.
