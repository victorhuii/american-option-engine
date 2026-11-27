# American Option Engine

**Repository:** https://github.com/victorhuii/american-option-engine  
**Role:** Original C++ numerical implementation, independent validation and reproducible convergence study.  
**Stack:** C++20 standard library, Python reference tools, Make, GitHub Actions. No paid services or hardware.

## Website description

A numerical option-pricing engine that solves European and American put problems with finite differences. It compares two early-exercise algorithms, checks their complementarity residuals, and separates algebraic solver accuracy from grid and model error. An independent analytic formula and binomial lattice provide reference prices, while refinement and domain studies make numerical limitations visible.

![Grid convergence and exercise frontier](assets/numerical-study.png)

[SVG for your website](assets/numerical-study.svg). This is measured numerical output under hypothetical assumptions, not market data or a UI mockup.

## What I built

- A bounded C++20 finite-difference implementation with implicit startup, Crank–Nicolson time stepping, continuous-yield inputs and explicit finite-domain boundaries.
- Policy iteration and projected SOR that stop on the actual discrete complementarity residual; a direct tridiagonal European solver.
- Local quadratic price/Delta/Gamma estimates and a time-dependent, grid-resolved exercise frontier, with numerical limitations documented.
- Independent Python analytic European and recombining-binomial American references, plus nine automated numerical/input test groups run under address and undefined-behavior sanitizers.
- A reproducible refinement, boundary-sensitivity and repeated-timing study with complete inputs, raw measurements and source/environment identities.

## Measured results

For the declared spot/strike 100, rate .05, yield 0, volatility .2 and one-year tenor case, European absolute price error fell from 0.039886 at 100 space/time intervals to 0.000619 at 800. The 800-grid American policy value was 6.089586, compared with 6.090181 from an independent 4,000-step lattice; the lattice itself is a finite approximation.

At 800 intervals, policy iteration and PSOR differed by approximately 0.000000688 in price while satisfying the same normalized residual target. Policy iteration's median runtime was 49.5 ms versus PSOR's 206.4 ms across three fresh processes on the recorded machine (4.17×). Across the four declared grids, the local timing ratio ranged from 2.87× to 4.17×. No universal speedup is claimed.

Moving the upper domain from 400 to 600 and 800 with one-unit spatial spacing did not materially change the displayed baseline price. This is one domain study, not a guarantee for high-volatility/long-tenor cases. A residual near machine precision does not eliminate discretization or financial model error.

## Resume bullets

- Built a C++20 American-put PDE engine with policy iteration, projected SOR, residual diagnostics, grid-based Greeks and exercise-frontier extraction.
- Validated numerical values against independent analytic/binomial references and nine sanitizer-tested regression groups; documented convergence, domain sensitivity and repeated solver timings.

## Demo

```sh
make
build/option --style american --solver policy --grid
build/option --style american --solver psor
build/option --style european
python3 scripts/study.py
```

Outputs include model parameters and solver diagnostics. Invalid inputs, unresolved strike/spot grids, resource-limit violations and solver nonconvergence produce errors.

## Attribution and limits

Original MIT-licensed implementation of established numerical methods. [Reisinger and Witte](https://arxiv.org/abs/1012.4976) describe policy iteration; [Feng, Linetsky, Morales and Nocedal](https://users.iems.northwestern.edu/~nocedal/PDFfiles/ameropt.pdf) provide complementary LCP/PSOR/startup context. Their algorithms/theory are credited; no upstream implementation was copied, no new pricing theory is claimed, and their two-phase solver is not implemented here.

Only puts under constant coefficients, continuous yield, nonnegative rates and positive volatility/tenor are supported. There are no option-chain prices, calibration, calls, negative rates, discrete dividends, jumps, stochastic volatility, transaction costs, brokerage connections or live trading. Greeks/frontiers need their own convergence checks; model outputs are not executable quotes. Read [method](METHOD.md), [full results](RESULTS.md), [machine-readable evidence](evaluation.json), and [scope](../PROJECT_SCOPE.md).
