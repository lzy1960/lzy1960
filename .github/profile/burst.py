"""Every bubble owns its film and a segmented rim for its entire lifetime.
The film opens from one side. Its original perimeter contracts into beads.
All dimensions here are in the bubble's own coordinates (radius 30).
"""
from math import sin,cos,tau
from random import Random

def n(v):
    return ('%.3f'%v).rstrip('0').rstrip('.')

def pair(x,y):
    return f'{n(x)} {n(y)}'

def timeline(prop, keys, period, origin, kind=''):
    assert keys[0][0]==0 and keys[-1][0]<period
    assert all(a[0]<b[0] for a,b in zip(keys,keys[1:]))
    tag='animateTransform' if kind else 'animate'
    attr=f' type="{kind}"' if kind else ''
    vals=';'.join(str(v) for _,v in keys+[(period,keys[-1][1])])
    times=';'.join(['%.7f'%(t/period) for t,_ in keys]+['1'])
    return (f'<{tag} attributeName="{prop}"{attr} values="{vals}" keyTimes="{times}" '
            f'dur="{period:.7f}s" begin="{origin:.7f}s" repeatCount="indefinite"/>')

def membrane(name,period,origin,breaks,seed,avatar=False):
    # (puncture, reset time, available travel time) are on the parent's clock.
    # Reset only inside the reservoir or at zero scale.
    rng=Random(f'{name}/{seed}')
    direction=rng.uniform(-2.68,-.5)
    def track(prop,initial,make):
        keys=[(0,initial)]
        for at,reset,span in breaks:
            keys.append((at,initial))
            keys.extend((at+dt*span,v) for dt,v in make())
            keys.extend([(reset-.016,keys[-1][1]),(reset,initial)])
        return timeline(prop,keys,period,origin)
    # One advancing cut clips the existing translucent fill and its reflections.
    def cut(y):
        return f'M-36 {n(y)}Q0 {n(y+16)} 36 {n(y)}V62H-36Z'
    clip=track('d',cut(-46),lambda:[(.048,cut(-38)),(.15,cut(-12)),(.275,cut(31))])
    clipid='tear'+name
    defs=f'<defs><clipPath id="{clipid}"><path transform="rotate({n(direction*360/tau+90)})" d="{cut(-46)}">{clip}</path></clipPath></defs>'
    film=f'<g clip-path="url(#{clipid})"><use href="#soap"/></g>'
    # Arc boundaries are shared. No separately spawned particles, flashes or shock rings.
    count=8
    joints=[direction+tau*(i+rng.uniform(-.18,.18))/count for i in range(count)]
    joints.append(joints[0]+tau)
    rim=[]
    for i,(left,right) in enumerate(zip(joints,joints[1:])):
        mid=(left+right)/2
        start=.028+.173*(1-cos(mid-direction))*.5
        close=start+rng.uniform(.104,.146)
        finish=rng.uniform(.795,.99)
        distance=rng.uniform(39,78)
        g=rng.uniform(16,39)
        # The same quadratic path shortens to a round cap before it travels.
        def curve(collapse=0,flight=0):
            h=.5*(right-left)*(1-.996*collapse)
            rad=30+collapse*3
            dx=distance*(1-(1-flight)**2.35)*cos(mid)
            dy=distance*(1-(1-flight)**2.35)*sin(mid)+g*flight**2
            def point(a,r):return pair(r*cos(a)+dx,r*sin(a)+dy)
            return f'M{point(mid-h,rad)}Q{point(mid,rad/cos(h))} {point(mid+h,rad)}'
        path=curve()
        def motion():
            return [(start,path),(close,curve(1))]+[(close+(finish-close)*u,curve(1,u)) for u in (.13,.31,.57,.78,1)]
        w=rng.uniform(7.6,11.9)
        thickness='1.65' if not avatar else '1.35'
        width=track('stroke-width',thickness,lambda:[(start,thickness),(close,n(w)),(close+.1,n(w*.91)),(finish,'0')])
        d=track('d',path,motion)
        hue=rng.choice(['#adfaff','#91f5ff','#d8c4ff','#e0ffff'])
        color=track('stroke', '#adf3ff',lambda:[(start,'#adf3ff'),(close,hue)])
        rim.append(f'<path d="{path}" stroke="#adf3ff" stroke-width="{thickness}">{d}{width}{color}</path>')
    return defs,film,'<g fill="none" stroke-linecap="round">'+''.join(rim)+'</g>'

def floating(x,y,z,delay,seed):
    rng=Random(f'{seed}/{x}')
    spans=[rng.uniform(6.5,10.6) for _ in range(3)]
    period=sum(spans)
    # Start on an empty frame. The final rest interval wraps into the next growth.
    t=3.15
    origin=delay
    keys=[(0,0),(.45,z*.091),(1.26,z*.45),(2.23,z*.82)]
    events=[]
    for i,span in enumerate(spans):
        start=z if not i else end
        end=z*rng.uniform(.78,1.16) if i!=2 else z
        events.append((t,t+.98,.81))
        keys.extend([(t-.2,start),(t,start*1.11),(t+.84,start*1.11),(t+.90,0)])
        rest=rng.uniform(1,2.5)
        if i<2:
            keys.extend([(t+rest,0),(t+3.24,end*.39),(t+span*.74,end*.86)])
        t+=span
    keys.append((period-.001,keys[0][1]))
    scale=timeline('transform',[(t,n(r)) for t,r in keys],period,origin,'scale')
    defs,film,rim=membrane(f'float{x}',period,origin,events,seed)
    return defs+f'<g transform="scale(0)">{scale}{film}{rim}</g>'
