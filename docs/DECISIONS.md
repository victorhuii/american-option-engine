# Design choices

American Option Engine — implementation rationale and tradeoffs.

| Choice | Why it fits this project | Cost or boundary |
| --- | --- | --- |
| Two LCP solvers on the same grid | Separate algorithmic agreement from pricing-model and discretization questions. | Neither solver introduces new pricing theory. |
| Complementarity residual stopping | Check the actual discrete obstacle conditions, not only iterate movement. | A tiny residual does not bound PDE or domain error. |
| Independent references and domain/refinement studies | Compare algebraic correctness, mesh sensitivity and a separate lattice. | Greeks and exercise frontiers remain grid-sensitive approximations. |

## Evidence and scope

Independent analytic/binomial references and repeated solver comparisons. Constant-volatility puts only; no calibrated market quotes, discrete dividends or live pricing service.

Ownership: **Original implementation**. Attribution and source notices remain in the [README](../README.md).

See [architecture](ARCHITECTURE.md) and [portfolio notes](PORTFOLIO.md) for implementation details and existing evidence. This documentation update does not add a new benchmark or training run.
