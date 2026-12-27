"""Vector type and the model-time rail. Coordinates refer to a 1920x1080 plate."""
from functools import lru_cache
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont
from typography import faces
from geometry import clock, camera, GATES, END, MID, OPEN, FPS, smooth

CYAN = (46,222,255)
WHITE = (248,252,255)
GREY = (166,193,201)
RULE = (65,90,103)

# Captions locate the geometry in the evolving chart. No matter or signal speed.
CUES = [
    (4, 9.4, "At time zero, one point holds the entire world."),
    (9.4, 15.0, "A surface opens. It is all of space."),
    (15., 20.8, "The lines trace earlier positions of the bright marks."),
    (20.8, 26., "Each of the three directions wraps around."),
    (26., 30., "Opposite tips approach a shared seam."),
    (30., 34., "The tips meet. A tunnel opens."),
    (34., 38., "A second tunnel opens across another seam."),
    (38., 42., "A third opening changes the genus to three."),
    (42., 46., "Every repeating patch belongs to one world."),
    (46., 50., "One tunnel pinches shut."),
    (50., 54., "The next pinch leaves a single tunnel."),
    (54., 59.2, "The last tunnel closes. The surface has genus zero."),
    (59.2, 65., "A half-turn in every direction swaps past and future."),
    (65., 71., "Now the lines trace the paths ahead."),
    (71., 76., "All three angles approach half a turn."),
    (76., 80., "The surface contracts to a single event."),
]


class TypeLayer:
    def __init__(self,dims):
        self.scale = dims[0]/1920.
        self.w, self.h = dims
        self.paths = faces()
        self.striph = round(166*self.scale)
        self.first = True

    @lru_cache(None)
    def font(self, name, size):
        return ImageFont.truetype(self.paths[name],round(size*self.scale))

    def point(self,x,y):
        return round(x*self.scale),round(y*self.scale)-self.off

    def color(self, rgb, alpha):
        return rgb+(min(255,max(0,round(alpha*255))),)

    def line(self, points, rgb, a=1., weight=1):
        self.pen.line([self.point(x,y) for x,y in points],fill=self.color(rgb,a),width=max(1,round(weight*self.scale)),joint="curve")

    def text(self,x,y,s,name="Text",size=30,rgb=WHITE,a=1.,anchor="lm",tracking=0.):
        f=self.font(name,size)
        color=self.color(rgb,a)
        if not tracking:
            self.pen.text(self.point(x,y),s,fill=color,font=f,anchor=anchor)
            return
        dx=[f.getlength(c)/self.scale+tracking for c in s]
        if anchor=="mm":
            x-=(sum(dx)-tracking)*.5
        for c,step in zip(s,dx):
            self.pen.text(self.point(x,y),c,fill=color,font=f,anchor="lm")
            x+=step

    def disc(self,x,y,r,rgb,a):
        self.pen.ellipse((*self.point(x-r,y-r),*self.point(x+r,y+r)),fill=self.color(rgb,a))

    def mark(self,x,y,w,a,twist=0):
        for j in range(3):
            phi=.42+j*math.pi/3.+twist
            pts=[]
            for k in range(101):
                u=k*math.pi/50
                xx=w*math.cos(u)
                yy=.44*w*math.sin(u)
                pts.append((x+math.cos(phi)*xx-math.sin(phi)*yy,y+math.sin(phi)*xx+math.cos(phi)*yy))
            self.line(pts,CYAN,a,w*.064)
        self.disc(x,y,.092*w,WHITE,a)

    def canvas(self,height,offset):
        self.off=offset
        self.img=Image.new("RGBA",(self.w,height))
        self.pen=ImageDraw.Draw(self.img)

    def write(self,tex):
        tex.write(self.img.tobytes(),viewport=(0,self.off,self.w,self.img.height))

    def update(self,frame,tex):
        r,second=clock(frame)
        t=12.-r if second else r
        s=frame/FPS
        if frame<OPEN or frame>=END:
            self.first=True
            self.canvas(self.h,0)
            if frame<OPEN:
                a=smooth(0,.7,s)*(1.-smooth(3.,3.95,s))
                self.mark(960,368,51,a,.32*s)
                self.text(960,531,'LIMEN','Display',159,WHITE,a,'mm',39)
                self.text(960,694,'A UNIVERSE IN EIGHT EVENTS','Mono',26,CYAN,a,'mm',5)
            else:
                a=smooth(80.48,81.04,s)*(1.-smooth(83.3,83.98,s))
                self.text(960,444,'12.000000','Mono',29,CYAN,a,'mm',3)
                self.text(960,533,'One point.','Display',74,WHITE,a,'mm')
                self.text(960,630,'Beyond it, the world is empty.','Text',36,GREY,a,'mm')
            self.write(tex)
            return

        if self.first:
            self.canvas(self.h,0)
            self.write(tex)
            self.first=False
        a=smooth(4.,4.7,s)*(1.-smooth(79.35,80.,s))
        self.canvas(self.striph,0)
        self.mark(112,83,24,a)
        self.text(158,83,'LIMEN','Display',31,WHITE,a,'lm',6)
        self.line([(306,70),(306,96)],RULE,a,1)
        phase = '01   OPENING' if t<3 else ('02   TRANSIT' if t<9 else '03   CLOSING')
        self.text(336,83,phase,'Mono',21,CYAN,a)
        reading = f'{t:09.6f}'
        if 0 < r < .001:
            reading = (('12 - ' if second else '')+f'{r:.3e}')
        self.text(1828,81,reading,'Mono',33,WHITE,a,'rm')
        self.text(1828-len(reading)*19.8-23,82,'TIME','Mono',19,CYAN,a,'rm')
        self.write(tex)

        self.canvas(self.striph,self.h-self.striph)
        for left,right,caption in CUES:
            if left<=s<right:
                opacity=a*smooth(left,left+.38,s)*(1.-smooth(right-.36,right,s))
                self.text(94,938,caption,'Medium',34,WHITE,opacity)
                break
        if t in (0,12):
            genus='POINT'
        elif any(abs(t-x)<.18 for x in GATES[1:-1]):
            index=min(range(6),key=lambda k:abs(t-GATES[k+1]))
            g=(0,1,2,3,2,1,0)
            genus=f'GENUS  {g[index]} → {g[index+1]}'
        else:
            genus='GENUS  '+str(sum(r>g for g in (3,4,5)))
        self.text(1826,940,genus,'Mono',23,CYAN,a,'rm')
        rail=lambda x:94.+1732*x/12.
        self.line([(94,990),(1826,990)],RULE,a,1.)
        self.line([(94,990),(rail(t),990)],CYAN,a,2.)
        for g in GATES:
            color=CYAN if t>=g else GREY
            self.line([(rail(g),982),(rail(g),998)],color,a,1.5)
            self.text(rail(g),1025,str(g),'Mono',20,color,a,'mm')
        self.disc(rail(t),990,6,WHITE,a)
        self.write(tex)
