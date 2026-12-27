"""Headless OpenGL 3.3 render of the LIMEN angular cover."""
import argparse
import math
from pathlib import Path
import time
import numpy as np
import moderngl as gl
from PIL import Image
from geometry import (COUNT, END, FIRST, FPS, GATES, MID, OPEN, camera, clock,
                      instances, smooth, triangular_grid)

SHADERS = Path(__file__).resolve().parent/'shaders'
def shader(name):
    return (SHADERS/name).read_text(encoding='utf8')

class Screen:
    def __init__(self, width=1920, steps=62, aa=4, hud=False):
        height = width*9//16
        self.dims = (width,height)
        self.width = width
        self.c = c = gl.create_standalone_context(require=330)
        self.world = w = c.program(vertex_shader=shader('world.vert'),fragment_shader=shader('world.frag'))
        self.finish = f = c.program(vertex_shader=shader('screen.vert'),fragment_shader=shader('finish.frag'))
        self.overlay = c.texture(self.dims,4)
        self.overlay.write(bytes(width*height*4))
        f['overlay'].value=1
        f['surface'].value=0
        f['size'].value=math.log2(width/1920.)
        self.bright=c.texture(self.dims,4,dtype='f2')
        self.bright.repeat_x=self.bright.repeat_y=False
        self.fbo=c.framebuffer([self.bright])
        self.scene=c.simple_framebuffer(self.dims,samples=aa,dtype='f2')
        self.output=c.simple_framebuffer(self.dims)
        bary, idx=triangular_grid(steps)
        self.group=c.buffer(reserve=27*8*6*15*4,dynamic=True)
        self.mesh=c.vertex_array(w,[(c.buffer(bary),'3f','bary'),(self.group,'3f 3f 3f 3f 3f /i','A','B','C','signs','offset')],index_buffer=c.buffer(idx))
        self.post=c.vertex_array(f,[])
        from tracers import launch
        self.seeds=launch(6144)
        self.mark=c.program(vertex_shader=shader('mark.vert'),fragment_shader=shader('mark.frag'))
        self.points=c.buffer(reserve=27*len(self.seeds)*16,dynamic=True)
        self.mark['pixel'].value=width/1920.
        self.mark_vao=c.simple_vertex_array(self.mark,self.points,'xyzL')
        self.path=c.program(vertex_shader=shader('path.vert'),fragment_shader=shader('path.frag'))
        self.starts=c.buffer(reserve=512*12,dynamic=True)
        self.path_vao=c.vertex_array(self.path,[(self.starts,'3f /i','point')])
        self.hud=None
        if hud:
            from labels import TypeLayer
            self.hud=TypeLayer(self.dims)

    def draw(self,frame,at=None,pose=None):
        sec=frame/FPS
        r, second = clock(frame) if at is None else (min(at,12.-at),at>6)
        c,w,f=self.c,self.world,self.finish
        self.scene.use()
        self.scene.clear()
        c.enable_only(gl.BLEND)
        c.blend_func=(gl.ONE,gl.ONE)
        if r>0:
            center,scale,rotation = camera(r,second,sec) if pose is None else pose
            group=instances(r,center,scale)
            self.group.write(group)
            w['camera'].write(rotation.T.copy().astype('f4'))
            w['seconds'].value=sec
            w['scale'].value=scale
            w['side'].value=-1. if second else 1.
            w['radius'].value=r
            reveal = (smooth(12.,16.6,sec)*(1.-smooth(18.4,22.5,sec))
                      +smooth(60.,65.,sec)*(1.-smooth(71.,75.,sec))) if at is None else 0.
            w['reveal'].value=reveal
            self.mark['reveal'].value=reveal
            self.mesh.render(instances=len(group))
            from tracers import pack
            points=pack(self.seeds,r,second,center,scale)
            if len(points):
                c.enable(gl.PROGRAM_POINT_SIZE)
                self.mark['camera'].write(rotation.T.copy().astype('f4'))
                self.points.write(points)
                self.mark_vao.render(mode=gl.POINTS,vertices=len(points))
                if reveal>0:
                    # The path shots are wholly within the unwrapped pole chart.
                    assert center==0. and r<1.5 and len(points)==len(self.seeds)
                    traces=points[::24,:3].copy()
                    self.starts.write(traces)
                    self.path['reveal'].value=reveal
                    self.path['scale'].value=scale
                    self.path['camera'].write(rotation.T.copy().astype('f4'))
                    self.path_vao.render(mode=gl.TRIANGLE_STRIP,vertices=130,instances=len(traces))
        c.copy_framebuffer(self.fbo,self.scene)
        self.bright.build_mipmaps(max_level=max(6,math.ceil(6+math.log2(self.width/1920.))))
        self.bright.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.output.use()
        c.enable_only(0)
        self.bright.use(location=0)
        f['exposure'].value=1.
        f['labelFade'].value=1. if self.hud else 0.
        f['halo'].value=(1.-smooth(0.,.0000002,r)) * smooth(OPEN-12,OPEN,frame)*(1.-smooth(END,END+16,frame))
        if self.hud:
            self.hud.update(frame,self.overlay)
        self.overlay.use(location=1)
        self.post.render(vertices=3)
        return self.output.read(components=3,alignment=1)

    def image(self,*args,**kwargs):
        return Image.frombytes("RGB",self.dims,self.draw(*args,**kwargs)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--steps',type=int,default=58)
    p.add_argument('--aa',type=int,default=4)
    p.add_argument('--hud',action='store_true')
    p.add_argument('--frames',type=int,nargs='+',default=[160,460,730,900,1035,1170,1260,1380,1620,1900,2220,2370])
    args=p.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    screen=Screen(args.width,args.steps,args.aa,args.hud)
    for n in args.frames:
        s=time.perf_counter()
        im=screen.image(n)
        print('frame',n,clock(n),round(time.perf_counter()-s,3),screen.c.error,flush=True)
        im.save(args.directory/f'f{n:04d}.png',compress_level=2)
