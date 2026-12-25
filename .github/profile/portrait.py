"""An immutable portrait beneath a moving free surface. All motion is native SVG."""
import burst
from math import cos,sin,tau,tanh
from random import Random
from surface import sample,pair,num
from stream import smooth,noise

def frames(n,fn):
    values=[fn(i/n) for i in range(n)]
    return values+[values[0]]

def skin():
    # A closed field of local pressure changes. No travelling phase or rotation.
    rng=Random(1805)
    controls=[noise(rng,rng.randrange(14,23)) for _ in range(12)]
    def contour(t):
        offsets=[fn(t) for fn in controls]
        mean=sum(offsets)/len(offsets)
        points=[]
        for i in range(40):
            a=tau*i/40
            v=smooth(offsets,i/40)-mean+.26*sin(5*a+1.9*cos(tau*7*t))+.22*cos(3*a+2*sin(tau*5*t))
            r=151.5+14.8*tanh(1.68*v)
            points.append((r*cos(a),r*sin(a)))
        def mid(i):
            a,b=points[i-1],points[i%len(points)]
            return pair((a[0]+b[0])/2,(a[1]+b[1])/2)
        return 'M'+mid(0)+'Q'+' '.join(pair(*p)+' '+mid(i+1) for i,p in enumerate(points))+'Z'
    curves=frames(114,contour)
    return f'<path d="{curves[0]}" fill="url(#tideInk)">{sample("d",curves,19.6,0)}</path>'

def lobes():
    # Adjacent liquid volumes share the same alpha field. No scripted collision frames.
    pieces=[]; mists=[]; defs=[]
    for i,(angle,radius,duration,color) in enumerate([
        (-144,16,16.3,'#27c3ea'),(-45,15,19.2,'#6879ff'),(-8,20,21.7,'#8d67ff'),
        (35,15,17.6,'#ae7bff'),(122,14,18.9,'#3987fa'),(-167,11,20.4,'#19dded')]):
        rng=Random(688+i)
        p,q,s=noise(rng,10+i),noise(rng,7+i),noise(rng,13)
        def position(t):
            a=angle*tau/360+.095*q(t)
            outward=.5+.5*tanh(2.3*(p(t)-.25)+.48*s(t))
            r=132+outward*(63 if i in [0,2,5] else 55)
            return pair(r*cos(a),r*sin(a))
        positions=frames(132,position)
        sizes=frames(132,lambda t:num(radius*(.91+.22*s(t)+.12*q(t))))
        # Offset the motion, film and rupture together. The initial radial
        # displacement starts inside the portrait and runs only on first load.
        wait=(1.64,2.37,0,.3,1.9,1.08)[i]
        phase=(duration-wait)%duration
        motion=sample("transform",positions,duration,phase,"translate")
        enter=(.82,1.56,1.28,2.88,2.26,1.79)[i]
        opening=(f'<g transform="scale(.59)"><animateTransform attributeName="transform" type="scale" '
                 f'begin="{enter}s" dur="1.65s" values=".59;1" calcMode="spline" '
                 'keySplines=".34 0 .36 1" fill="freeze"/>')
        # Only lobes with a long, clear detachment can rupture. The other
        # pressure peaks still return to the moving reservoir as before.
        detach={0:(1.24,3.14),1:(8.12,10.94),5:(2.83,4.08)}
        if i in detach:
            at,reset=detach[i]
            name=f'bead{i}'
            clip,_,rim=burst.membrane(name,duration,-phase,[(at,reset,.78)],688+i,True)
            defs.append(clip)
            scale=sample('transform',[num(float(v)/30) for v in sizes],duration,phase,'scale')
            place=opening+'<g>'+motion+'<g>'+scale
            pieces.append(place+f'<g clip-path="url(#tear{name})"><circle r="30" fill="{color}"/></g></g></g></g>')
            # Keep the thinning rim in the same moving coordinate frame as the globe.
            # When the torn film reforms, its center is already inside the reservoir.
            show=burst.timeline('opacity',[(0,0),(at-.45,0),(at-.18,.9),(at+.8,1),(at+.86,0)],duration,-phase)
            mists.append(place+'<g opacity="0">'+show+rim+'</g></g></g></g>')
            continue
        pieces.append(opening+f'<g>{motion}<circle r="{sizes[0]}" fill="{color}">{sample("r",sizes,duration,phase)}</circle></g></g>')
    return ''.join(defs),''.join(pieces),''.join(mists)

def frame(avatar):
    clips,body,rims=lobes()
    def energy(seed,base,amplitude,period):
        fn=noise(Random(seed),16)
        return sample('opacity',frames(96,lambda t:num(base+amplitude*tanh(1.7*fn(t)))),period,0)
    return f'''<g transform="translate(820 183)">
    <defs>
      <clipPath id="avatarCut"><circle r="135"/></clipPath>
      <radialGradient id="portraitEdge">
        <stop offset=".84" stop-color="#193f9f" stop-opacity="0"/>
        <stop offset=".95" stop-color="#469cff" stop-opacity=".15"/>
        <stop offset="1" stop-color="#adf6ff" stop-opacity=".58"/>
      </radialGradient>
      <linearGradient id="tideInk" gradientUnits="userSpaceOnUse" x1="-150" y1="-80" x2="154" y2="58">
        <stop stop-color="#31e4f2"/><stop offset=".28" stop-color="#2278f1"/><stop offset=".68" stop-color="#454dda"/><stop offset="1" stop-color="#ba76ff"/>
      </linearGradient>
      <radialGradient id="mistInk"><stop stop-color="#50efff" stop-opacity=".86"/><stop offset="1" stop-color="#1389ff" stop-opacity="0"/></radialGradient>
      <radialGradient id="mistOrchid"><stop stop-color="#e797ff" stop-opacity=".86"/><stop offset="1" stop-color="#8947ff" stop-opacity="0"/></radialGradient>
      <filter id="tideSurface" filterUnits="userSpaceOnUse" x="-241" y="-220" width="482" height="440" color-interpolation-filters="sRGB">
        <feGaussianBlur stdDeviation="6.1" result="field"/>
        <feColorMatrix in="field" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 17 -6.2" result="mass"/>
        <feGaussianBlur in="mass" stdDeviation="2.8" result="soft"/>
        <feComposite in="mass" in2="soft" operator="out" result="edge"/>
        <feColorMatrix in="edge" values="0 0 0 0 .69 0 0 0 0 .97 0 0 0 0 1 0 0 0 2.2 0" result="rim"/>
        <feSpecularLighting in="field" surfaceScale="11" specularConstant=".97" specularExponent="16" lighting-color="#efffff" result="flash">
          <feDistantLight azimuth="229" elevation="46"/>
        </feSpecularLighting>
        <feComposite in="flash" in2="mass" operator="in" result="white"/>
        <feComposite in="mass" in2="white" operator="arithmetic" k2="1" k3=".83" result="lit"/>
        <feComposite in="rim" in2="lit" operator="atop" result="water"/>
        <feGaussianBlur in="water" stdDeviation="10.5" result="haze"/>
        <feMerge><feMergeNode in="haze"/><feMergeNode in="water"/></feMerge>
      </filter>
    </defs>
    <circle cx="-105" cy="-95" r="123" fill="url(#mistInk)">{energy(13,.6,.39,14.3)}</circle>
    <circle cx="128" cy="49" r="119" fill="url(#mistOrchid)">{energy(71,.65,.33,17.2)}</circle>
    {clips}<g filter="url(#tideSurface)">{skin()}{body}</g>{rims}
    <circle r="137" fill="none" stroke="#05185d" stroke-width="10" filter="url(#silk)" opacity=".63"/>
    <image x="-135" y="-135" width="270" height="270" clip-path="url(#avatarCut)" href="{avatar}"/>
    <circle r="135" fill="url(#portraitEdge)" stroke="url(#rim)" stroke-width="1.35" stroke-opacity=".76"/>
    <g stroke-linecap="round" fill="none">
      <path d="M-126 -55Q-113 -88-83 -108M-74 -114L-70 -116" stroke="#ecffff" stroke-width="3.4">{energy(13,.59,.4,14.3)}</path>
      <path d="M45 130Q94 115 119 69" stroke="#ffd4fe" stroke-width="2.5">{energy(71,.6,.39,17.2)}</path>
      <path d="M-108 82A135 135 0 0 0 -41 130" stroke="#90eaff" stroke-width="1.8"/>
    </g></g>'''
