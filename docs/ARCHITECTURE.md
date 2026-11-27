# Architecture

European and American put PDE pricing with policy iteration, projected SOR, Greeks, and grid-error evidence.

## Data flow

```mermaid
flowchart TD
    n0["Bounded constant-coefficient put inputs"]
    n1["Finite differences and implicit startup"]
    n2["European direct or American obstacle solve"]
    n3["Quadratic Greeks and grid frontier"]
    n4["Independent references and refinement study"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
```

## Source map

- [src/option.cpp](../src/option.cpp)
- [tests/reference.py](../tests/reference.py)
- [scripts/study.py](../scripts/study.py)

## Evidence and boundaries

Independent analytic/binomial references and repeated solver comparisons. Constant-volatility puts only; no calibrated market quotes, discrete dividends or live pricing service.

See [setup and recorded results](../README.md), [design choices](DECISIONS.md), and [portfolio notes](PORTFOLIO.md).
