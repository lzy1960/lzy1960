"""Low frequency deformation for the public calendar. All positions are relative to each date."""
from math import sin,cos,pi,hypot,tanh
from random import Random

def smooth(keys, t):
    """Closed Catmull-Rom spline through random control values, continuous at the seam."""
    u=(t%1)*len(keys)
    i=int(u)
    a,b,c,d=(keys[(i+j)%len(keys)] for j in (-1,0,1,2))
    v=u-i
    return b+.5*v*((c-a)+v*((2*a-5*b+4*c-d)+v*(3*(b-c)+d-a)))

def noise(rng,n):
    vals=[rng.uniform(-1,1) for i in range(n)]
    m=sum(vals)/n
    return lambda t:smooth(vals,t)-m

def droplet(p,neighbours):
    # A stable seed for each date keeps existing drops unchanged on refresh.
    rng=Random('tide/'+p['d'])
    centre=3.56+.53*p['r']
    # Two clocks per droplet: slow drift and local pressure change. No global time cue.
    drift_time=rng.uniform(14,24)
    pressure_time=rng.uniform(14,25)
    u,v=noise(rng,12),noise(rng,13)
    pull=noise(rng,10)
    breath=noise(rng,14); fine=noise(rng,19)
    contour=noise(rng,12)
    nearby=[(dx,dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if (p['x']+dx,p['y']+dy) in neighbours]
    # Slight bias along a local axis; no explicit pairs, destinations, or contact schedule.
    ex,ey=rng.choice(nearby) if nearby else (0,0)
    phase=rng.random()
    def position(t):
        bias=pull(t+phase)*.77+.25
        x=1.57*u(t)+ex*bias
        y=1.53*v(t)+ey*bias
        limit=2.32/max(2.32,hypot(x,y))
        return x*limit,y*limit
    def shape(t):
        breath_value=breath(t)+.38*fine(t)+.12*sin(6*pi*t+phase*6)
        a=tanh(1.4*breath_value)
        r=centre+1.86*a
        # Tangential stretch has a small lag; it does not affect the area.
        s=1+.081*contour(t-.018)+.045*fine(t-.012)
        return r*s/7,r/s/7,.23+.17*a+.046*contour(t+.013)
    return drift_time,pressure_time,position,shape
