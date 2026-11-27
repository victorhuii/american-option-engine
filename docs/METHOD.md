# Numerical conventions

The state variable S is stock price and τ is remaining time in years. The put payoff is max(K−S,0). Coefficients are fixed: annual continuously compounded rate r, continuous dividend yield q and annualized volatility sigma. There are no cash-dividend jump dates.

## Grid and operator

Use a uniform stock-price grid from zero to an explicitly chosen upper domain. The terminal payoff is the initial condition at τ=0. The European lower boundary is K exp(−rτ), the American lower boundary is K for the supported nonnegative rates, and the upper put value is approximated as zero. The zero upper condition is a finite-domain approximation and must be moved outward in a domain study.

The generator is `.5*sigma²*S²*V_SS + (r−q)*S*V_S − r*V`. Central spatial differences give nonnegative off-diagonal rates when diffusion dominates convection. Otherwise a one-sided derivative adds convection to the appropriate positive jump rate. This preserves the needed tridiagonal sign structure for the implicit matrix, but sacrifices local second-order spatial consistency at those nodes.

Four backward-Euler half steps replace the first two full time intervals, damping the nonsmooth payoff before Crank–Nicolson. Thus N full intervals become N+2 actual solves. Rannacher-style startup does not make every mesh monotone or guarantee a universal convergence order. The implicit matrix has nonpositive off-diagonals; the Crank–Nicolson right-hand matrix need not be nonnegative for every permitted grid/time combination.

Boundary contributions include both old and new lower values under the theta scheme. European problems use Thomas elimination. Pivot, input, mesh and work limits are checked.

## American obstacle solve

At a time step, solve `v>=payoff`, `A*v>=b`, and pointwise complementarity. The implemented stopping residual is `max(abs(min(A*v−b, v−payoff)))/K`. A small iterate change alone is insufficient: a stalled or simply projected continuation solution may not solve the LCP.

Policy iteration chooses, row by row, between the PDE row and the identity/payoff row according to which slack is smaller; it then solves the selected tridiagonal system. Ties select the PDE row. Projected SOR sweeps in place with relaxation omega and projects onto payoff after each component update. Both warm-start from the previous time solution and stop on the same normalized residual. The maximum iteration count and cumulative residual-node evaluation budget produce visible failures rather than fabricated convergence.

The residual measures the computed discrete problem, not distance to an exact continuous American price. No new theoretical convergence/complexity result is claimed for this implementation.

## Interpolation, Greeks and frontier

A quadratic through the nearest three stock-grid values supplies price, Delta and Gamma. The quoted Greeks are derivatives of that local interpolant, which is checked by a small spot perturbation staying in the same interpolation neighborhood. This check does not establish convergence of Greeks to the model's exact derivatives. Near an exercise boundary, local smoothness and a coarse grid can make Gamma particularly sensitive.

The frontier at each time step is the highest positive-payoff grid node satisfying the obstacle within ten times the algebraic tolerance. Zero denotes that no such node was resolved. It is a grid estimate in remaining-time coordinates, not an exact exercise prescription. All reported grid nodes are hypothetical model states.

## Independent references and error evidence

European put values/Delta/Gamma use a separate Python closed form. American prices use a separate recombining Cox–Ross–Rubinstein-style lattice with early exercise at every lattice date. The finite lattice is another numerical approximation, not an exact oracle. Refinement, solver agreement, domain movement, continuous-yield cases and simple no-arbitrage properties provide complementary checks.

The study holds the pricing assumptions fixed while refining grid/time intervals; it moves upper boundaries with comparable spacing to isolate truncation effects. Timing includes native PDE setup/solve and excludes compilation, process launch and JSON output. Repeated measurements are local, sequential and uncontrolled for cache/CPU affinity; no universal performance ratio is claimed.

For financial use, model risk and calibration uncertainty would require separate work. This educational project contains neither market calibration nor execution.
