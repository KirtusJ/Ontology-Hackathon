"""LIMEN. Typeset the illustrated paper with live text, vector diagrams and GL plates."""
from __future__ import annotations
import argparse
from functools import lru_cache
from itertools import product
import math
import os
from pathlib import Path
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from typography import ROOT, faces
from geometry import GATES, clock, section, W as WEIGHTS
from limen import sweep, cdf
from fractions import Fraction

rl_config.useA85 = 0
W,H=720,900
M,R=54,666
D=R-M
WHITE='#ffffff'
BODY='#e1ebee'
MUTED='#a8bdc7'
CYAN='#32e0ff'
INK='#09181e'
BLUE='#167c98'
RULE='#25434e'
BLACK='#000000'
REPO='https://github.com/KirtusJ/Ontology-Hackathon'
PHYS='https://github.com/KirtusJ/From-Prephysical-Hypotheses-to-Physical-Models/blob/c4a3b314c081640463c177d93b62db3d65b98f4a/edition/PROGRAM/registers/ONTOLOGY_GATE_MAP.json'
ACR='https://github.com/KirtusJ/acr-protocol/blob/532032da7f9b6182f3da14076672cb0a590ec90f/method/MODULES/01_Core/SOURCE/Specification.md'
HEADINGS={}
FLOW=[]
@lru_cache(None)
def color(s):
    return HexColor(s)
@lru_cache(None)
def face(font,ch):
    for f in (font,'Text','Symbols','Math'):
        if ord(ch) in pm.getFont(f).face.charWidths:
            return f
    raise ValueError(f'Missing character {ch} in {font}')
SUB={'ᵢ':'i','ₖ':'k','ₐ':'a','ⱼ':'j','ₘ':'m'}
@lru_cache(32000)
def runs(s,font,sz):
    out=[]
    for ch in s:
        sub=ch in SUB
        ch=SUB.get(ch,ch)
        f=face(font,ch)
        k=(f,sz*.72 if sub else sz,sz*.21 if sub else 0)
        if out and out[-1][0]==k: out[-1][1]+=ch
        else: out.append([k,ch])
    return [(k,t,pm.stringWidth(t,k[0],k[1])) for k,t in out]

def width(s,font,sz):
    return sum(i[2] for i in runs(s,font,sz))

def text(x,y,s,font='Text',size=15,fill=WHITE,align='l',track=0):
    s=str(s)
    w=width(s,font,size)+track*(len(s)-1)
    x-=w*{'l':0,'c':.5,'r':1}[align]
    if x<-.15 or x+w>W+.15 or y>H:
        raise ValueError((pageno,s,x,w,y))
    c.setFillColor(color(fill))
    for (f,sz,dy),t,length in runs(s,font,size):
        obj=c.beginText(x,H-y-dy)
        obj.setFont(f,sz)
        obj.setCharSpace(track)
        obj.textOut(t)
        obj.setCharSpace(0)
        c.drawText(obj)
        x+=length+track*len(t)
    return w

def para(x,y,s,w=D,sz=15.6,lead=21.4,fill=BODY,font='Text',end=None):
    lines=[]
    for word in s.split():
        if lines and width(lines[-1]+' '+word,font,sz)<=w:
            lines[-1]+=' '+word
        else:
            lines.append(word)
    for row in lines:
        if width(row,font,sz)>w+.1: raise ValueError(row)
        text(x,y,row,font,sz,fill)
        y+=lead
    if end and y-lead > end: FLOW.append((pageno,round(y-lead-end),s[:50]))
    return y

def line(x,y,X,Y,col=RULE,lw=.65):
    c.setStrokeColor(color(col))
    c.setLineWidth(lw)
    c.line(x,H-y,X,H-Y)

def rule(y,x=M,X=R,col=RULE,lw=.65):
    line(x,y,X,y,col,lw)

def disk(x,y,r,fill=CYAN,stroke=None,lw=.65):
    c.setLineWidth(lw)
    if stroke: c.setStrokeColor(color(stroke))
    if fill: c.setFillColor(color(fill))
    c.circle(x,H-y,r,stroke=int(bool(stroke)),fill=int(bool(fill)))

def rect(x,y,w,h,fill):
    c.setFillColor(color(fill))
    c.rect(x,H-y-h,w,h,stroke=0,fill=1)

def path(points,stroke=CYAN,lw=1,fill=None,closed=False):
    shape=c.beginPath()
    shape.moveTo(points[0][0],H-points[0][1])
    for x,y in points[1:]: shape.lineTo(x,H-y)
    if closed:shape.close()
    c.setLineWidth(lw)
    if stroke: c.setStrokeColor(color(stroke))
    if fill: c.setFillColor(color(fill))
    c.drawPath(shape,stroke=int(bool(stroke)),fill=int(bool(fill)))

def link(x,y,w,h,target):
    box=(x,H-y-h,x+w,H-y)
    if isinstance(target,int): c.linkRect('',f'p{target}',box,relative=0,thickness=0)
    else:c.linkURL(target,box,relative=0,thickness=0)
def label(x,y,s,fill=CYAN,align='l',size=10.6,track=.8):
    text(x,y,s,'Mono',size,fill,align,track)
def heading(x,y,s,sz=19):
    text(x,y,s,'Display',sz)
def eq(y,s,sz=22,x=W/2,align='c',fill=WHITE):
    text(x,y,s,'Symbols',sz,fill,align)
def cap(x,y,s,w=D,end=None):
    return para(x,y,s,w,12.8,16.4,MUTED,end=end)
def mark(x,y,r):
    for i in range(3):
        c.saveState()
        c.translate(x,H-y)
        c.rotate(32+i*60)
        c.setLineWidth(r*.062)
        c.setStrokeColor(color(CYAN))
        c.ellipse(-r,-r*.44,r,r*.44)
        c.restoreState()
    disk(x,y,.09*r,WHITE)
def plate(n,x,y,w,h,zoom=1,dx=0,dy=0):
    """Clip an unmodified print render in page coordinates."""
    iw=max(w,h*16/9)*zoom
    ih=iw*9/16
    c.saveState()
    p=c.beginPath()
    p.rect(x,H-y-h,w,h)
    c.clipPath(p,stroke=0)
    # Key image objects by RGB content. Passing the absolute name here makes
    # identical builds in two checkout paths differ in their internal links.
    image = ImageReader(str(plates/f'{n}.png'))
    c.drawImage(image,x+(w-iw)/2+dx,H-y-h+(h-ih)/2-dy,iw,ih)
    c.restoreState()

def page(n,title,chapter='',font_size=37,custom=False):
    global pageno
    if n>1:c.showPage()
    pageno=n
    HEADINGS[n]=title
    c.bookmarkPage(f'p{n}')
    c.addOutlineEntry(f'{n:02}  {title}',f'p{n}',level=0)
    rect(0,0,W,H,BLACK)
    if n==1:return
    mark(M+10,39,11)
    text(M+31,43,'LIMEN','Display',12.5,WHITE,track=2.6)
    link(M,24,100,32,2)
    label(R,42,chapter.upper(),CYAN,'r',10.2,1.1)
    rule(62)
    if not custom:text(M,119,title,'Display',font_size)
    rule(847)
    label(M,870,'LIMEN    /    A UNIVERSE IN EIGHT EVENTS',MUTED,size=9.1)
    label(R,870,f'{n:02}    /    20',WHITE,'r',10)
    link(R-95,850,95,28,n+1 if n<20 else 1)

def two(x,y,title,s,w=285,limit=820):
    heading(x,y,title)
    return para(x,y+30,s,w,15.1,20.4,end=limit)

def outline(x,y,w,h,items):
    for i,(n,name) in enumerate(items):
        yy=y+i*h
        rule(yy-18,x,x+w)
        label(x,yy+3,f'{n:02}')
        text(x+37,yy+4,name,'Medium',14.5,BODY)
        text(x+w,yy+3,'→','Symbols',14,CYAN,'r')
        link(x,yy-17,w,h,n)

def cover():
    page(1,'LIMEN')
    plate(1260,0,244,720,566,1.04)
    mark(73,55,21)
    label(111,59,'MATHEMATICAL FICTION',CYAN,size=11,track=1.6)
    label(R,59,'27 DEC 2026',WHITE,'r',11,1.2)
    text(49,194,'LIMEN','Title',137,WHITE,track=27)
    text(56,239,'A universe in eight events','Light',29.5,WHITE)
    label(M,861,'ONTOLOGY HACKATHON',MUTED,size=10,track=1.3)
    label(R,861,'03    04    05',CYAN,'r',11.5)
    link(0,0,W,H,2)

    page(2,'A world with no inside','The proposition')
    para(M,169,'Imagine that the surface of a bubble is all of space. There is nowhere to stand inside it. Now give that surface room to meet itself, open three tunnels, and close them again.',D,21.5,28.4,WHITE,'Light',255)
    for i,(n,txt) in enumerate([(300,'BIRTH  +'),(1080,'TWO TUNNELS'),(2200,'CLOSING')]):
        x=M+i*207
        plate(n,x,277,198,151)
        label(x+99,448,txt if i else 'AFTER BIRTH',MUTED,'c',10.3)
    para(M,498,'LIMEN is a complete mathematical history. A single clock assigns a time to every point of a three-dimensional space of events. The points with the same reading form one world. That world is usually two-dimensional. Twice, it consists of exactly one point.',end=577)
    para(M,605,'The surprise is what the clock forgets. Two histories can give exactly the same cumulative clock distribution and still disagree about whether carrying a local orientation around a loop can reverse it.',end=665)
    outline(M,711,286,37,[(3,'Define the world'),(7,'Read the complete ledger'),(10,'Reach the last point')])
    outline(377,711,289,37,[(12,'Interrogate the clock'),(16,'Run the simulation'),(19,'Inspect the claim review')])
    cap(M,822,'This is a constructed example. No correspondence with observed physics is asserted.')


def givens():
    page(3,'The clock is the law','01    /    Definition')
    para(M,159,'Three angles are enough. Each can wind around a circle. One full turn brings an angle back to its original position, independently of the other two.',end=202)
    for i,(w,th) in enumerate(zip((3,4,5),(.24,.52,.81))):
        cx=152+i*208
        y=308
        disk(cx,y,67,None,RULE,1.1)
        line(cx-65,y,cx+65,y,RULE)
        for j in range(24):
            u=math.pi*j/12
            line(cx+62*math.cos(u),y-62*math.sin(u),cx+67*math.cos(u),y-67*math.sin(u),MUTED if j%6==0 else RULE)
        arc=[(cx+67*math.cos(math.pi*th*j/100),y-67*math.sin(math.pi*th*j/100)) for j in range(101)]
        path(arc,CYAN,2.2)
        line(cx,y,*arc[-1],CYAN,1)
        disk(cx,y,2.8)
        disk(*arc[-1],4.2,WHITE)
        text(cx-79,y+4,'π','Symbols',14,MUTED,'c')
        text(cx+80,y+4,'0','Mono',11,MUTED,'c')
        label(cx,402,'WEIGHT   '+str(w),WHITE,'c')
    rule(433)
    label(M,463,'HISTORY')
    eq(465,'H = (ℝ / 2πℤ)³          w = (3, 4, 5)',20,214,'l')
    label(M,506,'CLOCK')
    eq(508,'T(θ) = 3 sin²(θ₁/2) + 4 sin²(θ₂/2) + 5 sin²(θ₃/2)',19.2,214,'l')
    label(M,549,'WORLD')
    eq(551,'X(t) = { θ ∈ H  |  T(θ) = t }',20,214,'l')
    rule(581)
    para(M,617,'Angles are in radians. The clock is dimensionless and ordered from low to high. Smooth parts of each world inherit lengths from the flat angular metric dθ₁² + dθ₂² + dθ₃². The circles illustrate independent coordinates.',end=687)
    para(M,711,'The construction supplies the full history at once. Given t, the equality selects every event then present. The inequality T ≤ t would give the accumulated past, a different object. The clock law is a choice. A point alone contains no instruction to produce the later worlds.',end=806)

    page(4,'Where change is possible','02    /    Exhaustion')
    para(M,160,'A topology change requires a critical point, where the gradient of the clock vanishes. All such points can be found exactly.',end=206)
    eq(249,'∂T / ∂θᵢ = (wᵢ / 2) sin θᵢ          Hess T = diag((wᵢ / 2) cos θᵢ)',19.5)
    para(M,295,'At a critical point each angle must be 0 or π. The diagonal entries of the Hessian are then ±wᵢ/2, all nonzero. The index counts the π coordinates. Each contributes its weight to the time. These eight subset sums are distinct.',end=372)
    y=445
    rule(y,M+9,R-9,BLUE,1.3)
    for t,code in zip(GATES,['000','100','010','001','110','101','011','111']):
        x=M+9+(D-18)*t/12
        disk(x,y,4,CYAN)
        text(x,y-17,t,'Medium',17,WHITE,'c')
        label(x,y+27,code,MUTED,'c',10.5,0)
    cap(M,508,'A 1 marks π in the corresponding angle. The weights read left to right as 3, 4 and 5.')
    heading(M,563,'Between the eight values')
    para(M,594,'On a closed band inside (0, 12) avoiding critical times, ∇T / ‖∇T‖² advances the reading at unit rate. Its flow exists across the band by compactness and the positive minimum of ‖∇T‖ there. Reversing that flow gives the inverse between levels. Apply this to any two times in the same open interval [1].',end=677)
    heading(M,716,'Eight is sharp among Morse clocks')
    para(M,746,'One vertex and one edge per circle give product cell counts 1, 3, 3, 1. Boundaries cancel in opposite pairs, so these are the Betti numbers over a field. The weak Morse inequalities [2] bound the index counts below by those numbers on this compact torus. Our clock meets them. Other clocks may group points at equal times.',D,14.9,19.2,end=826)

def box_diagram():
    # Orthographic view of the y-box with projected coordinate axes.
    def proj(v):
        a,b,d=v
        return (216+42*a-32*b,366+15*a+12*b-35*d)
    corners=list(product((0,3),(0,4),(0,5)))
    for a in corners:
        for b in corners:
            if a<b and sum(x!=y for x,y in zip(a,b))==1:
                line(*proj(a),*proj(b),RULE,1)
    _,poly=section(6)
    pts=[proj(v) for v in poly]
    path(pts,CYAN,1.55,'#063a4b',True)
    for p in pts:disk(*p,2.9,WHITE)
    for a in corners:
        if sum(a)>6:
            for b in corners:
                if a<b and sum(x!=y for x,y in zip(a,b))==1:
                    line(*proj(a),*proj(b),MUTED,.8)
    label(219,179,'5',MUTED,'c')
    label(356,417,'3',MUTED,'c')
    label(72,421,'4',MUTED,'c')

def sheets():
    page(5,'One cut, eight copies','03    /    Exact representation')
    box_diagram()
    label(390,209,'THE CUT AT t = 6')
    para(390,245,'Fold each angle onto an interval. Put yᵢ = wᵢ sin²(θᵢ/2). The image is the box [0,3] × [0,4] × [0,5].',276,15.7,21,end=324)
    para(390,347,'The world projects onto the convex section P(t) where y₁ + y₂ + y₃ = t. At six the section is a hexagon. It has no privileged front or back.',276,15.7,21,end=457)
    rule(487)
    eq(535,'θᵢ = ± 2 arcsin √(yᵢ / wᵢ)    modulo 2π',22,fill=CYAN)
    para(M,580,'In the interior, choosing three signs gives eight distinct lifts. On a box face, its coordinate is either zero or at its maximum. The two signs there coincide. The other signs remain independent. Apply every such identification, even at a corner touched for only one instant.',end=670)
    heading(M,706,'Why the construction recovers the world')
    para(M,738,'The inverse branches give a continuous map from the eight closed copies. Two lifts agree exactly under the identifications above. The quotient therefore maps continuously and bijectively onto X(t). A compact space mapping this way to a Hausdorff space is homeomorphic to it. No extra seam is required.',D,15.5,20.5,end=825)

    page(6,'Why the world stays connected','04    /    The gluing argument',34)
    para(M,163,'A single corner can hide a mistake. Two sides meet there on the polygon, but at a box corner all three signs disappear. Counting just the two visible seams would split one event into two.',end=222)
    def project(bit):
        a,b,d=bit
        return 125+137*a-61*b,366+21*a+57*b-107*d
    for v in product((0,1),repeat=3):
        for j in range(3):
            if not v[j]:
                vv=list(v)
                vv[j]=1
                line(*project(v),*project(vv),[WHITE,CYAN,BLUE][j],1.7)
    for v in product((0,1),repeat=3):
        x,y=project(v)
        disk(x,y,4.6,WHITE)
        label(x+(23 if v[0] else -23),y+3,''.join('−' if a else '+' for a in v),MUTED,'c',10,0)
    label(163,486,'THE EIGHT SIGN SHEETS',MUTED,'c',10)
    heading(331,264,'A path between any two sheets')
    para(331,295,'A side on yᵢ = 0 exists with positive length for 0 < t < 12 − wᵢ. On yᵢ = wᵢ it exists for wᵢ < t < 12. These tests follow by splitting the remaining sum between two open intervals.',335,15.1,20.2,end=394)
    para(331,414,'Every weight is below 6, so at least one side lets us flip each sign. Crossing sides joins all eight sheets even if every vertex is removed.',335,15.1,20.2,end=496)
    rule(522)
    heading(M,562,'Count the cells')
    para(M,593,'Write m for the number of polygon sides and k for the number of box corners hit. In an interior time slice, each polygon interior lifts eight times, each side four times and an ordinary vertex twice. Each box corner lifts only once.',end=667)
    eq(706,'V = 2m − k       E = 4m       F = 8       χ = 8 − 2m − k',20.5,fill=CYAN)
    para(M,751,'On nonempty regular levels, k = 0. The gradient gives a continuous normal in the oriented torus. These connected compact surfaces have no boundary, so χ = 2 − 2g [3]. Their genus, the number of handles, is exactly m − 3.',end=824)


def ledger():
    page(7,'Every time accounted for','05    /    Complete gate map')
    para(M,156,'The eight event times, seven intervening intervals and two exterior intervals partition the real line. The simulator supplies the rows below. A dash means the invariant does not apply.',D,15.5,20,end=213)
    xs=(M+9,183,292,338,384,438,510,619)
    for j,(x,h) in enumerate(zip(xs,['TIME','WORLD','V','E','F','χ','GENUS','SPLIT g'])):
        label(x,236,h,CYAN,'l' if j<2 else 'c',10.5,.5)
    rule(249)
    for i,p in enumerate(sweep()):
        st=p.sample
        y=270+i*26
        tag=p.label.replace('-inf','−∞').replace('inf','∞').replace('(','( ').replace(',',', ').replace(')',' )')
        tag=tag.strip('{}')
        hot=st.kind in ('point','pinch')
        if hot:rect(M,y-17,D,24,INK)
        split=st.normalization[1] if st.kind=='pinch' else '—'
        row=[tag,dict(point='point',pinch='pinch',empty='empty',surface='surface')[st.kind],*st.cells,st.chi,st.genus if st.genus is not None else '—',split]
        for j,(x,s) in enumerate(zip(xs,row)):
            text(x,y,str(s).replace('-','−'),'Mono' if j!=1 else 'Medium',12.8 if j!=1 else 14.5,CYAN if hot and j<2 else WHITE if s!='—' else MUTED,'l' if j<2 else 'c')
    rule(703)
    para(M,738,'V, E and F count vertices, open edges and faces in the sign-sheet construction. At an interior critical time, the world has one singular point. The final column gives the genus only after separating its two branches.',D,15.3,20.5,end=790)
    cap(M,824,'Every nonempty row has one connected component. Splitting a pinch also leaves one component.')

def local_mesh(xc,yc,a):
    # Local quadratic model, axial coordinate horizontal.
    def f(u):return math.sqrt(max(0.,u*u+a))
    def proj(u,v,p):
        return xc+78*u+12*v*math.sin(p),yc+62*v*math.cos(p)
    intervals=[(-1,1)] if a>0 else [(-1,-math.sqrt(-a)),(math.sqrt(-a),1)]
    for lo,hi in intervals:
        for j in range(16):
            path([proj(u,f(u),j*math.pi/8) for u in [lo+(hi-lo)*k/80 for k in range(81)]],BLUE,.52)
        for j in range(19):
            u=lo+(hi-lo)*j/18
            path([proj(u,f(u),i*math.pi/32) for i in range(65)],CYAN if j in (0,18) else '#3698ae',.65)
        for z in (0,math.pi):
            path([proj(u,f(u),z) for u in [lo+(hi-lo)*k/80 for k in range(81)]],WHITE,1.)
    if a==0:disk(xc,yc,3.2,WHITE)

def pinches():
    page(8,'The instant between shapes','06    /    Singularity')
    para(M,158,'Choose a critical point θ* and write uᵢ = √wᵢ sin((θᵢ − θᵢ*) / 2) in a local lift. The derivative of this change at the point has diagonal entries √wᵢ / 2. All are positive. In these coordinates the clock is exactly quadratic.',end=220)
    eq(263,'T − T(θ*) = ∑ εᵢ uᵢ²          εᵢ = cos θᵢ* = ±1',21.5,fill=CYAN)
    for j,(val,tag) in enumerate([(-.18,'TWO CAPS'),(0.,'CONTACT'),(.18,'ONE NECK')]):
        local_mesh(152+208*j,399,val)
        label(152+208*j,501,tag,WHITE,'c')
    cap(M,538,'Local model near the first saddle. With a = t − 3, the section satisfies u₂² + u₃² = u₁² + a. The sketches show opposite signs of a and the exact contact between them.',end=580)
    heading(M,615,'The local test')
    para(M,643,'At an index-one saddle two caps meet. After contact a waist opens from zero. Intersect the cone with a small sphere. Its two disjoint circles certify two local branches. At an index-two saddle, reverse time and permute the axes.',D,15.2,20.2,end=700)
    heading(M,737,'The global test')
    para(M,765,'Separate the branches by replacing the vertex with two disk centers. This adds one to χ. The paths on page 6 survive, and the orientation extends over the disks. Thus each pinch is one closed surface with two distinct points identified. The successive split genera are 0, 1, 2, 2, 1, 0.',D,15.1,19.8,end=828)

def endpoints():
    page(9,'The first instant','07    /    Origin')
    para(M,161,'All terms in the clock are nonnegative. At zero they must vanish together. There is exactly one event, at (0, 0, 0). For any positive time below 3 the world is already a complete surface.',end=224)
    plate(500,0,231,720,348,1.015)
    label(M,595,'FRAME 0500',CYAN,size=10.4)
    cap(165,595,'Lines trace earlier positions of selected marks. Their apparent convergence is a projection of the limiting geometry.',R-165,end=632)
    heading(M,665,'A sphere in signed coordinates')
    para(M,695,'In principal angles set uᵢ = √wᵢ sin(θᵢ/2). For 0 < t < 3 the entire sphere ‖u‖² = t fits strictly inside the chart. In angular coordinates its axis intercepts are ±2 arcsin √(t / wᵢ). Taylor expansion at zero gives',end=754)
    eq(787,'|θᵢ|  =  2 √(t / wᵢ)  +  O(t³⁄²)       on axis i.',20.5,fill=CYAN)
    cap(M,824,'The initial angular size grows as a square root. Film magnification changes with time.')

    page(10,'The last instant','08    /    Extinction')
    para(M,160,'Add π to each angle. The map A is its own inverse modulo a full turn. Each folded coordinate becomes its complement. The clock runs the other way.',end=218)
    eq(254,'T(Aθ) = 12 − T(θ)           A : X(t) → X(12 − t)',22,fill=CYAN)
    for i,n in enumerate((1770,2200,2315,2367)):
        x=M+i*154
        plate(n,x,288,148,158)
        r=clock(n)[0]
        label(x+74,463,f'{r:.2e}',CYAN,'c',10.4,0)
    cap(M,497,'Time remaining in four frames of the close. The camera changes magnification. We can measure the collapse without using the image.',end=534)
    heading(M,563,'How far can two points be apart?')
    para(M,594,'Set r = 12 − t with 0 < r < 3. Translation A maps X(r) isometrically onto X(t). On the sphere of page 9, dθᵢ = 2 duᵢ / √(wᵢ − uᵢ²). Since 0 ≤ uᵢ² ≤ r, lengths scale by factors from 2 / √5 to 2 / √(3 − r).',D,15.2,20.3,end=656)
    para(M,675,'Any path joining images of antipodes pulls back to one of length at least π√r. Map a great-circle arc of length at most π√r to join any pair. The intrinsic diameter D thus obeys',D,15.2,20.3,end=733)
    eq(762,'2π √(r / 5)   ≤   D   ≤   2π √(r / (3 − r)).',21,fill=CYAN)
    para(M,801,'At t = 12 each term must attain its maximum. Only (π, π, π) remains. Every time beyond twelve has an empty level.',D,15.8,20.4,WHITE,'Medium',825)


def motion():
    page(11,'A mark cannot start the world','09    /    Transport',35)
    para(M,158,'Give marks an extra law. Their path parameter s is separate from the world clock t. In each angle let dθᵢ/ds = sin θᵢ. The values 0 and π stay fixed. Off π, the half-angle tangent turns this nonlinear equation into a linear one.',end=220)
    eq(255,'rᵢ = tan(θᵢ / 2)         drᵢ / ds = rᵢ         rᵢ(s) = rᵢ(0) eˢ',20.5,fill=CYAN)
    plate(2050,337,284,329,282)
    heading(M,319,'A clock along a path')
    para(M,352,'Let A index moving angles and B the ones fixed at π. Write w(S) for the sum of the weights in S. Whenever A is nonempty, the clock increases strictly along the path.',261,15.1,20,end=460)
    eq(489,'dT / ds = ½ ∑ wᵢ sin² θᵢ > 0',18.8,54,'l')
    cap(367,586,'Closing tracks approach the last point.',299)
    para(M,544,'The exact range is the open interval',294,15,20,end=550)
    eq(578,'( w(B),  w(B ∪ A) ).',19,54,'l')
    rule(616)
    para(M,651,'A moving rᵢ tends to zero as s → −∞ and grows without bound in magnitude as s → +∞. Its angle tends to 0 and π respectively. The initial point stays fixed by uniqueness for the Lipschitz sine field. The clock law supplies the surface.',end=713)
    para(M,746,'At t = 3, the point (π, 0, 0) stalls. A different point with half-angle tangents (0, 1, ½) has the same t but dT/ds = 18/5. An incoming axis path and several outgoing paths can share the saddle as a limit. Continuing through it in clock time would require another rule.',end=826)

def plotCDF():
    x0,x1=75,642
    y0,y1=461,296
    X=lambda t:x0+(x1-x0)*t/12.
    Y=lambda q:y0-(y0-y1)*float(q)
    for i,tag in enumerate(('0','½','1')):
        y=Y(i/2)
        rule(y,x0,x1,RULE,.75)
        text(x0-10,y+4,tag,'Symbols',12.8,MUTED,'r')
    for t in GATES:
        line(X(t),y0,X(t),y1,RULE,.5)
        label(X(t),y0+19,str(t),MUTED,'c',10,0)
    # Scale the derivative by 1 / C'(6) = 120 / 22.
    def deriv(t):
        return sum((-1)**sum(u)*max(0,t-sum(i*j for i,j in zip(u,(3,4,5))))**2 for u in product((0,1),repeat=3))/120
    grid=[i/50 for i in range(601)]
    path([(X(t),Y(deriv(t)/deriv(6))) for t in grid],WHITE,1.6)
    path([(X(t),Y(cdf(Fraction(i,50)))) for i,t in enumerate(grid)],CYAN,2.6)
    for t in GATES:
        disk(X(t),Y(cdf(t)),3,CYAN)
    disk(X(6),Y(.5),3,BLACK,CYAN,1.4)
    label(93,320,'C(t)',CYAN,size=11)
    label(93,342,'DENSITY / PEAK',WHITE,size=10)

def measure():
    page(12,'How much history has passed?','10    /    Readout',34.5)
    para(M,159,'To give that question a meaning, choose the three y coordinates independently and uniformly in their box. Choose each lift sign by a fair coin. Define C(t) as the probability that the resulting clock reading is at most t.',end=218)
    eq(251,'C(t) = (1 / 360) ∑ σ(S) (t − w(S))₊³',21,fill=CYAN)
    plotCDF()
    cap(M,519,'For S ⊆ {1, 2, 3}, σ(S) is +1 for even size and −1 for odd. Set x₊ = max(x, 0). White shows density divided by its peak, 11/60. Dots mark gates. The ring marks C(6) = ½. To check the peak, 60 C″ is linear between gates and takes values 0, 3, 3, 2, −2, −3, −3, 0 there.',end=566)
    heading(M,612,'A volume by subtraction')
    para(M,644,'The nonnegative simplex with sum at most t has volume t₊³/6. To remove overflow past each box face, translate the affected coordinates back by their widths. Inclusion and exclusion give the signed sum. Divide by the box volume 60. This is the three-width case of a uniform convolution [4].',end=721)
    para(M,753,'The box law is separate from surface area and the film marks. Its clock variance is 50/12 = 25/6. Uniform independent angles would give 25/4 because each squared half-sine then has variance 1/8.',end=824)

def inverse():
    page(13,'What the clock remembers','11    /    Inverse problem')
    para(M,160,'Suppose we know the exact distribution, its time scale and the rule that adds three independent uniforms starting at zero. Can the positive integer widths be recovered without looking at the surface?',end=223)
    heading(M,267,'Read the jumps in the third derivative')
    para(M,300,'At each integer j let Jⱼ be the right limit of C‴ minus the left limit. Every truncated cube contributes a step after three derivatives. Divide by the jump at zero, the reciprocal box volume. The jump polynomial has one factor per width w, namely 1 minus z to the power w.',end=360)
    eq(395,'∑ (Jⱼ / J₀) zʲ = (1 − z³)(1 − z⁴)(1 − z⁵)',22.5,fill=CYAN)
    eq(432,'= 1 − z³ − z⁴ − z⁵ + z⁷ + z⁸ + z⁹ − z¹²',20)
    for j,b in zip(GATES,[1,-1,-1,-1,1,1,1,-1]):
        x=M+18+(D-36)*j/12
        line(x,523,x,523-36*b,CYAN if b>0 else WHITE,1.8)
        disk(x,523-36*b,3,CYAN if b>0 else WHITE)
        label(x,589,str(j),MUTED,'c')
    rule(523)
    para(M,642,'The first nonconstant term must come from a smallest width. The magnitude of its coefficient gives that width’s multiplicity. No sum of two widths can be that small. Divide out one factor and repeat. This recovers 3, 4 and 5 in order, including all multiplicities in the general case.',end=718)
    para(M,754,'A caution about coincidences. For widths (1, 2, 3), the singleton 3 and the pair 1 + 2 cancel in the jump at 3. Two critical points are invisible to that local test. Factor recovery uses the whole distribution and still succeeds.',end=820)

def rivals():
    page(14,'What the clock forgets','12    /    Counterexamples')
    para(M,161,'The same exact C(t) can belong to different worlds. Two changes of the gluing rule make this failure visible. Each changes a premise of LIMEN.',end=217)
    heading(M,250,'A reflected seam')
    para(M,282,'For 3 < t < 4 cut the first circle at x = θ₁ = 0. Set u = 2 sin(θ₂/2) and v = √5 sin(θ₃/2) in principal charts. Each cross-section is a circle because',end=332)
    eq(364,'0 < u² + v² = t − 3 sin²(x/2) < 4.',21,fill=CYAN)
    for i,(txt,twist) in enumerate((('TORUS',False),('KLEIN BOTTLE',True))):
        x=M+35+i*318
        y=407
        for j in range(7):
            line(x+33*j,y,x+33*j,y+66,RULE,.68)
        for k in range(3):
            rule(y+33*k,x,x+198,RULE,.65)
        for j in (0,1):
            q=x+198*j
            down=bool(j and twist)
            line(q,y,q,y+66,CYAN,1.65)
            sign=1 if down else -1
            path([(q-6,y+33-6*sign),(q,y+33+5*sign),(q+6,y+33-6*sign)],CYAN,1.7)
        label(x+99,y+90,txt,WHITE,'c')
    cap(M,532,'After scaling to unit radius, identify top and bottom of each rectangle. Then join the cyan sides following the arrows. Reflection reverses orientation around a loop [5].',end=566)
    para(M,607,'Glue x = 2π to x = 0 by θ₂ ↦ −θ₂. This sends (u, v) to (−u, v). It preserves both singleton endpoints and changes only a null seam in the readout. At t = 7/2, both surfaces have χ = 0 and binary Betti numbers (1, 2, 1). Only the torus is orientable.',end=677)
    heading(M,707,'A doubled wrap')
    para(M,739,'Take p(φ) = (2φ₁, φ₂, φ₃) and T ∘ p. Splitting mass equally over lifts preserves C. Put qᵢ = sin²(θᵢ/2). At t = 6, let θ₁ wind once with q₂ = q₃ = (6 − 3q₁)/9 on the positive branches of θ₂ and θ₃. The loop joins both lifts of its base point. Lifting paths from there reaches both lifts of every point. Cells double, so χ = −8 and genus is five.',D,15.2,20.4,end=824)

def controls():
    page(15,'How hard is it to break?','13    /    Sensitivity')
    para(M,159,'For sorted widths 0 < a < b < c < a + b, the same side test works on every interior slice. The ordered event list is then fixed in form.',end=207)
    eq(246,'0 < a < b < c < a + b < a + c < b + c < a + b + c',20.8,fill=CYAN)
    para(M,295,'Move each of 3, 4 and 5 by less than ½. The two unit gaps remain positive, and the margin a + b − c stays above ½. Thus the entire genus sequence persists, even though event times move. At perturbation ½ a tie is possible.',end=359)
    rule(385)
    label(M,415,'CHANGE ONE PREMISE')
    label(314,415,'OBSERVED CONSEQUENCE')
    for i,(case,res) in enumerate([
            ('Widths 3, 4, 8','Two tori touch at t = 7. For 7 < t < 8 they are disjoint, with combined χ = 0.'),
            ('Widths 3, 3, 3','At t = 3, three cone points occur together. Separating all three gives one sphere.'),
            ('Omit one gluing','At t = 1 the test complex has 16 edges with incidence other than two. The cut leaves boundary edges.'),
            ('Reflect one gluing','At 7/2 both meshes have 84 vertices, 252 edges and 168 triangles. The orientation check alone separates them among these tests.')]):
        y=446+70*i
        text(M,y,case,'Medium',16.2)
        para(314,y,res,352,13.8,17.6,end=y+42)
        rule(y+53)
    heading(M,750,'A separate computation')
    para(M,777,'A second construction triangulates folded circles in 384 tetrahedra. Its 21 distinct vertex heights and 22 intervening or exterior intervals exhaust its plane cuts. Binary boundary ranks, local links and edge orientations agree with the ledger. A finer grid checked all 17 representatives.',D,14.4,18.3,end=833)


def engine():
    page(16,'A lifetime without frames','14    /    Computation')
    para(M,162,'Each polygon vertex lies on a box edge. At least two coordinates are fixed at bounds. The third equals t minus their sum. This gives an exact simulation of whole intervals at once.',end=224)
    heading(M,259,'The event sweep')
    para(M,290,'A slice meets the interior of a box edge precisely between its endpoint times. The same edges are cut between events. Their cyclic order is fixed by the convex section and its box faces. A change would require hitting a corner. Store the affine vertex laws and the gluing masks once. Recompute at each event, merging equal vertices before counting.',end=404)
    rule(430)
    text(M,495,'1,200,001','Display',50,WHITE)
    text(378,495,'0.106 s','Display',50,CYAN)
    label(M,522,'CLOCK READINGS')
    label(381,522,'MEDIAN WALL TIME')
    para(M,566,'A dense pass evaluated t = k / 100,000 from 0 through 12 inclusive. It generated each polygon in integer units, shared the topology within each stratum and computed checksums of the time, vertices and exact CDF numerators. Folding to min(t, 12 − t) before cubing bounds the CDF arithmetic by 360 × 250,000³, within signed 64 bits.',end=678)
    para(M,695,'This Windows run used a Core i5-10210U, CPython 3.14.7 and NumPy 2.5.5. After warm-up, five passes took 106, 103, 113, 105 and 106 ms, rounded. Earlier five-pass medians ranged from 104 to 211 ms. Timing excludes startup, file output and rendering.',D,14.9,19.8,end=766)
    label(M,812,'REPLAY',CYAN)
    text(144,812,'python limen.py bench --ticks 100000 --repeat 5','Mono',12.3,WHITE)

def film():
    page(17,'Reading the film','15    /    Camera and clock')
    plate(1185,0,145,720,247,1.02)
    cap(M,422,'Distant copies of the same patch fade and crop out. Visible holes need not count handles. The arrows give the regular genera on either side of a pinch. At the pinch itself genus is undefined.',end=460)
    heading(M,495,'Two clocks and a change of chart')
    para(M,523,'The film lasts 84 seconds at 30 frames per second. For screen time τ from 4 to 30 seconds, set u = (τ − 4)/26 and use the clock below. From 30 to 54 seconds advance at ¼ unit per second. Mirror the first segment by t(τ) = 12 − t(84 − τ) through second 80. Titles hold the two endpoints.',D,14.8,19.7,end=606)
    eq(641,'t(τ) = 3u⁵ (1 + 17(1 − u) / 6)',20.7,fill=CYAN)
    para(M,685,'The first step after birth advances about 3.98 × 10⁻¹⁴ time units. Near the end we compute the small complement directly and center the chart at π in each angle. The camera magnifies both ends. Lighting and contour bands are illustrative.',D,14.8,19.7,end=748)
    para(M,774,'The film samples 6,144 paths and traces 256 of them. We checked the CPU clock and polygon inputs over 2,520 frames. At 420 sampled marks the maximum wrapped angular coordinate difference from separately bracketed solutions was below 2.39 × 10⁻¹⁰ radians. This test ends before projection.',D,14.45,18.3,end=833)

def scope():
    page(18,'Thirteen physical questions','16    /    Correspondence')
    para(M,157,'The Z29 program asks how a structure might earn a physical interpretation [7]. Each gate below remains open for that target. The LIMEN column records what this fictional construction supplies.',D,15.3,20.5,end=215)
    for x,s in [(M,'Z29'),(106,'QUESTION'),(278,'LIMEN'),(474,'MISSING BRIDGE')]:
        label(x,240,s)
    rule(254)
    rows=[
      ('Primitive selection','Three circles, weights, clock','Physical selection rule'),
      ('Operational events','Clock levels and readout','Preparation and detection'),
      ('States and effects','A clock level X(t)','Operational state space'),
      ('Transition geometry','An angular metric','Measured transition law'),
      ('Phase and complex form','Real angular coordinates','Quantum interference'),
      ('Probability rule','Chosen box measure','Derived physical weights'),
      ('Composition','Product of three circles','Composite experiments'),
      ('Dynamics','Level law and optional paths','Physical evolution law'),
      ('Space, causality, clock','Order and intrinsic lengths','Calibrated causal structure'),
      ('Classical mechanics','A first-order transport rule','Hamiltonian limit'),
      ('Quantitative limit','Endpoint asymptotics','Physical error scale'),
      ('Empirical correspondence','No measurement data','Test against observations'),
      ('Integrated claim','A closed fictional example','All prior physical links')]
    for j,row in enumerate(rows):
        y=278+j*36
        label(M,y,f'P{j}',CYAN,size=10.7,track=0)
        for i,q in enumerate(row):
            x=(106,278,474)[i]
            text(x,y,q,'Medium' if i==0 else 'Text',13.1,WHITE if i<2 else MUTED)
            assert width(q,'Medium' if i==0 else 'Text',13.1)<(163,186,193)[i],q
        rule(y+12)
    para(M,769,'The ledger on page 7 exhausts the fictional clock. It supplies no evidence that our universe has these coordinates, weights, events or laws. The reasons above concern LIMEN alone. They do not revise the source program’s findings.',D,15.1,20.3,end=826)
    link(M,135,D,86,PHYS)

def review():
    page(19,'What survived review','17    /    Adversarial claim review')
    para(M,158,'The user requested adversarial review. We chose all six gates. Three AI workers checked overlapping parts with access to the proposed answer. Agreement counts less here than a test that can detect a wrong answer.',end=225)
    rows=[
        ('G1','Grounding','Fix the original question, time box, evidence conditions and scope. Pin the two source repositories and distinguish the paired specialist packet [6, 7].'),
        ('G2','Faithful case','Represent all events by a clock on a torus. Require a complete sweep, including the six double cones and both singleton endpoints.'),
        ('G3','Challenge map','Attack the corner identifications, connectedness, uniqueness of the clock inverse, launch from rest and precision near extinction.'),
        ('G4','Construction','Build the affine sweep and a separate tetrahedral reconstruction. Change one premise at a time. Compare tracer angles with separately bracketed solutions before projection.'),
        ('G5','Checking','Replay the tests. Compare 63,240 CDF values across 816 integer triples. Detect a missing seam, a reflected seam, hidden coincident events and a wrong chart translation.'),
        ('G6','Release','Bind the checked code, illustrated paper and film to the delivery record. The repository records file inspections, checksums, environment and outstanding limits.')]
    for j,(id_,title,desc) in enumerate(rows):
        y=256+j*72
        rule(y-16)
        label(M,y+4,id_,CYAN,size=11.2)
        text(94,y+4,title,'Medium',15.4,WHITE)
        para(237,y+4,desc,429,13.65,17.25,BODY,end=y+44)
    rule(673)
    label(M,699,'FINDINGS IN THE STIPULATED SCOPE')
    for j,(tag,what) in enumerate([
        ('SUPPORTED_IN_SCOPE','The ledger, finite construction and integer-width inverse.'),
        ('REFUTED_IN_SCOPE','A mark leaving the initial equilibrium in finite path time.'),
        ('NOT_IDENTIFIED_IN_SCOPE','Topology from C alone when seam rules may vary.')]):
        label(M,733+28*j,tag,CYAN,size=9.8,track=0)
        text(237,733+28*j,what,'Text',14.2,WHITE)
    cap(M,825,'No proof-assistant verification, independent human certification or empirical validation is claimed.')

def sources():
    page(20,'Sources and replay','18    /    Reading notes')
    refs=[
        ('John Morgan   /   Lecture II, Morse Theory (2020)','Lemma 1.1 and §1.2. Regular slabs and quadratic models.','https://www.math.columbia.edu/~jmorgan/Lecture_2_MorseTheory.pdf'),
        ('Martin Guest   /   Morse Theory in the 1990’s','§2.3. The weak Morse inequalities bound critical point counts.','https://www.math.utoronto.ca/mgualt/Morse%20Theory/Morse%20theory%201990s.pdf'),
        ('Jacob Lurie   /   Classification of Surfaces (2009)','Lecture 33, Theorem 1. Connected, closed, oriented surfaces.','https://www.math.ias.edu/~lurie/937notes/937Lecture33.pdf'),
        ('D. M. Bradley and R. C. Gupta   /   Sums of independent uniforms','Ann. Inst. Statist. Math. 54 (2002), 689–700. Continuous density, Theorem 1.','https://arxiv.org/abs/math/0411298'),
        ('Allen Hatcher   /   Algebraic Topology','Example 2.48. Mapping tori and reflection of a circle.','https://pi.math.cornell.edu/~hatcher/AT/AT.pdf#page=160'),
        ('Kirtus Justus   /   Adversarial Claim Review','Core 1.0, public edition 532032d. The paired Mathematics and Science 1.0 specifications and the Core edition difference are identified in GROUNDING.md.',ACR),
        ('Kirtus Justus   /   From Prephysical Hypotheses to Physical Models','Z29, c4a3b31. Charter, standards and physical identification map P0–P12.',PHYS),
        ('I. Dynnikov, A. Mal’tsev and S. Novikov   /   Quasiperiodic functions','Russian Math. Surveys 77 (2022), Fig. 13. Equal-weight cosine surface as precedent. Its magnetic trajectories play no part in LIMEN.','https://doi.org/10.4213/rm10085e')]
    y=166
    for j,(title,brief,url) in enumerate(refs):
        label(M,y,f'[{j+1}]',CYAN,size=11.4,track=0)
        text(98,y,title,'Medium',15.1,WHITE)
        text(R,y,'↗','Symbols',14.8,CYAN,'r')
        bot=cap(98,y+19,brief,537)
        link(M,y-17,D,bot-y+2,url)
        y=bot+21
    rule(654)
    heading(M,696,'Reproduce the construction')
    text(M,728,'github.com/KirtusJ/Ontology-Hackathon','Mono',13.8,CYAN)
    link(M,703,D,32,REPO)
    para(M,765,'Run python limen.py for the complete ledger. Use python limen.py at 7/2 for one exact state. The repository contains the simulator, proofs, rendering source and audit record. The examples, text and graphics were developed with OpenAI Codex. The original instrumental score was generated with Sound.',D,14.7,19.4,end=828)

def build(target,proof=False):
    global c,plates
    for name,src in faces().items():
        pm.registerFont(TTFont(name,src))
    plates=ROOT/'build'/'plates'
    if proof:plates=plates/'proof'
    target.parent.mkdir(exist_ok=True,parents=True)
    # Fixed source epoch is the start of the commissioned work, in UTC.
    existing = os.environ.get('SOURCE_DATE_EPOCH')
    if existing is None:
        os.environ['SOURCE_DATE_EPOCH'] = '1798388404'
    try:
        c=Canvas(str(target),pagesize=(W,H),pageCompression=1,invariant=1,lang="en")
    finally:
        if existing is None:
            del os.environ['SOURCE_DATE_EPOCH']
    c.setCreator('LIMEN / book.py')
    c.setKeywords('LIMEN, topology, Morse theory, level sets, mathematical fiction')
    c.setTitle('LIMEN | A universe in eight events')
    c.setAuthor('Ontology Hackathon / OpenAI Codex')
    c.setSubject('A fictional level-set universe, exact simulation and adversarial tests')
    for part in [cover,givens,sheets,ledger,pinches,endpoints,motion,measure,inverse,rivals,controls,engine,film,scope,review,sources]:
        part()
    assert len(HEADINGS)==20
    if FLOW: raise ValueError(FLOW)
    c.save()
    print(target, target.stat().st_size,'bytes',len(HEADINGS),'pages')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('target',type=Path)
    parser.add_argument('--proof',action='store_true')
    args=parser.parse_args()
    build(args.target,args.proof)
