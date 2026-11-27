import json
import math
import os
from pathlib import Path
import subprocess
import unittest
from reference import european,binomial
ROOT=Path(__file__).resolve().parents[1];BINARY=ROOT/os.environ.get('OPTION_BINARY','build/option')


def run(**kwargs):
    args=[str(BINARY)]
    for key,value in kwargs.items():
        args.append('--'+key.replace('_','-'))
        if value is not True:args.append(str(value))
    result=subprocess.run(args,capture_output=True,text=True,timeout=30)
    if result.returncode:raise ValueError(result.stderr)
    return json.loads(result.stdout)


class OptionTests(unittest.TestCase):
    def test_european_values_and_greeks_against_analytic_reference(self):
        for spot,rate,yield_,volatility,tenor in [(100,.05,0,.2,1),(80,.03,.02,.3,.5),(120,.04,.01,.25,2),(100,.01,.05,.4,.25)]:
            with self.subTest(spot=spot,tenor=tenor):
                actual=run(style='european',spot=spot,rate=rate,**{'yield':yield_},volatility=volatility,tenor=tenor,space=800,time=800)
                expected=european(spot,100,rate,yield_,volatility,tenor)
                self.assertAlmostEqual(actual['value'],expected['value'],delta=.0015);self.assertAlmostEqual(actual['delta'],expected['delta'],delta=.00015);self.assertAlmostEqual(actual['gamma'],expected['gamma'],delta=.00002)

    def test_american_matches_independent_binomial(self):
        for parameters in ({},{'spot':80,'volatility':.3,'tenor':.5},{'spot':120,'yield':.03,'rate':.04,'volatility':.3}):
            actual=run(space=800,time=800,**parameters);reference_args={('yield_' if k=='yield' else k):v for k,v in parameters.items()}
            expected=binomial(steps=2500,**reference_args)
            self.assertAlmostEqual(actual['value'],expected,delta=.003)

    def test_policy_and_psor_solve_same_discrete_problem(self):
        for parameters in ({},{'yield':.04,'volatility':.3,'rate':.02}):
            policy=run(solver='policy',**parameters);psor=run(solver='psor',**parameters)
            self.assertAlmostEqual(policy['value'],psor['value'],delta=2e-6);self.assertAlmostEqual(policy['delta'],psor['delta'],delta=1e-6)
            self.assertLessEqual(psor['maximum_normalized_residual'],1.0001e-10);self.assertLess(policy['total_lcp_iterations'],psor['total_lcp_iterations'])

    def test_grid_bounds_monotonicity_convexity_and_obstacle(self):
        result=run(grid=True);values=result['grid'];strike=100
        for s,v in values:self.assertGreaterEqual(v,max(strike-s,0)-1e-8);self.assertLessEqual(v,strike+1e-8)
        self.assertTrue(all(b[1]<=a[1]+1e-8 for a,b in zip(values,values[1:])))
        self.assertTrue(all(a[1]-2*b[1]+c[1]>=-1e-7 for a,b,c in zip(values,values[1:],values[2:])))
        frontier=result['exercise_frontier'];self.assertEqual(len(frontier),402)
        self.assertTrue(all(0<=s<strike for _,s in frontier));self.assertTrue(all(b[1]<=a[1]+1 for a,b in zip(frontier,frontier[1:])))
        self.assertTrue(-1<=result['delta']<=0);self.assertGreater(result['gamma'],0)

    def test_american_premium_and_zero_interest_no_exercise_benefit(self):
        american=run();euro=run(style='european');self.assertGreater(american['value'],euro['value'])
        self.assertAlmostEqual(run(rate=0)['value'],run(rate=0,style='european')['value'],delta=1e-6)

    def test_grid_refinement_and_domain_sensitivity(self):
        exact=european()['value'];errors=[abs(run(style='european',space=n,time=n)['value']-exact) for n in (100,200,400,800)]
        self.assertTrue(all(b<a for a,b in zip(errors,errors[1:])))
        # Keep spacing fixed when moving the truncated upper boundary.
        values=[run(upper=upper,space=upper,time=400)['value'] for upper in (400,600,800)]
        self.assertLess(max(values)-min(values),1e-5)

    def test_parameter_monotonicity_and_continuation_greeks(self):
        self.assertGreater(run(volatility=.3)['value'],run(volatility=.2)['value']);self.assertGreater(run(tenor=2)['value'],run(tenor=1)['value'])
        center=run();h=.05;up=run(spot=100+h);down=run(spot=100-h)
        self.assertAlmostEqual(center['delta'],(up['value']-down['value'])/(2*h),delta=1e-9);self.assertAlmostEqual(center['gamma'],(up['value']-2*center['value']+down['value'])/h**2,delta=1e-8)

    def test_exercise_region_greeks(self):
        result=run(spot=50);self.assertAlmostEqual(result['value'],50,places=8);self.assertAlmostEqual(result['delta'],-1,places=8);self.assertAlmostEqual(result['gamma'],0,places=8)

    def test_rejected_inputs_and_nonconvergence(self):
        for options in ({'spot':'nan'},{'volatility':0},{'rate':-.01},{'style':'call'},{'space':40.5},{'space':4000,'time':10000},{'upper':100},{'upper':1e7},{'tolerance':0},{'omega':2},{'solver':'other'},{'solver':'psor','max_iterations':1},{'space':'400junk'}):
            with self.subTest(options=options),self.assertRaises(ValueError):run(**options)
