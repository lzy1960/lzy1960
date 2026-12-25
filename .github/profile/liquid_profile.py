"""Self-contained, passive SVG artwork. All motion is declarative."""
import random, math, re
import surface, portrait, burst
from math import sin,cos,pi
bubble_seed=807
def f(v):
    return ('%.3f'%v).rstrip('0').rstrip('.')
def tween(prop,vals,d=6,begin=0,keys=None,mode='',ease=False):
    vals=[str(v) if isinstance(v,str) else f(v) for v in vals]
    tag='animateTransform' if mode else 'animate'
    extra=f' type="{mode}"' if mode else ''
    if keys:extra+=' keyTimes="'+';'.join(f(t) for t in keys)+'"'
    if ease:extra+=' calcMode="spline" keySplines="'+';'.join(['.42 0 .58 1']*(len(vals)-1))+'"'
    return f'<{tag} attributeName="{prop}" values="{";".join(vals)}" dur="{f(d)}s" begin="{f(begin)}s" repeatCount="indefinite"{extra}/>'
def transform(kind,*args,**kw):return tween('transform',*args,mode=kind,**kw)
def stroke(d,c,w,o=1,attr=''):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}" stroke-linecap="round" {attr}/>'
def circle(x,y,r,fill,extra=''):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" {extra}/>'
def ink(x,y,txt,size,color,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{txt}</text>'
def defs():
    return '''<defs>
    <linearGradient id="bg" x1=".1" y1=".1" x2=".92" y2=".7"><stop stop-color="#0d1b33"/><stop offset=".57" stop-color="#060f22"/><stop offset="1" stop-color="#10112a"/></linearGradient>
    <linearGradient id="name"><stop stop-color="#fff"/><stop offset=".62" stop-color="#d3f7ff"/><stop offset="1" stop-color="#abcbff"/></linearGradient>
    <linearGradient id="sea" x1="0" y1="0" x2="1" y2=".35"><stop stop-color="#66ffe4"/><stop offset=".43" stop-color="#64d9ff"/><stop offset=".78" stop-color="#8b8afa"/><stop offset="1" stop-color="#f4b2ff"/></linearGradient>
    <linearGradient id="rim" x1=".1" y1=".05" x2=".95" y2=".86"><stop stop-color="#e2ffff"/><stop offset=".22" stop-color="#51f9f1"/><stop offset=".47" stop-color="#7186ed"/><stop offset=".73" stop-color="#ebcaff"/><stop offset="1" stop-color="#778eff"/></linearGradient>
    <radialGradient id="aura"><stop stop-color="#46f8fd" stop-opacity=".45"/><stop offset="1" stop-color="#168bed" stop-opacity="0"/></radialGradient>
    <radialGradient id="dusk"><stop stop-color="#7658ff" stop-opacity=".44"/><stop offset="1" stop-color="#653cd7" stop-opacity="0"/></radialGradient>
    <radialGradient id="bubble" cx=".49" cy=".47" r=".54"><stop stop-color="#9befff" stop-opacity=".015"/><stop offset=".58" stop-color="#4597ff" stop-opacity=".09"/><stop offset=".8" stop-color="#659fff" stop-opacity=".26"/><stop offset=".92" stop-color="#5891eb" stop-opacity=".57"/><stop offset="1" stop-color="#a8f8ff" stop-opacity=".68"/></radialGradient>
    <linearGradient id="film" x1=".06" y1=".2" x2=".91" y2=".84"><stop stop-color="#adfff3"/><stop offset=".14" stop-color="#29dedb"/><stop offset=".26" stop-color="#066d96"/><stop offset=".39" stop-color="#074375"/><stop offset=".56" stop-color="#5194ed"/><stop offset=".7" stop-color="#3541aa"/><stop offset=".84" stop-color="#8760e1"/><stop offset="1" stop-color="#ffd1ff"/></linearGradient>
    <radialGradient id="mint" cx=".41" cy=".3" r=".68"><stop stop-color="#076381" stop-opacity=".03"/><stop offset=".67" stop-color="#11b6d7" stop-opacity=".09"/><stop offset=".88" stop-color="#58ffe9" stop-opacity=".79"/><stop offset="1" stop-color="#9eecff" stop-opacity=".09"/></radialGradient>
    <linearGradient id="flow" x1="0" x2=".92" y1=".15" y2="1"><stop stop-color="#96fff4"/><stop offset=".26" stop-color="#19aaf1"/><stop offset=".53" stop-color="#3653e2"/><stop offset=".79" stop-color="#b880ff"/><stop offset="1" stop-color="#fbdeff"/></linearGradient>
    <filter id="pool" x="-8%" width="116%" y="-80%" height="260%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.75"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 13 -6"/></filter>
    <filter id="blur" x="-65%" y="-65%" width="230%" height="230%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="silk" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="3.3"/></filter>
    <filter id="melt" x="-6%" y="-28%" width="112%" height="156%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="2.65"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 14 -5.8"/></filter>
    <clipPath id="cut"><rect width="1100" height="640" rx="26"/></clipPath>
    <g id="soap">
      <circle r="30" fill="url(#bubble)"/>
      <path d="M-25 1Q-23-21-3-25" stroke="#9efffb" stroke-width="4.5" opacity=".54" fill="none" filter="url(#silk)"/>
      <path d="M-22-10Q-19-19-9-22" stroke="#e4ffff" stroke-width="2.7" stroke-linecap="round" fill="none"/>
      <path d="M-5 27Q17 30 26 8" stroke="#e6b2ff" stroke-width="1.8" stroke-linecap="round" opacity=".73" fill="none"/>
      <circle cx="-3.5" cy="-23" r="1.45" fill="white"/>
    </g>
    '''+surface.glass()+'</defs>'
def note():
    # The stems, beam and two plump lobes share a single silhouette.
    outline=('M 741 220 C 752 225 758 222 758 208 C 757 170 747 128 749 112 '
      'C 750 95 757 88 775 84 C 807 78 861 64 890 52 C 918 41 935 53 933 79 '
      'C 931 115 942 159 947 190 C 953 235 918 267 875 265 '
      'C 830 263 821 224 850 201 C 866 188 884 187 899 189 '
      'C 910 191 914 187 911 173 L 904 122 C 902 111 897 109 886 113 '
      'C 854 125 822 130 797 135 C 786 137 783 143 785 155 '
      'C 789 184 797 226 801 252 C 806 293 766 328 723 326 '
      'C 677 324 660 286 682 251 C 695 232 716 216 741 220 Z')
    growth,foam=surface.bubbles(bubble_seed)
    s=[f'<path d="{outline}" fill="url(#sea)" opacity=".26" filter="url(#blur)"/>',
       f'<g filter="url(#liquidbody)"><path d="{outline}" fill="url(#liquidInk)"/>'+growth+'</g>',
       f'<clipPath id="wet"><path d="{outline}"/></clipPath><g clip-path="url(#wet)">',
       '<ellipse cx="737" cy="280" rx="46" ry="27" fill="url(#aura)"/>',
       '<ellipse cx="897" cy="223" rx="69" ry="55" fill="url(#dusk)"/>',
       '<g>',transform('translate',['-3 1','3 6','-3 1'],12.4,-2.3,ease=True)]
    for d,color,width,opacity in [
        ('M703 240Q721 232 731 230T758 129Q739 86 815 99T936 57','#92fef4',17,.68),
        ('M730 210C833 274 741 330 703 307','#004075',21,.79),
        ('M799 132Q816 80 900 92T951 165','#112b90',25,.8),
        ('M910 110Q935 197 916 206C868 183 841 241 876 265','#151772',21,.76),
        ('M836 255Q891 276 920 234','#fba6ff',18,.9),
        ('M805 289Q787 212 777 152','#82eaff',17,.91)]:
        s.append(stroke(d,color,width,opacity,'filter="url(#silk)"'))
    s.append('</g>')
    for d,c,w,alpha in [
        ('M706 236Q720 224 736 227C769 231 768 218 763 180','#aeffff',3.3,.95),

        ('M712 318Q739 325 757 312C815 287 785 234 781 198','#9cffff',2.5,.91),
        ('M699 264Q713 244 730 248','#81f4ff',5,.45),
        ('M711 312Q756 326 782 285','#e3ffff',1.7,.93),
        ('M739 224Q772 229 763 163T768 96Q863 75 890 60','#efffff',2,.85),
        ('M757 115Q755 98 782 95Q846 84 904 58','#c6fffd',4,.8),
        ('M772 160Q766 127 794 126C836 127 891 92 907 108Q915 118 919 155','#75c5ff',2,.94),
        ('M806 116Q891 87 905 72','#76baff',2.5,.56),
        ('M883 66Q922 43 925 75Q925 115 937 170','#e9e2ff',3,.94),
        ('M843 234Q859 195 894 196Q929 208 919 161','#aed8ff',3.2,.9),
        ('M856 218Q874 204 890 210','#aac1ff',4,.52),
        ('M855 246Q875 269 917 244','#ffe5ff',3,.95),
        ('M876 250Q914 258 929 221','#f6c0ff',1.5,.93)]:
        s.append(stroke(d,c,w,alpha))
    for x,y,rx,ry,rot in [(700,247,11,4,-37),(714,238,3,2,-21),(772,99,10,3,-18),(858,213,8,3,-34),(916,66,5,2,35),(745,310,4,2,-8)]:
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#ecffff" transform="rotate({rot} {x} {y})"/>')
    s += ['</g>',foam]
    # Move the surface and the colored ridges together. Coordinates of the
    # light streaks and their clipping contour use the same displacement map.
    def warp(m):
        d=m[1]
        if not d.startswith('M') or 'A' in d or len(d)<16:return m[0]
        coords=re.findall(r'-?[0-9]+(?:[.][0-9]+)?',d)
        if len(coords)%2 or float(coords[0])<600:return m[0]
        def state(t):
            out=[]
            for j in range(0,len(coords),2):
                x,y=map(float,coords[j:j+2])
                out.extend([x+5.8*surface.field(y*1.25,x,t),y+7.4*surface.field(x,y*2.1,t)])
            it=iter(out)
            return re.sub(r'-?[0-9]+(?:[.][0-9]+)?',lambda _:f(next(it)),d)
        return m[0][:-2]+'>'+surface.sample('d',[state(2*pi*j/24) for j in range(25)],8.6,0)+'</path>'
    return re.sub(r'<path d="([^"]+)"[^>]*?/>',warp,''.join(s))
def staff():
    s=[]
    quaver='M-2 6Q5 8 4 -1L2 -25Q1 -33 9 -29C15 -21 30 -22 25 -6Q24 -3 21 -7Q17 -13 11 -12L13 13C14 29 -12 34 -18 22Q-23 9 -2 6Z'
    for x,y,z,rot in [(555,144,.64,-19),(1031,271,.62,14)]:
        s.append(f'<g transform="translate({x} {y}) scale({z}) rotate({rot})"><g>'+surface.sample('transform',[surface.pair(4.3*sin(2*pi*j/24),10.7*surface.field(x,y,2*pi*j/24)) for j in range(25)],8+x%5,0,'translate'))
        s.append(f'<path d="{quaver}" fill="url(#flow)" opacity=".46" filter="url(#silk)"/><path d="{quaver}" fill="url(#film)" stroke="url(#rim)" stroke-width="1.6"/>')
        s.append(stroke('M-13 14Q-10 9 -5 10M6 3Q4 -27 7 -25L17 -19','#c9ffff',2.8,.96))
        s.append(stroke('M-9 25Q5 28 10 16','#fff2ff',1.8,.91))
        s.append('</g></g>')
    for x,y,z,delay in [(1032,93,.47,1.18),(1030,187,.26,3.52),(604,78,.32,2.71),(560,267,.38,4.58),(965,297,.23,5.84)]:
        path=[surface.pair(6*surface.field(x,y,2*pi*j/40),12*surface.field(y,x,2*pi*j/40)) for j in range(41)]
        s.append(f'<g transform="translate({x} {y})"><g>'+surface.sample("transform",path,7+x%6,0,"translate")+burst.floating(x,y,z,delay,bubble_seed)+'</g></g>')
    rng=random.Random(68)
    for _ in range(54):
        x=rng.uniform(485,1080);y=rng.uniform(14,352)
        s.append(circle(x,y,rng.uniform(.4,1.55),'#a4d8ff',f'opacity="{f(rng.uniform(.15,.61))}"'))
    return ''.join(s)
def banner(points,months,cols,period,total,avatar):
    weights=[sum(p['n'] for p in points if p['x']==i) for i in range(cols)]
    X=lambda p:61+978*p['x']/(cols-1)
    Y=lambda p:465+p['y']*19
    s=['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="640" viewBox="0 0 1100 640" font-family="Helvetica Neue,Arial,sans-serif" role="img" aria-label="Storm Lee — liquid notes and GitHub contributions">''',defs(),'<g clip-path="url(#cut)"><rect width="1100" height="640" fill="url(#bg)"/>',
    '<ellipse cx="732" cy="206" rx="278" ry="223" fill="url(#aura)" opacity=".38">'+tween('opacity',[.24,.38,.24],16.2,ease=True)+'</ellipse>',
    '<ellipse cx="931" cy="179" rx="248" ry="212" fill="url(#dusk)" opacity=".35"/>',
    surface.wave_lines(weights),staff(),portrait.frame(avatar),
    '<g transform="translate(654 234) scale(.43) translate(-810 -186)">',note(),'</g>',ink(58,76,'@lzy1960',22,'#82e7e6','font-family="Menlo,Consolas,monospace"'),
    ink(53,177,'Storm Lee',95,'url(#name)','font-family="Georgia,Times New Roman,serif" letter-spacing="-4"'),ink(60,223,'AI Frontend Developer in Shanghai',24,'#c2d2ea'),
    ink(60,411,f'{total:,} contributions',25,'#e7f4ff','font-weight="500"'),ink(1040,410,period,18,'#acbddc','text-anchor="end"')]
    for i,label in months:s.append(ink(round(55+978*i/(cols-1)),442,label,16,'#acbfdc'))
    s.append(surface.calendar(points,X,Y))
    return ''.join(s)+'</g></svg>'
