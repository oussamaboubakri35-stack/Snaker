#!/usr/bin/env python3
"""Hand-made looking lettering from free fonts. Real vector outlines, no plain typed text.

  lettering.py STYLE "WORDS" out.svg [--ink #0b0b0b] [--paper none] [--accent #8fb4ff] [--w 1600]
  lettering.py list                       the styles
  lettering.py sheet "WORDS" out.svg      the same words in every style on one page, to choose with the eyes
  lettering.py fonts folder               download the fonts as .ttf, for running text in a page

From Python:  import lettering as L;  layers = L.make('jump', 'NABEUL')   -> [(path, colour role)], y goes down
Use "|" for a new line.  pip install fonttools uharfbuzz skia-pathops numpy
"""
import os,re,sys,math,unicodedata,urllib.request,urllib.parse
import numpy as np,pathops,uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
CACHE=os.environ.get('LETTERING_FONTS',os.path.expanduser('~/.cache/lettering-fonts'))
# the kit: name -> Google Fonts request (all under the SIL Open Font License or Apache 2.0: free for paid work)
KIT={'guy':'Luckiest Guy','bowlby':'Bowlby One','sniglet':'Sniglet:wght@800','puff':'DynaPuff:wght@700','serif':'Noto Serif Display:ital,wdth,wght@0,62.5,500','serif-i':'Noto Serif Display:ital,wdth,wght@1,62.5,500',
 'pen':'Ephesis','geo':'Urbanist:wght@800','speed':'Archivo:ital,wdth,wght@1,112,900','block':'Gasoek One','loop':'Borel','soft':'Fraunces:opsz,wght,SOFT,WONK@72,380,100,0','gothic':'League Spartan:wght@900',
 'tall':'Anton','hand':'Delicious Handrawn','narrow':'Archivo:wdth,wght@62.5,800','wide':'Archivo:wdth,wght@125,800','poster':'Archivo:wdth,wght@75,900','odd':'Funnel Display:wght@600','vogue':'Cormorant:wght@700',
 'retro':'Oleo Script Swash Caps:wght@700','sign':'WindSong:wght@500','instrument':'Instrument Serif','instrument-i':'Instrument Serif:ital@1'}
def font_file(k):
    os.makedirs(CACHE,exist_ok=True);f=os.path.join(CACHE,k+'.ttf')
    if not os.path.exists(f) or os.path.getsize(f)<2000:
        css=urllib.request.urlopen('https://fonts.googleapis.com/css2?family='+urllib.parse.quote(KIT[k],safe=':@;,+'),timeout=60).read().decode()
        u=re.findall(r'url\((https://fonts\.gstatic\.com[^)]+)\)',css);open(f,'wb').write(urllib.request.urlopen(u[-1],timeout=60).read())
    return f
_F={}
def font(k):
    if k not in _F:
        f=font_file(k);t=TTFont(f);h=hb.Font(hb.Face(hb.Blob.from_file_path(f)));_F[k]=(t,t.getGlyphSet(),h,t['head'].unitsPerEm,t.getGlyphOrder())
    return _F[k]
# ---------- outlines
def glyphs(text,k,size=100,track=0,feat=None):
    """[(Path, advance)] with kerning and joined letters; origin of each path is its place on the line, y goes down"""
    if not text: return []
    t,gs,h,upm,order=font(k);b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(h,b,feat or {'kern':True,'liga':True,'calt':True,'lnum':True});s=size/upm;x=0;o=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        if i.codepoint==0: print(f'! {KIT[k]} has no drawing for a character of "{text}": choose another style',file=sys.stderr)
        P=pathops.Path();gp=P.getPen(glyphSet=gs);gs[order[i.codepoint]].draw(gp);P=aff(P,s,0,0,-s,x+p.x_offset*s,-p.y_offset*s);o.append((P,x,p.x_advance*s));x+=p.x_advance*s+track*size
    return o
def aff(P,a,b,c,d,e,f): return P.transform(a,b,c,d,e,f)
def move(P,x=0,y=0): return aff(P,1,0,0,1,x,y)
def turn(P,deg,cx,cy,sx=1,sy=None):
    sy=sx if sy is None else sy;r=math.radians(deg);a,b,c,d=math.cos(r)*sx,math.sin(r)*sx,-math.sin(r)*sy,math.cos(r)*sy;return aff(P,a,b,c,d,cx-a*cx-c*cy,cy-b*cx-d*cy)
def skew(P,k,y0=0): return aff(P,1,0,k,1,-k*y0,0)
def rise(P,k,x0=0): return aff(P,1,k,0,1,0,-k*x0)
def box(Ps): B=[p.bounds for p in Ps if len(list(p))];return min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B)
def segs(P):
    for v,a in P:
        if v==pathops.PathVerb.MOVE: yield 'moveTo',a
        elif v==pathops.PathVerb.LINE: yield 'lineTo',a
        elif v==pathops.PathVerb.QUAD: yield 'quad',a
        elif v==pathops.PathVerb.CUBIC: yield 'curveTo',a
        elif v==pathops.PathVerb.CLOSE: yield 'closePath',a
def stroke(P,w,cap=pathops.LineCap.ROUND_CAP,join=pathops.LineJoin.ROUND_JOIN,m=3): P.stroke(w,cap,join,m);P.convertConicsToQuads();return P
def union(Ps):
    o=pathops.Path()
    for p in Ps: o=pathops.op(o,p,pathops.PathOp.UNION,fix_winding=True,keep_starting_points=False)
    return o
def minus(a,b): return pathops.op(a,b,pathops.PathOp.DIFFERENCE,fix_winding=True,keep_starting_points=False)
def fat(P,w,sharp=False):
    """the same shape, w thicker on every side"""
    q=stroke(pathops.Path(P),w*2,join=pathops.LineJoin.MITER_JOIN if sharp else pathops.LineJoin.ROUND_JOIN);return union([P,q])
def solid(P):
    """the same shape without its holes"""
    return union(list(P.contours))
def warp(P,fn,step=6):
    """bend a shape: fn(x,y)->(x,y); long lines are cut first so they bend too"""
    o=pathops.Path();pen=o.getPen();cur=None
    for v,a in segs(P):
        if v=='moveTo': cur=a[0];pen.moveTo(fn(*cur))
        elif v=='lineTo':
            n=max(1,int(math.dist(cur,a[0])/step))
            for i in range(1,n+1): pen.lineTo(fn(cur[0]+(a[0][0]-cur[0])*i/n,cur[1]+(a[0][1]-cur[1])*i/n))
            cur=a[0]
        elif v in('quad','curveTo'): _cur(pen,[cur]+list(a),fn,step);cur=a[-1]
        else: pen.closePath()
    return o
def _cur(pen,p,fn,step):
    L=sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1));n=max(3,int(L/step*1.5));t=np.linspace(0,1,n+1)[1:,None];p=np.array(p,float)
    q=(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2] if len(p)==3 else (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
    for a,b in q: pen.lineTo(fn(a,b))
def poly(pts):
    o=pathops.Path();pen=o.getPen();pen.moveTo(tuple(pts[0]));[pen.lineTo(tuple(p)) for p in pts[1:]];pen.closePath();return o
def spark(x,y,r,thin=.13,n=4,turn_=0,tail=None):
    """a star with soft inner corners; tail=(length,direction) pulls one arm out like a comet"""
    P=pathops.Path();pen=P.getPen();pts=[]
    for i in range(n*2):
        a=turn_+i*math.pi/n-math.pi/2;q=r if i%2==0 else r*thin*1.6
        pts.append((x+q*math.cos(a),y+q*math.sin(a)))
    if tail: pts[6 if n==4 else 0]=(x+tail[0]*math.cos(tail[1]),y+tail[0]*math.sin(tail[1]))
    pen.moveTo(pts[0])
    for i in range(0,len(pts),2): pen.qCurveTo(pts[(i+1)%len(pts)],pts[(i+2)%len(pts)])
    pen.closePath();return P
def oval(cx,cy,rx,ry,deg=0): t=np.linspace(0,2*np.pi,73)[:-1];c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg));return poly([(cx+rx*np.cos(a)*c-ry*np.sin(a)*s,cy+rx*np.cos(a)*s+ry*np.sin(a)*c) for a in t])
# ---------- helpers to compose
def pack(Gs,gap,nest=.30,size=100):
    """put letters side by side by their real shape: every letter slides left until it is `gap` from the one before,
    and never goes inside it by more than `nest` of its width (L and T, A and V)"""
    out=[]
    for P in Gs:
        if not len(list(P)): out.append(None);continue
        if not [o for o in out if o is not None]: out.append(move(P,-P.bounds[0]));continue
        last=[o for o in out if o is not None][-3:];prev=union(last);R=last[-1].bounds[2];base=-P.bounds[0]
        if out[-1] is None: out.append(move(P,base+R+.28*size));continue
        wide=fat(prev,abs(gap)) if gap>0 else prev;w0=min(P.bounds[2]-P.bounds[0],last[-1].bounds[2]-last[-1].bounds[0]);hi=prev.bounds[2]+max(gap,0)+.02*size;lo=R-nest*w0
        hit=lambda m:abs(pathops.op(wide,move(P,base+m),pathops.PathOp.INTERSECTION,fix_winding=False,keep_starting_points=False).area)>.6
        st=.05*size;m=hi
        while m-st>lo and not hit(m-st): m-=st
        a_,b_=max(m-st,lo),m
        for _ in range(5):
            c=(a_+b_)/2
            if hit(c): a_=c
            else: b_=c
        out.append(move(P,base+b_+(gap if gap<0 else 0)))
    return [o for o in out if o is not None]
def cut(Ps,g,right_over=True):
    """letters that overlap, separated by a thin line (the next letter lies on top)"""
    o=[]
    for i,p in enumerate(Ps):
        for q in (Ps[i+1:i+3] if right_over else Ps[max(0,i-2):i]): p=minus(p,fat(q,g))
        o.append(p)
    return o
def under(above,below,gap,y):
    """how far down the next line goes so that it just does not touch the line above; never less than y"""
    if not above: return 0
    A=fat(union(above),gap);B=union(below);st=gap*2
    for i in range(60):
        if abs(pathops.op(A,move(B,0,y+i*st),pathops.PathOp.INTERSECTION,fix_winding=False,keep_starting_points=False).area)<.6: break
    return y+i*st
def lines(text): return [l.strip() for l in text.split('|')]
def fit(Ps,w=None,h=None,x=0,y=0):
    b=box(Ps);sx=w/(b[2]-b[0]) if w else h/(b[3]-b[1]);sy=h/(b[3]-b[1]) if h else sx;return [aff(p,sx,0,0,sy,x-b[0]*sx,y-b[1]*sy) for p in Ps]
def shift(Ps,x=0,y=0): return [move(p,x,y) for p in Ps]
J=lambda s,i:np.random.default_rng([sum(map(ord,s)),i])
# ---------- the styles. Each returns [(Path, role)], role = ink, paper or accent; drawn in this order
def jump(t,s=100):
    """fat playful capitals that dance, packed tight (snacks, kids, street food)"""
    o=[];y=0
    for l in lines(t.upper()):
        g=[p for p,_,_ in glyphs(l,'guy',s)];r=J(l,1);q=[]
        for i,p in enumerate(g):
            if not len(list(p)): q.append(p);continue
            b=p.bounds;k=1+.10*(1 if i%2 else -1)*r.uniform(.4,1);p=turn(p,(-1)**i*r.uniform(2,6.5),(b[0]+b[2])/2,(b[1]+b[3])/2,k*1.06,k);q.append(move(p,0,(-1)**i*s*.035))
        q=pack(q,s*.028,size=s);b=box(q);o+=shift(q,-(b[0]+b[2])/2,y-b[1]);y+=b[3]-b[1]+s*.03
    return [(p,'ink') for p in o]
def bubble(t,s=100):
    """inflated letters pressed on each other, a thin line between them and a small shine (toys, sweets, soft products)"""
    o=[];y=0
    for l in lines(t):
        g=[fat(p,s*.006) if len(list(p)) else p for p,_,_ in glyphs(l.upper(),'sniglet',s)];g=[turn(aff(p,.98,0,0,1.16,0,0),(-1)**i*2.2,p.bounds[0],0) if len(list(p)) else p for i,p in enumerate(g)];q=pack(g,-s*.045,size=s);b=box(q);q=cut(q,s*.014)
        t_=q[0].bounds;c=(t_[0]+s*.105,t_[1]+s*.17);sh=oval(c[0],c[1],s*.022,s*.062,14)
        o+=[(move(minus(p,sh) if i==0 else p,-(b[0]+b[2])/2,y-b[1]),'ink') for i,p in enumerate(q)];y+=b[3]-b[1]+s*.015
    return o
def sticker(t,s=100):
    """white bubble letters in one thick dark border (stickers, packs)"""
    o=[];y=0;L=[]
    for l in lines(t):
        g=[fat(p,s*.02) for p,_,_ in glyphs(l,'puff',s)];q=pack(g,-s*.035,size=s);b=box(q);L+=shift(q,-(b[0]+b[2])/2,y);y+=s*.86
    return [(solid(fat(union(L),s*.085)),'ink')]+[(p,'paper') for p in cut(L,s*.012)]
def duo(t,s=100):
    """one quiet word, half upright and half italic, narrow elegant serif. Use * where the italic starts: field*fare"""
    o=[];y=0
    for l in lines(t):
        a,b_=(l.split('*')+[''])[:2] if '*' in l else (l[:len(l)//2],l[len(l)//2:]);A=glyphs(a,'serif',s,-.028);x=(A[-1][1]+A[-1][2] if A else 0)-s*.012;B=glyphs(b_,'serif-i',s,-.03);q=[p for p,_,_ in A]+[move(p,x) for p,_,_ in B];q=[p for p in q if len(list(p))];b=box(q);o+=shift(q,-(b[0]+b[2])/2,y);y+=s*.86
    return [(fat(p,s*.006),'ink') for p in o]
def pen(t,s=100):
    """flowing pen script with a star in place of the dot (beauty, bakery, perfume)"""
    o=[];y=0
    for l in lines(t):
        q=[fat(p,s*.0125) for p,_,_ in glyphs(l,'pen',s) if len(list(p))];q=[skew(p,-.06) for p in q];b=box(q);star=[]
        o+=shift(q,-(b[0]+b[2])/2,y);y+=s*.8
    u=union(o);b=u.bounds;return [(u,'ink'),(spark(b[2]+s*.13,b[1]+s*.10,s*.10,.30,5),'ink')]
def brick(t,s=100):
    """lines cut to the same width, like a stamp; the first word small and bent on top (burgers, food, events)"""
    L=lines(t.upper());small=L[0] if len(L)>2 else None;L=L[1:] if small else L;o=[];y=0;W=s*3
    for l in L:
        g=[p for p,_,_ in glyphs(l,'guy',s)];r=J(l,2);g=[turn(p,(-1)**i*r.uniform(0,2.2),p.bounds[0],0) if len(list(p)) else p for i,p in enumerate(g)];q=fit(pack(g,s*.022,size=s),w=W);b=box(q);h=b[3]-b[1]
        if h>s*1.35: q=fit(q,w=W,h=s*1.35);h=s*1.35
        o+=shift(q,-W/2,y-box(q)[1]);y+=h+s*.05
    if small:
        g=pack([p for p,_,_ in glyphs(small,'guy',s*.42)],s*.02,size=s*.42);b=box(g);cx=(b[0]+b[2])/2;R=s*1.25
        def f(x,y_): a=(x-cx)/R;q=R-y_;return q*math.sin(a),R-q*math.cos(a)-s*.13
        o+=[warp(p,f) for p in g]
    return [(p,'ink') for p in o]
def speed(t,s=100):
    """very heavy italic, letters cut into each other, comet line under it (sport, cars, gym, tech)"""
    o=[];y=0
    for l in lines(t.upper()):
        q=pack([aff(p,1,0,0,1.06,0,0) for p,_,_ in glyphs(l,'speed',s)],-s*.035,size=s);b=box(q);o+=shift(cut(q,s*.011),-(b[0]+b[2])/2,y);y+=s*.8
    b=box(o);w=b[2]-b[0];c=spark(b[2]-w*.10,b[3]+s*.13,s*.17,.16,4,0,(w*.62,math.pi*1.008));return [(minus(p,fat(c,s*.022)),'ink') for p in o]+[(c,'ink')]
def block(t,s=100):
    """wide black blocks, big and small letters mixed, lines locked together (streetwear, records, clubs)"""
    o=[];y=0
    for n,l in enumerate(lines(t)):
        m=''.join(c.lower() if c in 'CItU'.upper() and i%2 else c.upper() for i,c in enumerate(l));G=[p for p,_,_ in glyphs(m,'block',s)];H=max(p.bounds[3]-p.bounds[1] for p in G if len(list(p)));q=[]
        for p in G:
            if len(list(p)): b=p.bounds;k=H/(b[3]-b[1]);p=aff(p,1.34,0,0,k,0,-b[3]*k)
            q.append(p)
        q=pack(q,s*.02,size=s);b=box(q);o+=shift(q,-(b[0]+b[2])/2+(s*.12 if n%2 else 0),y);y+=H+s*.035
    return [(p,'ink') for p in o]
def loop(t,s=100):
    """one thick round line that writes the whole word (cafe, yoga, friendly apps)"""
    o=[];y=0
    for l in lines(t.lower()):
        q=[p for p,_,_ in glyphs(l,'loop',s) if len(list(p))];u=fat(union(q),s*.030);b=u.bounds;o.append(move(u,-(b[0]+b[2])/2,y));y+=s*.95
    return [(p,'ink') for p in o]
def soft(t,s=100):
    """warm round serif, tight lines that touch (syrup, hotel, cosmetics, restaurant)"""
    o=[];y=0
    for l in lines(t):
        q=[p for p,_,_ in glyphs(l,'soft',s,-.045) if len(list(p))];b=box(q);q=[fat(p,s*.005) for p in shift(q,-(b[0]+b[2])/2)];y=under(o[-len(last):] if o else [],q,s*.024,y);o+=shift(q,0,y);last=q;y+=s*.60
    return [(p,'ink') for p in o]
def arch(t,s=100):
    """letters on a bow with a solid black depth (games, comics, sport, sneakers)"""
    q=pack([aff(p,1,0,0,1.12,0,0) for p,_,_ in glyphs(t.upper().replace('|',' '),'gothic',s)],s*.07,.10,s);b=box(q);cx=(b[0]+b[2])/2;W=b[2]-b[0];R=W*1.05
    def f(x,y): a=(x-cx)/R;r=R-y;return r*math.sin(a),R-r*math.cos(a)
    q=[warp(p,f) for p in q];u=union(q);D=pathops.Path();n=26
    bd=fat(u,s*.052,True);D=bd
    for i in range(1,n+1): D=pathops.op(D,move(bd,s*.16*i/n,s*.20*i/n),pathops.PathOp.UNION,fix_winding=True,keep_starting_points=False) if i%2==0 else D
    return [(D,'ink')]+[(p,'paper') for p in q]
def retro(t,s=100):
    """fat brush script going up, two lines hooked together, small word in an oval. Lines: big | small | big"""
    L=lines(t);a=L[0];small=L[1] if len(L)>2 else None;c=L[2] if len(L)>2 else (L[1] if len(L)>1 else None);o=[];W=0
    def ln(l,x,y): q=[p for p,_,_ in glyphs(l,'retro',s) if len(list(p))];return [fat(move(p,x,y),s*.016) for p in q]
    A=union(ln(a,0,0));P=[A]
    if c: B=union(ln(c,s*.42,s*.70));P=[minus(A,fat(B,s*.03)),B]
    if small:
        g=ln(small,0,0);g=fit(g,h=s*.20);b=box(g);bb=box(P);rx=(b[2]-b[0])/2+s*.11;cx,cy=A.bounds[2]+rx+s*.05,-s*.27;g=shift(g,cx-(b[0]+b[2])/2,cy-(b[1]+b[3])/2);ov=oval(cx,cy,rx,s*.17);P=[minus(p,fat(ov,s*.03)) for p in P];o=[(ov,'ink')]+[(q,'paper') for q in g]
    return [(rise(p,-.14),r) for p,r in [(p,'ink') for p in P]+o]
def groove(t,s=100):
    """heavy soft letters climbing, second line under the first (music, podcast, props, kids)"""
    o=[];y=0
    for n,l in enumerate(lines(t)):
        q=pack([aff(p,.92,0,0,1.14,0,0) for p,_,_ in glyphs(l,'bowlby',s)],-s*.012,size=s);q=cut(q,s*.010);b=box(q);cx=(b[0]+b[2])/2;W=b[2]-b[0]
        q=[warp(p,lambda x,y_:(x-cx,(y_*(1+.16*(x-cx)/W))-.13*(x-cx))) for p in q];q=shift(q,(-s*.05 if n==0 else s*.05));y=under(o[-len(last):] if o else [],q,s*.014,y);o+=shift(q,0,y);last=q;y+=s*.72
    return [(p,'ink') for p in o]
def sign(t,s=100):
    """thin signature with long loops (jewellery, wedding, perfume). One to three capitals or a short name"""
    q=[p for p,_,_ in glyphs(t.replace('|',' '),'sign',s,-.06) if len(list(p))];u=union([fat(p,s*.005) for p in q]);return [(u,'ink')]
def clean(t,s=100):
    """quiet geometric capitals, lines of the same width; for small words next to the others"""
    o=[];y=0;W=0
    for l in lines(t.upper()):
        q=[p for p,_,_ in glyphs(l,'geo',s,-.015) if len(list(p))];W=W or box(q)[2]-box(q)[0];q=fit(q,w=W);b=box(q);o+=shift(q,-W/2,y);y+=b[3]-b[1]+s*.10
    return [(p,'ink') for p in o]
# ---------- second family: brand names, posters, tech
def tower(t,s=100):
    """giant capitals, very tall and tight; a second line is written over them by hand in colour. Lines: BIG | hand"""
    L=lines(t);q=pack([aff(p,1,0,0,1.55,0,0) for p,_,_ in glyphs(L[0].upper(),'tall',s)],s*.014,size=s);b=box(q);q=shift(q,-(b[0]+b[2])/2,0);o=[(p,'ink') for p in q]
    if len(L)>1:
        h=[p for p,r in marker(L[1],s)];W=(b[2]-b[0])*.72;h=fit(h,w=W);hb_=box(h);o+=[(p,'accent') for p in shift(h,-W/2-hb_[0]+s*.04,b[3]-hb_[1]-(hb_[3]-hb_[1])*.42)]
    return o
def marker(t,s=100):
    """round felt pen, written by hand in colour; to put over big letters or on a photo"""
    o=[];y=0
    for l in lines(t):
        g=[fat(aff(p,1,0,0,1.18,0,0),s*.020) for p,_,_ in glyphs(l,'hand',s)];r=J(l,3);g=[turn(p,r.uniform(-5,4),p.bounds[0],0,r.uniform(.95,1.10)) if len(list(p)) else p for p in g];q=pack(g,s*.012,size=s);b=box(q);o+=shift(q,-(b[0]+b[2])/2,y);y+=s*.8
    return [(rise(p,-.05),'accent') for p in o]
def deco(t,s=100):
    """narrow straight letters next to very wide round ones, same thickness (hotel, fashion, cinema)"""
    o=[];y=0
    for l in lines(t.upper()):
        g=[]
        for c in l: g.append(glyphs(c,'wide' if c in 'OCGQD' else 'narrow',s)[0][0])
        H=max([p.bounds[3]-p.bounds[1] for p in g if len(list(p))]+[1]);q=pack([aff(p,1.12 if c in 'OCGQD' else 1,0,0,1,0,0) for p,c in zip(g,l)],s*.018,size=s);b=box(q);o+=shift(q,-(b[0]+b[2])/2,y);y+=H+s*.05
    return [(p,'ink') for p in o]
def poster(t,s=100):
    """heavy condensed lines, flush left, nearly touching, like a street poster. Any length"""
    o=[];y=0
    for l in lines(t.upper()):
        q=pack([p for p,_,_ in glyphs(l,'poster',s)],s*.004,size=s);b=box(q);o+=shift(q,-b[0],y);y+=s*.755
    return [(p,'ink') for p in o]
def odd(t,s=100):
    """modern geometric with one strange letter, tight, big round dots (start-up, studio, app)"""
    o=[];y=0
    for l in lines(t):
        q=[p for p,_,_ in glyphs(l,'odd',s,-.035) if len(list(p))];b=box(q);o+=shift(q,-(b[0]+b[2])/2,y);y+=s*.92
    return [(p,'ink') for p in o]
def vogue(t,s=100):
    """thin and thick, slanted round letters, very close (fashion, olive oil, perfume, magazine)"""
    o=[];y=0
    for l in lines(t):
        q=[fat(p,s*.0035) for p,_,_ in glyphs(l,'vogue',s,-.05) if len(list(p))];b=box(q);o+=shift(q,-(b[0]+b[2])/2,y);y+=s*.8
    return [(p,'ink') for p in o]
# our own alphabet: every letter is a centre line (x, y, corner radius), drawn with one pen. w = letter width, height 1
def _bones(c,w):
    r=.36;q=.27;A={'A':[[(0,1),(0,0,r),(w,0,r),(w,1)],[(0,.62,0,1),(w,.62,0,1)]],'B':[[(0,0),(w*.94,0,.24),(w*.94,.5,.24),(w*.3,.5,0,1)],[(w*.3,.5,0,1),(w,.5,.25),(w,1,.25),(0,1),(0,0)]],'C':[[(w,0),(0,0,r),(0,1,r),(w,1)]],
    'D':[[(0,.5,0,1),(0,0),(w,0,r),(w,1,r),(0,1),(0,.5,0,1)]],'E':[[(w,0),(0,0,r),(0,1,r),(w,1)],[(0,.5,0,1),(w*.86,.5,0,1)]],'F':[[(w,0),(0,0,r),(0,1)],[(0,.5,0,1),(w*.86,.5,0,1)]],'G':[[(w,0),(0,0,r),(0,1,r),(w,1,r),(w,.5),(w*.48,.5,0,1)]],
    'H':[[(0,0),(0,1)],[(w,0),(w,1)],[(0,.5,0,1),(w,.5,0,1)]],'I':[[(0,0),(0,1)]],'J':[[(w*.8,0),(w*.8,1,r),(0,1,r),(0,.62,0,1)]],'K':[[(0,0),(0,1)],[(w*.95,0),(w*.30,.5),(w*.95,1)],[(0,.5,0,1),(w*.34,.5,0,1)]],'L':[[(0,0),(0,1,r),(w*.9,1)]],
    'M':[[(0,1),(0,0,r),(w*1.35,0,r),(w*1.35,1)],[(w*.675,0,0,1),(w*.675,1)]],'N':[[(0,1),(0,0,r),(w,0,r),(w,1)]],'O':[[(w/2,0,0,1),(w,0,r),(w,1,r),(0,1,r),(0,0,r),(w/2,0,0,1)]],'P':[[(0,0),(w,0,.29),(w,.60,.29),(0,.60,.36),(0,1)]],
    'Q':[[(w/2,0,0,1),(w,0,r),(w,1,r),(0,1,r),(0,0,r),(w/2,0,0,1)],[(w*.58,.66,0,1),(w*1.04,1.14,0,1)]],'R':[[(0,0),(w,0,.29),(w,.60,.29),(0,.60,.36),(0,1)],[(w*.66,.58,0,1),(w*.99,1)]],'S':[[(w,0),(0,0,.25),(0,.5,.25),(w,.5,.25),(w,1,.25),(0,1)]],
    'T':[[(0,0),(w,0)],[(w/2,0,0,1),(w/2,1)]],'U':[[(0,0),(0,1,r),(w,1,r),(w,0)]],'V':[[(0,0),(w*.5,1),(w,0)]],'W':[[(0,0),(0,1,r),(w*1.35,1,r),(w*1.35,0)],[(w*.675,0),(w*.675,1,0,1)]],'X':[[(0,0),(w,1)],[(w,0),(0,1)]],'Y':[[(0,0),(0,.56,.3),(w,.56,.3),(w,0)],[(w/2,.56,0,1),(w/2,1)]],
    'Z':[[(0,0),(w,0),(0,1),(w,1)]],'0':[[(w/2,0,0,1),(w,0,r),(w,1,r),(0,1,r),(0,0,r),(w/2,0,0,1)],[(w*.34,.66,0,1),(w*.66,.34,0,1)]],'1':[[(0,0),(w*.3,0),(w*.3,1)]],'2':[[(0,0),(w,0,.25),(w,.5,.25),(0,.5,.25),(0,1),(w,1)]],'3':[[(0,0),(w,0,.25),(w,.5,.25),(w*.25,.5,0,1)],[(w*.25,.5,0,1),(w,.5,.25),(w,1,.25),(0,1)]],
    '4':[[(0,0),(0,.62,q),(w,.62)],[(w*.72,.25,0,1),(w*.72,1)]],'5':[[(w,0),(0,0),(0,.45),(w,.45,q),(w,1,q),(0,1)]],'6':[[(w,0),(0,0,q),(0,1,q),(w,1,q),(w,.46,q),(0,.46,0,1)]],'7':[[(0,0),(w,0),(w*.38,1)]],'8':[[(w/2,0,0,1),(w,0,q),(w,1,q),(0,1,q),(0,0,q),(w/2,0,0,1)],[(0,.5,0,1),(w,.5,0,1)]],
    '9':[[(w,.54,0,1),(0,.54,q),(0,0,q),(w,0,q),(w,1)]],'.':[[(0,.99,0,1),(0,1.0,0,1)]],'-':[[(0,.5),(w*.5,.5)]],'&':[[(w,1),(w*.2,.3,.1),(w*.3,0,.14),(w*.72,0,.14),(w*.72,.34,.14),(0,.62,.2),(0,1,.2),(w*.7,1,.3),(w,.62)]]}
    return A.get(c)
def _pen(line,t):
    P=pathops.Path();p=P.getPen();pt=[(a[0],a[1]) for a in line];rad=[a[2] if len(a)>2 else 0 for a in line];n=len(pt)
    def ext(a,b): L=math.dist(a,b);return (a[0]+(a[0]-b[0])/L*t/2,a[1]+(a[1]-b[1])/L*t/2)
    diag=lambda a,b:abs(a[0]-b[0])>1e-6 and abs(a[1]-b[1])>1e-6
    if len(line[0])<4: pt[0]=ext(pt[0],pt[1]) if not diag(pt[0],pt[1]) else tuple(np.add(pt[0],np.subtract(pt[0],pt[1])*.35))
    if len(line[-1])<4: pt[-1]=ext(pt[-1],pt[-2]) if not diag(pt[-1],pt[-2]) else tuple(np.add(pt[-1],np.subtract(pt[-1],pt[-2])*.35))
    p.moveTo(pt[0])
    for i in range(1,n-1):
        a,b,c=map(np.array,(pt[i-1],pt[i],pt[i+1]));r=rad[i]
        if r: r=min(r,np.linalg.norm(a-b)*.999,np.linalg.norm(c-b)*.999);u=b+(a-b)/np.linalg.norm(a-b)*r;v=b+(c-b)/np.linalg.norm(c-b)*r;k=.5523;p.lineTo(tuple(u));p.curveTo(tuple(u+(b-u)*k),tuple(v+(b-v)*k),tuple(v))
        else: p.lineTo(tuple(b))
    p.lineTo(pt[-1]);p.endPath();return stroke(P,t,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,6)
def _orbit(t,s,th,w,tail):
    o=[];y=0
    for l in lines(''.join(c for c in unicodedata.normalize('NFD',t.upper()) if not unicodedata.combining(c))):
        x=0;n=len(l);used=False
        for i,c in enumerate(l):
            B=_bones(c,w)
            if B is None:
                x+=w*.5
                if c!=' ': print(f'! our own alphabet has no "{c}": left out',file=sys.stderr)
                continue
            if c=='R' and tail and not used and i<n-1: B=B[:1]
            u=union([_pen(b,th) for b in B]);band=poly([(-9,-th/2),(9,-th/2),(9,1+th/2),(-9,1+th/2)]);u=pathops.op(u,band,pathops.PathOp.INTERSECTION) if c not in 'Q' else u;b=u.bounds
            if c=='R' and tail and not used and i<n-1:
                used=True;T=pathops.Path();p=T.getPen();p.moveTo((w*.52,.60));p.curveTo((w*.74,.74),(w*.82,1.40),(w*1.55,1.40));p.lineTo((w*2.15,1.40));p.endPath();stroke(T,th,pathops.LineCap.BUTT_CAP);u=union([u,T])
            if c=='O' and tail: u=aff(u,1,0,0,.82,0,-th*.09);u=union([u,poly([(0,1-th/2),(w,1-th/2),(w,1+th/2),(0,1+th/2)])])
            o.append(aff(u,s,0,0,s,(x-b[0])*s,y));x+=b[2]-b[0]+th*.62
        bb=box(o[-sum(1 for c in l if _bones(c,w)):]);k=sum(1 for c in l if _bones(c,w));o[-k:]=shift(o[-k:],-x*s/2,0);y+=s*(1.34+(.42 if tail else 0))
    return [(p,'ink') for p in o]
def orbit(t,s=100):
    """our own wide alphabet, one thick pen line with open round corners (tech, cars, games, music). Capitals and numbers"""
    return _orbit(t,s,.235,1.16,False)
def satellite(t,s=100):
    """the same alphabet, thin, with a long tail under the R and a line under the O (space, AI, watches)"""
    return _orbit(t,s,.118,.98,True)
def rings(t,s=100):
    """each letter in its own circle; small accent next to big words (buttons, save, play)"""
    o=[];x=0
    for c in t.upper():
        if c==' ': x+=s*.5;continue
        g=glyphs(c,'poster',s*.62)[0][0];b=g.bounds;cx=x+s*.5;o+=[(minus(oval(cx,0,s*.5,s*.5),oval(cx,0,s*.445,s*.445)),'accent'),(move(g,cx-(b[0]+b[2])/2,-(b[1]+b[3])/2),'ink')];x+=s*.975
    return o
STYLES={f.__name__:f for f in (jump,bubble,sticker,duo,pen,brick,speed,block,loop,soft,arch,retro,groove,sign,clean,tower,marker,deco,poster,odd,vogue,orbit,satellite,rings)}
def make(style,text,size=100): return STYLES[style](text,size)
# ---------- output
def d(P,k=1,x=0,y=0):
    n=lambda p:f'{p[0]*k+x:.1f} {p[1]*k+y:.1f}';o=[]
    for v,a in segs(P): o.append({'moveTo':'M','lineTo':'L','quad':'Q','curveTo':'C','closePath':'Z'}[v]+' '.join(map(n,a)))
    return ''.join(o)
def group(layers,x,y,w,h,col):
    """place layers in a box (centre), returns svg paths"""
    b=box([p for p,_ in layers]);k=min(w/(b[2]-b[0]),h/(b[3]-b[1]));dx,dy=x+w/2-(b[0]+b[2])/2*k,y+h/2-(b[1]+b[3])/2*k;return ''.join(f'<path fill="{col[r]}" fill-rule="nonzero" d="{d(p,k,dx,dy)}"/>' for p,r in layers)
def svg(layers,W=1600,ink='#0b0b0b',paper='#ffffff',accent='#8fb4ff',bg=None):
    b=box([p for p,_ in layers]);m=.06*(b[2]-b[0]);H=int(W*(b[3]-b[1]+2*m)/(b[2]-b[0]+2*m));mm=m*W/(b[2]-b[0]+2*m);return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+(f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else '')+group(layers,mm,mm,W-2*mm,H-2*mm,{'ink':ink,'paper':paper,'accent':accent})+'</svg>'
def sheet(text,c=4,w=560,h=400):
    o='';n=0
    for k in STYLES:
        x,y=n%c*w,n//c*h;n+=1;lab=[(p,'ink') for p,_,_ in glyphs(k,'odd',24)];b=box([p for p,_ in lab])
        o+=group(make(k,text),x+w*.13,y+h*.14,w*.74,h*.58,{'ink':'#0c0d0c','paper':'#f1efea','accent':'#f2331f'})+'<g opacity=".5">'+group(lab,x+w*.13,y+h*.88,b[2]-b[0],b[3]-b[1],{'ink':'#0c0d0c'})+'</g>'
    H=-(-n//c)*h;return f'<svg xmlns="http://www.w3.org/2000/svg" width="{c*w}" height="{H}"><rect width="{c*w}" height="{H}" fill="#f1efea"/>{o}</svg>'
if __name__=='__main__':
    a=sys.argv[1:];op={}
    while any(x.startswith('--') for x in a): i=[x.startswith('--') for x in a].index(True);op[a[i][2:]]=a[i+1];del a[i:i+2]
    kw={k:v for k,v in op.items() if k in('ink','paper','accent','bg')};kw['W']=int(op.get('w',1600))
    if not a or a[0]=='list': print(__doc__);[print(f'  {k:8s} {" ".join(f.__doc__.split())}') for k,f in STYLES.items()]
    elif a[0]=='fonts': CACHE=a[1];[print(k,KIT[k],os.path.getsize(font_file(k))//1024,'KB') for k in KIT]
    elif a[0]=='sheet': open(a[2],'w').write(sheet(a[1]));print(a[2])
    else: open(a[2],'w').write(svg(make(a[0],a[1]),**kw));print(a[2])
