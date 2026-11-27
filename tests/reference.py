"""Independent analytic European and recombining-binomial put references."""
import math


def european(spot=100,strike=100,rate=.05,yield_=0,volatility=.2,tenor=1):
    sd=volatility*math.sqrt(tenor);d1=(math.log(spot/strike)+(rate-yield_+.5*volatility**2)*tenor)/sd;d2=d1-sd
    cdf=lambda x:.5*math.erfc(-x/math.sqrt(2));density=math.exp(-.5*d1*d1)/math.sqrt(2*math.pi)
    return dict(value=strike*math.exp(-rate*tenor)*cdf(-d2)-spot*math.exp(-yield_*tenor)*cdf(-d1),delta=-math.exp(-yield_*tenor)*cdf(-d1),gamma=math.exp(-yield_*tenor)*density/(spot*sd))


def binomial(spot=100,strike=100,rate=.05,yield_=0,volatility=.2,tenor=1,steps=2000,american=True):
    if not 2<=steps<=5000:raise ValueError('Reference steps outside 2..5000')
    dt=tenor/steps;log_u=volatility*math.sqrt(dt);up=math.exp(log_u);down=1/up;p=(math.exp((rate-yield_)*dt)-down)/(up-down);discount=math.exp(-rate*dt)
    if not 0<=p<=1:raise ValueError('Tree violates risk-neutral probability bounds')
    values=[max(strike-spot*math.exp((2*j-steps)*log_u),0.) for j in range(steps+1)]
    for level in range(steps-1,-1,-1):
        for j in range(level+1):
            continuation=discount*((1-p)*values[j]+p*values[j+1])
            values[j]=max(continuation,strike-spot*math.exp((2*j-level)*log_u)) if american else continuation
    return values[0]
