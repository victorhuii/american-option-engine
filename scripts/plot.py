"""Optional documentation chart: pip install matplotlib; not a runtime dependency."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1];report=json.loads((root/'docs/evaluation.json').read_text());rows=report['refinement'];lattice=report['binomial_reference'][-1]['value']
fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained');grids=[r['grid'] for r in rows]
axes[0].loglog(grids,[r['european_absolute_error'] for r in rows],'-o',color='#286b67',label='European vs analytic')
axes[0].loglog(grids,[abs(r['policy']['value']-lattice) for r in rows],'-o',color='#426795',label='American vs 4,000-step lattice')
axes[0].set_xticks(grids,[str(n) for n in grids]);axes[0].set(title='Fixed-case grid refinement',xlabel='Space intervals = full time intervals',ylabel='Absolute price difference · logarithmic scale');axes[0].legend(frameon=False)
frontier=report['surface']['exercise_frontier'];axes[1].step([p[0] for p in frontier],[p[1] for p in frontier],where='post',color='#286b67');axes[1].set(title='American put · grid-resolved exercise frontier',xlabel='Remaining time (years)',ylabel='Highest resolved exercise stock price')
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2)
fig.suptitle('American Option Engine',fontsize=16);fig.supxlabel('Hypothetical constant-volatility model · grid/lattice approximations · no calibrated market quotes',fontsize=9)
out=root/'docs/assets';out.mkdir(exist_ok=True,parents=True);fig.savefig(out/'numerical-study.png',dpi=160);fig.savefig(out/'numerical-study.svg')
