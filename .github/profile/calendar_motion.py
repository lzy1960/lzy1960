"""Build a quietly moving liquid surface for the active dates."""
from stream import droplet

def animate(kind, values, duration):
    tag='animateTransform' if kind else 'animate'
    field=f'attributeName="transform" type="{kind}"' if kind else 'attributeName="opacity"'
    seq=';'.join(values)
    return f'<{tag} {field} values="{seq}" dur="{duration:.3f}s" repeatCount="indefinite"/>'

def compact(x):
    return ('%.2f'%x).rstrip('0').rstrip('.').replace('0.', '.') if abs(x)<1 else ('%.2f'%x).rstrip('0').rstrip('.')

def draw(points,X,Y):
    # The blur/threshold is evaluated once on the full alpha field. Thus only
    # the outer silhouette has a film, even when several nearby drops connect.
    defs='''<defs>
    <filter id="waterline" x="-5%" y="-24%" width="110%" height="148%" color-interpolation-filters="sRGB">
      <feGaussianBlur stdDeviation="2.18" result="lake"/>
      <feColorMatrix in="lake" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 10 -3.57" result="liquid"/>
      <feGaussianBlur in="liquid" stdDeviation="1.1" result="edge"/>
      <feComposite in="liquid" in2="edge" operator="out" result="rim"/>
      <feColorMatrix in="rim" values="0 0 0 0 .65 0 0 0 0 .94 0 0 0 0 1 0 0 0 1.05 0" result="bright"/>
      <feComposite in="bright" in2="liquid" operator="atop" result="film"/>
      <feGaussianBlur in="liquid" stdDeviation="6.4" result="light"/>
      <feColorMatrix in="light" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 .64 0" result="aura"/>
      <feMerge><feMergeNode in="aura"/><feMergeNode in="film"/></feMerge>
    </filter>
    <radialGradient id="volume" cx=".47" cy=".42" r=".63">
      <stop stop-color="#04194c" stop-opacity=".14"/><stop offset=".61" stop-color="#0b1c4c" stop-opacity=".4"/>
      <stop offset=".9" stop-color="#75fffe" stop-opacity=".08"/><stop offset="1" stop-color="#9ffaff" stop-opacity=".02"/>
    </radialGradient>
    <g id="shine">
      <path d="M-4.65 -2.35Q-3.64 -4.65 -1.2 -4.97" stroke="#eeffff" opacity=".89" fill="none" stroke-linecap="round" stroke-width="1.24"/>
      <circle cx=".93" cy="-5" r=".52" fill="white"/>
      <path d="M1.3 5.65Q4.2 5.3 5.32 2.33" fill="none" stroke="#c4fff8" stroke-width=".89" opacity=".78"/>
    </g></defs>'''
    empty=[];water=[];sheen=[]
    active={(p["x"],p["y"]) for p in points if p["n"]}
    palette=['#192e48','#556cbb','#4487d6','#48adda','#38d3db','#59edd5']
    lit=['','#9caeff','#7ecaff','#84eaff','#8dfbef','#adffea']
    for p in points:
        x,y=X(p),Y(p)
        anchor=f'translate({x:.2f} {y:.2f})'
        if not p['n']:
            empty.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.72" fill="#192e48" stroke="#284563" stroke-width=".55"/>')
            continue
        drift,breathing,position,shape=droplet(p,active)
        path=[position(i/86) for i in range(87)]
        profile=[shape(i/96) for i in range(97)]
        move=animate('translate',[compact(u)+' '+compact(v) for u,v in path],drift)
        scale=animate('scale',[compact(a)+' '+compact(b) for a,b,_ in profile],breathing)
        light=animate('',[compact(value) for _,_,value in profile],breathing)
        level=p['l']
        opening=f'<g transform="{anchor}"><g>{move}<g>{scale}'
        water.append(opening+f'<circle r="7" fill="{palette[level]}"/><circle r="7" fill="url(#volume)"/>'
                     f'<circle r="7" fill="{lit[level]}" opacity=".14">{light}</circle></g></g></g>')
        sheen.append(opening+'<use href="#shine"/></g></g></g>')
    return ''.join([defs,*empty,'<g filter="url(#waterline)">',*water,'</g>',*sheen])
