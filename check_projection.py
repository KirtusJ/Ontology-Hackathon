"""Numerical controls for the curved triangles, before rasterization.

Re-execute the production vertex shader using transform feedback (GL 3.3).
For each distinct positive-radius frame, each fan and one sign sheet, compute
vertex clock residuals, actual centroid residuals, and a Taylor majorant.
The late chart and all sign flips and cell copies have the same underlying
local clock by symmetry. The check concerns the local angular positions,
not screen-space coordinates, clipping, normal shading, typography or video.

This is a numerical evaluation of an analytic inequality, not interval arithmetic.
"""
from __future__ import annotations
import argparse
import json
import numpy as np
import moderngl as gl
from geometry import W, OPEN, MID, clock, triangular_grid, instances, camera
from render import shader


def defects(triangles, r):
    """Return worst vertex, centroid and Taylor residuals relative to r."""
    def relative(a):
        return np.max(np.abs(np.sum(np.sin(.5*a)**2*W,axis=-1)/r-1))
    # Angle range in each coordinate. On a convex combination, the
    # variance in that coordinate is at most one quarter of its span².
    span = np.ptp(triangles,axis=1)
    bound = np.max(np.sum(span**2*W,axis=-1))/(16*r)
    vertex = relative(triangles)
    observed = relative(np.mean(triangles,axis=1))
    if not np.isfinite(vertex+observed+bound) or observed>vertex+bound+1e-12:
        raise ArithmeticError((vertex,observed,bound))
    return np.array([vertex,observed,vertex+bound])


def inspect(steps=84, stride=1):
    if steps<2 or stride<1: raise ValueError("invalid grid")
    ctx=gl.create_standalone_context(require=330)
    # Some implementations require a complete framebuffer for transform.
    target=ctx.simple_framebuffer((1,1))
    target.use()
    p=ctx.program(vertex_shader=shader('world.vert'),varyings=['loc','d'])
    bary,idx=triangular_grid(steps)
    idx=idx.reshape(-1,3)
    group=ctx.buffer(reserve=6*15*4,dynamic=True)
    vao=ctx.vertex_array(p,[(ctx.buffer(bary),'3f','bary'),(group,'3f 3f 3f 3f 3f /i','A','B','C','signs','offset')])
    output=ctx.buffer(reserve=len(bary)*6*6*4)
    largest=np.zeros(3)
    witness=[None]*3
    total=total_verts=0
    frames=sorted(set(range(OPEN+1,MID+1,stride)) | {OPEN+1,MID,899,900,901,1019,1020,1021,1139,1140,1141})
    for f in frames:
        r,second=clock(f)
        center,height,rotation=camera(r,second,f/30)
        data=instances(r,center,height)
        unique=np.unique(data[:,:9],axis=0)
        count=len(unique)
        pack=np.column_stack((unique,np.ones((count,3)),np.zeros((count,3)))).astype('f4')
        group.write(pack)
        p['scale'].value=height
        p['camera'].write(rotation.T.copy().astype('f4'))
        vao.transform(output,mode=gl.POINTS,vertices=len(bary),instances=count)
        if ctx.error!='GL_NO_ERROR':raise RuntimeError('transform feedback failure')
        a=np.frombuffer(output.read(size=count*len(bary)*24),dtype='f4').reshape(count,len(bary),6)
        v=a[:,:,:3].astype(np.float64)
        tri=v[:,idx,:].reshape(-1,3,3)
        err=defects(tri,r)
        for j in np.where(err>largest)[0]: witness[j]=int(f)
        largest=np.maximum(largest,err)
        total+=len(tri)
        total_verts+=count*len(bary)
    # An intentionally broken triangle must defeat the vertex threshold.
    bad = defects(np.array([[[0.,0.,0.],[0.,0.,0.],[0.,0.,0.]]]),1.)
    if bad[0]<.999:raise ValueError('failed wrong-position control')
    report=dict(renderer=ctx.info['GL_RENDERER'],version=ctx.info['GL_VERSION'],
                distinct_distances=len(frames),steps=steps,triangles=total,vertices=total_verts,
                max_relative=dict(zip(('vertex','centroid','taylor_upper_estimate'),map(float,largest))),
                frame_witnesses=witness,zero_triangle_control=float(bad[0]))
    print(json.dumps(report,indent=2))
    if steps==84 and (largest[0]>2e-4 or largest[1]>.002):
        raise ValueError('vertex or centroid exceeds the declared numerical test threshold')
    return report


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--steps',type=int,default=84)
    ap.add_argument('--stride',type=int,default=1)
    inspect(**vars(ap.parse_args()))
