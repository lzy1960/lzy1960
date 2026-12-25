import burst
"""Elastic timing and common surface lighting for the note and calendar."""
from math import sin,cos,pi,log1p
import random, math
from calendar_motion import draw as calendar

def num(v):return ('%.2f'%v).rstrip('0').rstrip('.')
def pair(a,b):return num(a)+' '+num(b)
def filter_svg(key,r,sharpness,amount):
    # Threshold once on the combined alpha. Lighting sees only the outer contour.
    return f'''<filter id="{key}" x="-15%" y="-35%" width="130%" height="170%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceGraphic" stdDeviation="{r}" result="smooth"/>
    <feColorMatrix in="smooth" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 {sharpness} {-sharpness*.378}" result="surface"/>
    <feGaussianBlur in="surface" stdDeviation="{r*.55}" result="skin"/>
    <feSpecularLighting in="smooth" surfaceScale="{r*1.85}" specularConstant="{amount}" specularExponent="13" lighting-color="#caffff" result="shine"><feDistantLight azimuth="227" elevation="48"/></feSpecularLighting>
    <feComposite in="shine" in2="surface" operator="in" result="sheen"/>
    <feComposite in="surface" in2="skin" operator="out" result="line"/>
    <feColorMatrix in="line" values="0 0 0 0 .55 0 0 0 0 .88 0 0 0 0 1 0 0 0 2.7 0" result="rimlight"/>
    <feComposite in="surface" in2="sheen" operator="arithmetic" k2="1" k3=".68" result="lit"/>
    <feComposite in="rimlight" in2="lit" operator="atop"/>
    </filter>'''
def glass():
    s=[filter_svg('liquidbody',5.1,18,.71)]
    s.append('''<linearGradient id="liquidInk" gradientUnits="userSpaceOnUse" x1="563" x2="1021" y1="132" y2="231"><stop stop-color="#9affea"/><stop offset=".25" stop-color="#0baaca"/><stop offset=".48" stop-color="#0843aa"/><stop offset=".71" stop-color="#6346eb"/><stop offset=".92" stop-color="#ce6cfa"/><stop offset="1" stop-color="#fcc0f1"/></linearGradient>
    <linearGradient id="hazeWave" x1="0" x2="1" y1=".15" y2=".23"><stop stop-color="#1987bc" stop-opacity="0"/><stop offset=".34" stop-color="#269cfa"/><stop offset=".58" stop-color="#2bfbef"/><stop offset=".82" stop-color="#7460ff"/><stop offset="1" stop-color="#ffa6f4"/></linearGradient>
    <linearGradient id="jewel" x1="0" x2="1" y1="0" y2=".14"><stop stop-color="#7cfff2"/><stop offset=".43" stop-color="#19aade"/><stop offset=".71" stop-color="#9970ff"/><stop offset="1" stop-color="#ffc2f8"/></linearGradient>''')
    return ''.join(s)
def sample(prop,values,dur,phase,kind=''):
    # Interpolate evenly sampled fields without introducing an easing stop at every sample.
    tag='animateTransform' if kind else 'animate'
    typ=f' type="{kind}"' if kind else ''
    return f'<{tag} attributeName="{prop}"{typ} values="{";".join(values)}" dur="{num(dur)}s" begin="-{num(phase)}s" repeatCount="indefinite"/>'

def field(x,y,t):
    # Long swells move through the entire drawing, with depth-dependent attenuation.
    return sin(t-.008*x+.003*y)+.34*sin(2*t+.006*x+.008*y+.82)+.13*cos(3*t-.018*x+.37)

def bubbles(seed):
    rng=random.Random(seed)
    fluid=[]; film=[]
    # Each source starts at its meniscus at radius zero. Last column is the initial delay in seconds.
    # A bubble only rises once. The shaded contact profile vanishes when it clears the surface.
    sources=[(681,259,-1,-.49,160,276,31,10.8,.86),(703,235,-.58,-.91,96,308,21,14.9,2.42),
             (943,192,1,-.14,88,139,18,13.7,1.76),(751,119,-1,-.14,101,179,16,16.8,3.73),
             (850,209,-.71,-.7,24,76,9,12.9,4.38),(680,285,-1,-.08,224,207,18,18.1,3.05),
             (934,110,1,-.18,54,85,8,17.6,5.14)]
    for x,y,nx,ny,drift,lift,limit,duration,start in sources:
        duration*=.54
        xy=[];rho=[];neck=[];clear=[];events=[];times=[]
        # Three lifetimes have different thresholds. The source waits after each release.
        for cycle in range(3):
            radius=limit*1.24*rng.uniform(.79,1.16)
            end=rng.uniform(.67,.88)
            driftx=drift*rng.uniform(.75,1.06)
            rise=lift*rng.uniform(.83,1)
            w=rng.uniform(.8,1.4)
            free=(1-end)*duration
            events.append(((cycle+end)*duration,(cycle+1)*duration-.01,min(.8,free*.79)))
            # Extra samples resolve pinch-off and rupture without slowing the ascent.
            samples=sorted(set([1-.05/duration,1-.025/duration]+[i/43 for i in range(44)]+[end*i/100 for i in range(14,44)]+[end+j/duration for j in [-.21,-.08,0,.03,.07,.16,.27,.4]]))
            for i,u in enumerate(samples):
                if cycle>0 and i==0:continue
                times.append((cycle+u)/3)
                t=min(1,u/end)
                q=max(0,(t-.18)/.82)
                expansion=min(1,t/.25)
                grow=.68*(1-(1-expansion)**2)+.32*q
                R=grow*radius
                # Acceleration away from a pinned contact line, followed by terminal rise.
                sep=(R+13)*min(1,(t/.315)**2)
                adv=q*q*(2.04-1.04*q)
                px=x+nx*(sep-5+(driftx-radius-8)*adv)+9*sin(q*6*w)*q
                py=y+ny*(sep-5)-(rise+ny*radius)*q**1.36
                age=(u-end)*duration
                R*=1+.11*max(0,min(1,1+age/.21))**2
                settle=max(0,t-.301)
                wobble=.105*math.exp(-settle*21)*sin(settle*49) if t>.301 else -.055*sin(pi*min(t/.30,1))
                shell=max(.0,min(1,(t-.135)/.17))
                if u>=1-.025/duration: px=x-5*nx;py=y-5*ny;R=0
                xy.append(pair(px,py))
                rho.append(pair(R/30*(1+wobble),R/30*(1-wobble)))
                neck.append(num(R*.89*max(0,1-shell**3)))
                clear.append(num(shell*.95 if R>0 else 0))
        def anim(prop,values,kind=''):
            tag='animateTransform' if kind else 'animate'
            typ=f' type="{kind}"' if kind else ''
            return f'<{tag} attributeName="{prop}"{typ} values="{";".join(values)}" keyTimes="{";".join(format(v,".8f") for v in times)}" dur="{num(duration*3)}s" begin="{start:.7f}s" repeatCount="indefinite"/>'
        move=anim('transform',xy,'translate')
        fluid.extend(['<g>',move,'<circle r="0" fill="'+('#13b5cb' if x<800 else '#7356e3')+'">',anim('r',neck),'</circle></g>'])
        defs,skin,rim=burst.membrane(f'note{x}',duration*3,start,events,seed)
        film.extend([defs,'<g>',move,'<g>',anim('transform',rho,'scale'),'<g opacity="0">',
                     anim('opacity',clear),skin,rim,'</g></g></g>'])
        # Preserve the seeded flight paths from the previous five three-sample particles.
        for _ in range(15):rng.random()
    return ''.join(fluid),''.join(film)

def wave_lines(weeks):
    # Smooth amplitude envelope derived from the visible weeks. It spreads into a staff.
    peak=max(1,max(weeks)); levels=[log1p(w)/log1p(peak) for w in weeks]
    def level(x):
        ix=(x-60)/390*(len(weeks)-1)
        return sum(a*math.exp(-.5*((ix-i)/1.35)**2) for i,a in enumerate(levels))/3.38
    xs=list(range(50,1150,25))
    cache=[level(x) for x in xs]
    def shape(v,t):
        points=[]
        for i,x in enumerate(xs):
            j=min(1,max(0,(x-390)/240));j=j*j*(3-2*j)
            amp=cache[i]
            ym=289+sin((x-60)/65)*12+8.5*field(x,300,t*2)+5*sin(.019*x+3*t)
            yb=263+58*sin((x-351)/104+.1*field(x,210,t))+16*cos((x-340)/50+.14*sin(t))
            width=7+amp*44+5.2*sin(.023*x+2*t)+3*cos(.041*x-3*t)
            local=width*(v*cos(.025*x+field(x,275,t)*1.27+v*.69)+.32*sin(3.2*v+.021*x+t)) + 4*sin(.03*x+t)
            wide=29*v*cos(x/81+.38*sin(t-1.2)+v*.57)+11*sin(x/63+t+v*1.14)
            y=(ym+local)*(1-j)+j*(yb+wide)
            if x<465 and y<269:
                # Keep the strongest crests clear of the subtitle.
                y=269-31*math.tanh((269-y)/31)
            points.append(y)
        return 'M'+pair(xs[0],points[0])+'Q'+' '.join(pair(xs[i],points[i])+' '+pair(xs[i]+12.5,(points[i]+points[i+1])/2) for i in range(1,len(xs)-1))
    s=['<defs><linearGradient id="current"><stop stop-color="#52edde" stop-opacity="0"/><stop offset=".054" stop-color="#65f5e3"/><stop offset=".28" stop-color="#4eb9ff"/><stop offset=".49" stop-color="#69e9ff"/><stop offset=".71" stop-color="#749bff"/><stop offset="1" stop-color="#dd9dff" stop-opacity=".26"/></linearGradient></defs>']
    for i in range(16):
        v=(i-7.5)/7.5
        paths=[shape(v,2*pi*j/44) for j in range(45)]
        anim=sample('d',paths,9.8,0)
        if i in [2,12]:
            s.append(f'<path d="{paths[0]}" stroke="url(#current)" fill="none" filter="url(#blur)" stroke-width="14" opacity=".2">{anim}</path>')
        s.append(f'<path d="{paths[0]}" stroke="url(#current)" fill="none" stroke-width="{1.28 if i%3==0 else .86}" opacity="{.79 if i%3==0 else .39}">{anim}</path>')
    return ''.join(s)
