"""Frozen hypothetical convergence and solver-comparison study."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tests'))
from reference import european,binomial


def run(**kwargs):
    args=[str(ROOT/'build/option')]
    for key,value in kwargs.items():
        args.append('--'+key.replace('_','-'))
        if value is not True:args.append(str(value))
    return json.loads(subprocess.run(args,capture_output=True,text=True,check=True).stdout)


def markdown(report):
    rows=['# Numerical validation study','','These are hypothetical constant-volatility model values. A residual measures the discrete algebraic solve; it does not bound grid, boundary or model error.','','| Grid (space/time) | European value | Analytic error | American policy | American PSOR | Solver difference |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in report['refinement']:
        rows.append(f"| {r['grid']} / {r['grid']} | {r['european']['value']:.8f} | {r['european_absolute_error']:.8f} | {r['policy']['value']:.8f} | {r['psor']['value']:.8f} | {r['solver_value_difference']:.3g} |")
    rows.extend(['',f"Analytic European price: {report['analytic_reference']['value']:.10f}.",'','## Independent American lattice','','| Steps | American put value |','| --- | ---: |'])
    for r in report['binomial_reference']:rows.append(f"| {r['steps']} | {r['value']:.10f} |")
    rows.extend(['','The lattice is a separate convergent numerical approximation, not an exact American-price oracle. Neither lattice convergence nor one finite-difference grid is universal proof of accuracy.','','## Repeated solver timing','','Three fresh processes per method/grid. Time includes PDE setup and solving; excludes compilation, process launch, JSON serialization and reference calculations. No CPU affinity, randomized execution order or cold-cache control.','','| Grid | Policy median (ms) | PSOR median (ms) | Ratio PSOR / policy |','| --- | ---: | ---: | ---: |'])
    for r in report['timing']:rows.append(f"| {r['grid']} | {r['policy_median_seconds']*1000:.3f} | {r['psor_median_seconds']*1000:.3f} | {r['ratio']:.2f} |")
    rows.extend(['','## Domain sensitivity','','The upper boundary is moved while keeping spatial spacing at one price unit and 400 full time intervals. This separates boundary truncation from a simple change in mesh spacing.','','| Upper domain | Space intervals | American value |','| --- | ---: | ---: |'])
    for r in report['domain_sensitivity']:rows.append(f"| {r['upper']} | {r['space_intervals']} | {r['value']:.10f} |")
    rows.extend(['','## Limits','',*['- '+s for s in report['limits']],'','Complete inputs, all repeated timing samples, grid/frontier data and source/environment identities are in `evaluation.json`.'])
    return '\n'.join(rows)+'\n'


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'docs');a=p.parse_args()
    analytic=european();refinement=[];timing=[]
    for n in (100,200,400,800):
        e=run(style='european',space=n,time=n);policy=run(solver='policy',space=n,time=n);psor=run(solver='psor',space=n,time=n)
        refinement.append(dict(grid=n,european=e,european_absolute_error=abs(e['value']-analytic['value']),policy=policy,psor=psor,solver_value_difference=abs(policy['value']-psor['value'])))
        samples={solver:[run(solver=solver,space=n,time=n) for _ in range(3)] for solver in ('policy','psor')}
        medians={k:statistics.median(x['elapsed_seconds'] for x in v) for k,v in samples.items()}
        timing.append(dict(grid=n,samples=samples,policy_median_seconds=medians['policy'],psor_median_seconds=medians['psor'],ratio=medians['psor']/medians['policy']))
        print('validated grid',n,flush=True)
    lattice=[dict(steps=n,value=binomial(steps=n)) for n in (2000,4000)]
    domain=[dict(upper=upper,**run(upper=upper,space=upper,time=400)) for upper in (400,600,800)]
    extra=dict(parameters=dict(spot=120,strike=100,rate=.04,yield_=.03,volatility=.3,tenor=1),finite_difference=run(spot=120,rate=.04,**{'yield':.03},volatility=.3,space=800,time=800),binomial=binomial(spot=120,rate=.04,yield_=.03,volatility=.3,steps=2500))
    report=dict(schema_version=1,created_at=datetime.now(timezone.utc).isoformat(),hypothetical=True,source_sha256=hashlib.sha256((ROOT/'src/option.cpp').read_bytes()).hexdigest(),binary_sha256=hashlib.sha256((ROOT/'build/option').read_bytes()).hexdigest(),reference_sha256=hashlib.sha256((ROOT/'tests/reference.py').read_bytes()).hexdigest(),environment=dict(platform=platform.platform(),python=platform.python_version(),compiler=subprocess.run(['c++','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]),analytic_reference=analytic,refinement=refinement,binomial_reference=lattice,timing=timing,domain_sensitivity=domain,continuous_yield_case=extra,surface=run(grid=True,space=800,time=800),limits=['Constant coefficients, continuous yield and a finite spatial domain; no calibrated market prices or executable quotes.','Only puts, nonnegative rates/yields and positive tenor/volatility within declared bounds are supported.','A small complementarity residual does not establish small spatial/time discretization or model error.','Local quadratic Greeks can be inaccurate near the free boundary or poorly resolved payoff; convergence must be checked.','Exercise frontiers are grid-resolved, not exact continuous optimal boundaries.','Central convection differences switch to a positive-rate one-sided stencil where necessary; global second-order accuracy is not guaranteed.','No stochastic volatility, jumps, discrete dividends, transaction costs, calibration, live trading or production pricing certification.'])
    a.output.mkdir(exist_ok=True,parents=True);(a.output/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');(a.output/'RESULTS.md').write_text(markdown(report));print(a.output/'RESULTS.md')
if __name__=='__main__':main()
