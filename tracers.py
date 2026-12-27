"""Deterministic sample of nonstationary orbits, for visualization only.

With signed nonzero a, tan(theta_i/2) = a_i exp(s). In the late chart,
tan((theta_i-pi)/2) = -exp(-s)/a_i. Solve for a common positive multiplier
of the chart vector. Stay close to the appropriate pole to avoid cancellation.
"""
import numpy as np
from geometry import W, PI

def launch(count):
    # Low-discrepancy spiral on a sphere. Phase offset avoids the coordinate planes.
    k = np.arange(count, dtype='f8')+.5
    z = 1.-2*k/count
    a = 2*np.pi*k*((5**.5-1)*.5)+.16
    s = np.sqrt(1.-z*z)
    out=np.stack([s*np.cos(a),s*np.sin(a),z],axis=1)
    if abs(out).min()==0:
        raise ValueError('A chosen orbit is exceptional')
    return out


def positions(a,r,second,rounds=34):
    """Vectorized bisection in log scale. Returns positions and clock residual."""
    if not 0 < r <= 6:
        raise ValueError('use interior times')
    v = -1/a if second else a
    x,y,z=(v*v).T.copy()
    # k=exp(2s)/r (or exp(-2s)/r). Lower end gives sum w q <= r/2,
    # upper end makes all q >= r/12. Work in base two.
    lo = np.log2(0.5/(3*x+4*y+5*z))
    hi = np.log2(1./((12.-r)*np.minimum(np.minimum(x,y),z)))
    for _ in range(rounds):
        h = (lo+hi)*.5
        u = np.exp2(h)
        d = u*r
        a0 = (3*x/(1.+d*x)+4*y/(1.+d*y)+5*z/(1.+d*z))*u
        islow=a0<1.
        lo = np.where(islow,h,lo)
        hi = np.where(islow,hi,h)
    loc=2*np.arctan(v*np.sqrt(r*np.exp2((lo+hi)*.5))[:,None])
    err=np.max(np.abs((np.sin(loc*.5)**2*W).sum(axis=1)-r))
    return loc,err


def pack(a,r,second,center,scale):
    p,err=positions(a,r,second)
    d=p-center
    weight=.20+.80*((np.arange(len(p))*.41421356237)%1.)**5
    packs=[]
    for x in (-1,0,1):
        for y in (-1,0,1):
            for z in (-1,0,1):
                o=2*PI*np.array((x,y,z))
                if (np.max(np.abs(o-center))-PI)>1.23*scale:
                    continue
                rel=(d+o)/scale
                keep=(rel*rel).sum(axis=1)<1.23**2
                if np.any(keep):
                    packs.append(np.column_stack([rel[keep],weight[keep]]))
    return np.concatenate(packs).astype('f4') if packs else np.empty((0,4),'f4')
