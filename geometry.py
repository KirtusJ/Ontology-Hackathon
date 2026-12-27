"""L1 on the screen. Finite double precision geometry, independent of the topology solver.

All quantities use model-clock units except for camera and exposure parameters.
The clock is represented relative to the nearer endpoint so even the last frames
need no inverse cosine of a number rounded up to one.
"""
from itertools import product
import math
import numpy as np

W = np.array((3., 4., 5.))
GATES = (0, 3, 4, 5, 7, 8, 9, 12)
FPS = 30
COUNT = 84 * FPS
OPEN = 4 * FPS
FIRST = 30 * FPS
MID = 42 * FPS
END = 80 * FPS
SIGNS = np.array(list(product((-1., 1.), repeat=3)))
PI = math.pi


def smooth(a, b, x):
    f = min(1., max(0., (x - a)/(b - a)))
    return f*f*(3.-2.*f)


def clock(frame):
    """Distance to the nearer endpoint and use of the antipodal chart."""
    s = min(frame, 2*MID - frame)
    if s <= OPEN:
        return 0., frame > MID
    if s < FIRST:
        u = (s-OPEN)/(FIRST-OPEN)
        return 3.*u**5*(1. + 17./6.*(1.-u)), frame > MID
    return 3. + (s-FIRST)/(4.*FPS), frame > MID


def section(r):
    """Intersect the 12 box edges and order the polygon in projection onto xy."""
    if not 0 < r <= 6:
        raise ValueError("interior distance must be in (0,6]")
    vertices = set()
    for i in range(3):
        j, k = (i+1)%3, (i+2)%3
        for a, b in product((0., W[j]),(0., W[k])):
            x = r - (a+b)
            if 0 <= x <= W[i]:
                v = [0.,0.,0.]
                v[i], v[j], v[k] = x,a,b
                vertices.add(tuple(v))
    v = np.array(sorted(vertices))
    c = v.mean(axis=0)
    v = v[np.argsort(np.arctan2(v[:,1]-c[1], v[:,0]-c[0]))]
    return c, v


def triangular_grid(n):
    """Barycentric weights on one triangle. Squaring suppresses the inverse-sine
    derivative at the faces. Corresponding edges on paired patches agree."""
    bary, indices = [], []
    for i in range(n+1):
        for j in range(n-i+1):
            k = len(bary)
            bary.append((i*i,j*j,(n-i-j)**2))
            if i+j < n:
                m = k+n-i+1
                indices += [k, k+1, m]
                if i+j < n-1:
                    indices += [k+1, m+1, m]
    b = np.asarray(bary, dtype=np.float64)
    return (b/b.sum(axis=1,keepdims=True)).astype('f4'), np.array(indices,'i4')


def camera(r, second, seconds):
    t = 12-r if second else r
    # The focus crosses the middle of a cell at the change of local origin.
    center = PI * (smooth(4.65,7.35,t) - int(second))
    span = 2*math.sqrt(r/3.)
    scale = span*(1.47 + .31*smooth(1.2,3.35,r) + .24*smooth(3.75,5.7,r))
    # A growing point in a magnified chart. The field shrinks at the end.
    # Leave the first and last marks unresolved until the camera opens up.
    scale += .018 * (1.-smooth(0.,.021,r))
    # Glide close to the skin, then pull back to see the copies meet.
    scale *= (1.-.134*math.exp(-((math.log(r+.000001)+1.4)/1.15)**2))
    yaw = .66 + seconds*.068 + .23*math.sin(seconds*.17)
    pitch = .29 + .27*math.sin(.124*seconds - .5)
    roll = .115*math.sin(.11*seconds)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    rot = np.array([[cr,-sr,0],[sr,cr,0],[0,0,1.]]) @ np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]) @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    return center, scale, rot


def instances(r, center, height):
    """One pack per sign octant and visible translated copy."""
    mid, vertices = section(r)
    # Store sqrt inverse arguments through the weighted interpolation in shader.
    tris = np.stack([np.broadcast_to(mid,vertices.shape),vertices,np.roll(vertices,-1,axis=0)],axis=1)/W
    mx = 2*np.arcsin(np.sqrt(vertices.max(axis=0)/W))
    offsets = np.array(list(product((-2*PI,0,2*PI),repeat=3))) - center
    offset = np.repeat(offsets,8,axis=0)
    sign = np.tile(SIGNS,(len(offsets),1))
    edge = offset+sign*mx
    near = np.where(offset*edge<=0,0,np.minimum(abs(offset),abs(edge)))
    mask = np.linalg.norm(near,axis=1) < height*1.28
    places = np.column_stack([sign[mask],offset[mask]])
    return np.column_stack([np.tile(tris.reshape(len(tris),9),(len(places),1)),
                            np.repeat(places,len(tris),axis=0)]).astype('f4')
