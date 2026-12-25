import math,re

def header(svg,stats,joined):
    # Append a restrained lower margin to the same canvas. No change to the note or grid.
    svg=svg.replace('height="640"','height="758"').replace('1100 640','1100 758')
    suffix='</g></svg>'
    assert svg.endswith(suffix)
    s=[svg[:-len(suffix)],'<path d="M60 625H1040" stroke="#728fb1" opacity=".25"/>']
    s.append('''<g transform="translate(60 659)" fill="none" stroke="#85d6e5" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M6 3H36Q36 29 21 30Q6 29 6 3ZM21 30V40M11 42H31M6 7H0Q0 19 10 21M36 7H42Q42 19 32 21"/>
    <path d="M21 9L22.8 13.3L27.5 14L24 17L24.9 22L21 19.5L17 22L18 17L14.5 14L19.2 13.3Z" fill="#b5fff1" stroke="none"/></g>''')
    s.append(f'<text x="122" y="690" fill="#e2edf9" font-size="27" font-weight="500">Since {joined[:4]}</text>')
    for x,figure,description,shade in [(418,f'{stats["total"]:,}','Contributions','#a4f7e5'),(670,f'{stats["days"]:,}','Active days','#abdfff'),(923,f'{stats["longest"]} days','Longest streak','#cbbdff')]:
        s.append(f'<g text-anchor="middle"><text x="{x}" y="681" fill="{shade}" font-size="38" font-weight="500" letter-spacing="-1">{figure}</text><text x="{x}" y="715" fill="#b0c3db" font-size="21">{description}</text></g>')
    return ''.join(s)+suffix
# Colours belong to grades, so equal ranks always receive the same material.
COLORS={
 'SSS':('#fff5c4','#ffd15b','#ee6f41'), 'SS':('#fff2ad','#ffbe65','#d65359'),
 'S':('#ffdcc6','#ff9076','#c54c8f'), 'AAA':('#f0dcff','#c18cff','#694add'),
 'AA':('#c4eaff','#72c6ff','#3e63ed'),'A':('#c1fffa','#4bded2','#077da9'),
 'B':('#daf9ff','#84b7ce','#597895'),'C':('#eff3ff','#a5b9d5','#52658f'),
 '?':('#d2e1ed','#869cb5','#485a75')}
def label(row):
    return 'Pull Requests' if row['metric']=='PullRequest' else row['metric']
def cycle(attr, values, seconds):
    seq=';'.join([*values,values[0]])
    return f'<animate attributeName="{attr}" values="{seq}" dur="{seconds:.2f}s" repeatCount="indefinite"/>'

def drift(attr, center, radius, seconds, phase):
    # Overlapping harmonics keep specular reflections local and out of step.
    values=[]
    for k in range(64):
        t=math.tau*k/64
        v=.56*math.sin(3*t+phase)+.32*math.cos(5*t-phase)+.12*math.sin(8*t+phase)
        values.append(f'{center+radius*v:.2f}')
    return cycle(attr,values,seconds)

def ripple(i,back,a):
    from math import sin,cos,tau,exp
    phase=2.4*i+1.8*back
    duration=18.3+1.37*i+back*4.38
    edges=[];beads=[]
    bead_x=28 if i%2 else -28
    # Cubic interpolation keeps both the tangent and the crest continuous.
    for k in range(84):
        t=tau*k/84
        # A local bulge follows the bead until the neck retracts.
        release=(.5+.5*cos(2*t+phase))**5
        def height(x,bulge=True):
            lift=5.2*sin(3*t+phase)+2.7*cos(5*t-phase)
            slip=.35*sin(2*t+phase)+.25*sin(7*t)
            return (83-14*back + 2.3*cos(2*t-phase) + (7+lift*.55)*sin(x*.059+phase+slip+lift*.16)
                    +3.2*cos(.101*x+4*t+phase)+1.9*sin(.135*x-5*t)-10*(x/47)**6
                    - (bulge and not back)*9*exp(-((x-bead_x)/7)**2)*4*release*(1-release))
        beads.append(f'{height(bead_x,False)+6-release*21:.1f}')
        pts=[]
        for x in range(-48,49,8):
            h=height(x)
            slope=(height(x+.1)-height(x-.1))*5
            if pts:
                pts.append(f'C{x-5.33:.1f} {prev:.1f} {x-2.67:.1f} {h-slope*8/3:.1f} {x} {h:.1f}')
            else:pts.append(f'M{x} {h:.1f}')
            prev=h+slope*8/3
        edges.append(''.join(pts)+'V118H-48Z')
    ident='far' if back else 'near'
    bead='' if back else f'''<g transform="translate({bead_x} 0)" opacity="0">
      <animate attributeName="opacity" begin="{1.3+i*.17}s" dur="1s" values="0;1" fill="freeze"/>
      <circle r="3.7" cy="{beads[0]}" fill="url(#air)" stroke="{a}" stroke-width=".85">{cycle('cy',beads,duration)}</circle>
      <circle r="1.1" cx="-1.1" cy="{beads[0]}" transform="translate(0 -1.7)" fill="white">{cycle('cy',beads,duration)}</circle></g>'''
    return bead+f'<path id="{ident}" d="{edges[0]}">{cycle("d",edges,duration)}</path>'

def cup(row,i):
    rank=row['rank'];a,b,c=COLORS[rank]
    letter_size={1:51,2:45,3:34}[len(rank)]
    label_size=19 if len(label(row))>=12 else 21
    y={1:79,2:77,3:73}[len(rank)]
    shell='M-42 28Q-51 28-49 39C-46 71-45 94-16 106Q0 114 16 106C45 94 46 71 49 39Q51 28 42 28Z'
    ears='M-45 44C-55 44-69 38-68 51C-66 69-52 82-34 84M45 44C55 44 69 38 68 51C66 69 52 82 34 84'
    foot='M-14 104C-3 123-15 123-27 129Q-36 135-26 137Q0 139 26 137Q36 135 27 129C15 123 3 123 14 104Z'
    phase=2.39*i+.7
    side=1 if i%2 else -1
    # Interior air pockets terminate below the moving surface.
    bubbles=[]
    for n,(x,r) in enumerate([(-23,2.8),(17,3.9),(-9,1.7),(26,1.4),(8,2.2)]):
        d=4.2+((i*7+n*13)%17)*.27
        start=.93+d*(1-((n*.61+i*.31+.2)%1))
        def rise(attr,seq):
            return f'<animate attributeName="{attr}" begin="{start:.2f}s" dur="{d:.2f}s" values="{seq}" repeatCount="indefinite"/>'
        bubbles.append(f'''<circle opacity="0" cx="{x}" cy="98" r="{r}" fill="url(#air)" stroke="{a}" stroke-opacity=".6" stroke-width=".55">
        {rise("cy","105;99;92;83;72")}{rise("cx",f"{x};{x+2};{x-1};{x-2};{x}")}{rise("opacity","0;.88;.94;.52;0")}</circle>''')
    s=f'''<defs>
    <linearGradient id="metal" x1=".06" y1=".13" x2=".97" y2=".3"><stop stop-color="{b}"/><stop offset=".14" stop-color="{a}"/><stop offset=".33" stop-color="{c}"/><stop offset=".63" stop-color="{b}"/><stop offset=".9" stop-color="{c}"/><stop offset="1" stop-color="{a}"/></linearGradient>
    <linearGradient id="type" x1="0" y1="0" x2=".16" y2="1"><stop stop-color="#fff"/><stop offset=".62" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
    <linearGradient id="rim" x1=".1" y1=".06" x2=".94" y2=".94"><stop stop-color="#fff"/><stop offset=".18" stop-color="{b}"/><stop offset=".5" stop-color="{c}"/><stop offset=".84" stop-color="{b}"/><stop offset="1" stop-color="#fff"/></linearGradient>
    <radialGradient id="glass" cx=".49" cy=".41" r=".65"><stop stop-color="#0b1529"/><stop offset=".52" stop-color="#10203c"/><stop offset=".79" stop-color="{c}" stop-opacity=".5"/><stop offset=".92" stop-color="{b}" stop-opacity=".78"/><stop offset="1" stop-color="{c}"/></radialGradient>
    <radialGradient id="pool" gradientUnits="userSpaceOnUse" cx="14" cy="101" r="53">
    {drift("cx",0,25,16.5+i*.7,phase)}{drift("cy",102,6,13.83+i,phase)}
    <stop stop-color="{a}"/><stop offset=".28" stop-color="{b}"/><stop offset=".79" stop-color="{c}"/><stop offset="1" stop-color="{b}"/></radialGradient>
    <radialGradient id="light" gradientUnits="userSpaceOnUse" cx="{side*41}" cy="53" r="38">
    {drift("cx",side*41,10,20.1+i,phase)}{drift("cy",54,33,18.14+i*.83,phase)}
    <stop stop-color="white"/><stop offset=".32" stop-color="{a}" stop-opacity=".86"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient>
    <radialGradient id="shade"><stop stop-color="#081327" stop-opacity=".98"/><stop offset=".58" stop-color="#081327" stop-opacity=".74"/><stop offset="1" stop-color="#081327" stop-opacity="0"/></radialGradient>
    <radialGradient id="air" cx=".27" cy=".18" r=".85"><stop stop-color="white"/><stop offset=".3" stop-color="{a}" stop-opacity=".42"/><stop offset=".68" stop-color="{c}" stop-opacity=".8"/><stop offset="1" stop-color="{a}" stop-opacity=".6"/></radialGradient>
    <radialGradient id="aura"><stop stop-color="{b}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
    <filter id="blur" filterUnits="userSpaceOnUse" x="-90" y="0" width="180" height="155"><feGaussianBlur stdDeviation="4.2"/></filter>
    <clipPath id="vessel"><path d="{shell}"/></clipPath>

    <clipPath id="water"><use href="#near"/></clipPath>
    </defs>
    <ellipse cy="80" rx="91" ry="82" fill="url(#aura)">{drift('opacity',.66,.31,21.11+i,phase)}</ellipse>
    <ellipse cy="137" rx="55" ry="7" fill="url(#aura)">{drift('rx',48,14,16.5+i*.7,phase)}</ellipse>
    <path d="{ears}" fill="none" stroke="url(#metal)" stroke-width="6"/>
    <path d="{ears}" fill="none" stroke="url(#light)" stroke-width="3"/>
    <path d="M-52 43Q-70 39-68 54M54 43Q69 40 68 51M54 75Q62 69 65 59" fill="none" stroke="{a}" stroke-width="1.45" stroke-linecap="round"/>
    <path d="{foot}" fill="url(#metal)" stroke="url(#rim)" stroke-width="1.5"/>
    <path d="M-23 131Q0 127 23 131M-8 122Q-5 118-7 113" fill="none" stroke="{a}" stroke-width="1.5" stroke-linecap="round"/>
    <path d="{shell}" fill="url(#glass)"/>
    <g clip-path="url(#vessel)">
    <g fill="{c}" fill-opacity=".57" stroke="{b}" stroke-opacity=".76" stroke-width="1.4">{ripple(i,1,a)}</g>
    <g fill="url(#pool)" stroke="{a}" stroke-width="1.5">{ripple(i,0,a)}</g>
    <use href="#near" fill="none" stroke="{b}" stroke-width="4" opacity=".75" filter="url(#blur)"/>
    <use href="#near" fill="none" stroke="url(#light)" stroke-width="2.4"/>
    <g clip-path="url(#water)">{''.join(bubbles)}</g>
    <path d="{shell}" fill="none" stroke="url(#light)" stroke-width="13" opacity=".74" filter="url(#blur)"/>
    <ellipse cy="59" rx="{51 if len(rank)==3 else 39}" ry="32" fill="url(#shade)"/>
    </g>
    <path d="{shell}" fill="none" stroke="url(#rim)" stroke-width="2.2"/>
    <path d="{shell}" stroke="url(#light)" stroke-width="7" opacity=".71" fill="none" filter="url(#blur)"/>
    <path d="{shell}" stroke="url(#light)" stroke-width="3.2" fill="none"/>
    <path d="M-46 35Q-40 31-19 32M-43 41Q-42 53-40 58M17 101Q32 94 37 79" stroke="{a}" stroke-width="2.1" fill="none" stroke-linecap="round" opacity=".9"/>
    <path d="M-38 38Q-14 34 38 36M-14 104Q1 110 14 104" fill="none" stroke="{b}" stroke-width="1.3" opacity=".76"/>
    <ellipse cx="-39" cy="34" rx="4.6" ry="1.8" transform="rotate(-12 -39 34)" fill="white"/>
    <text x="-1" y="{y}" font-size="{letter_size}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="800" font-style="italic" letter-spacing="-1.9" fill="url(#type)" paint-order="stroke" stroke="#09162a" stroke-opacity=".47" stroke-width="1.8">{rank}</text>
    <g transform="translate({-side*42} 26)">
    <circle r="16" fill="url(#aura)">{drift('r',15,8,15.35+i,phase)}</circle>
    <path d="M0 -9Q1 -1 9 0Q1 1 0 9Q-1 1-9 0Q-1 -1 0 -9" fill="#fff">{drift('opacity',.7,.3,15.35+i,phase)}</path></g>
    <text y="172" fill="#e6f1ff" font-size="{label_size}" font-weight="500" letter-spacing="-.52">{label(row)}</text>
    <text y="206" fill="{a}" font-size="26" font-weight="500">{row['score']}</text>'''
    return re.sub(r'(id="|url\(#|href="#)([a-z]+)',lambda m:m[1]+m[2]+str(i),s)
def strip(rows,columns):
    h=230*((len(rows)+columns-1)//columns);w=1100*columns/6
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h}" viewBox="0 0 {w:g} {h}" font-family="Helvetica Neue,Arial,sans-serif" text-anchor="middle" role="img" aria-label="GitHub Trophies">',
       f'<rect width="{w:g}" height="{h}" rx="24" fill="#0b1428"/>']
    for n in range(h//230):
        for j in range(5):
            d='M'+' '.join(f'{x} {n*230+85+10*math.sin(x*.013+j*.23)+(j-2)*6*math.sin(x*.008+1.9):.1f}' for x in range(0,int(w)+1,5))
            s.append(f'<path d="{d}" fill="none" stroke="#72a8f5" stroke-width=".8" opacity=".14"/>')
    for i,r in enumerate(rows):
        s.extend([f'<g transform="translate({w*(i%columns+.5)/columns:.2f} {230*(i//columns)})">',cup(r,i),'</g>'])
    return ''.join(s)+'</svg>'
