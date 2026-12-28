import numpy as np,ctypes,json,os,fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/sdf.so')
F=lambda a:np.ascontiguousarray(a,np.float32).ctypes.data_as(ctypes.c_void_p)
A=lambda *a:np.array(a,float)
def _q(t,op,k,a,b,ra=0,rb=0,c=(0,0,1)): return [t,op,k,*a,*b,ra,rb,*c]+[0]*6
def rc(a,b,ra,rb=None,k=2): return [_q(0,0,k,a,b,ra,ra if rb is None else rb)]
def el(c,r,d=(0,0,1),k=2): r=(r,r,r) if np.isscalar(r) else r; return [_q(1,0,k,c,r,0,0,d)]
def tri(a,b,c,th,k=1): return [_q(2,0,k,a,b,th,0,c)]
def sub(ps,k=1): return [[p[0],1,k]+p[3:] for p in ps]
def K(ps,k): return [[p[0],p[1],k]+p[3:] for p in ps]
def spl(P,n=None,step=3):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]
    if n is None: n=max(3,int(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/step))
    return CubicSpline(d,P)(np.linspace(0,d[-1],n)) if len(P)>2 else np.linspace(P[0],P[-1],n)
def rad(r,n): r=np.atleast_1d(np.array(r,float)); return np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r)
def tube(P,r,step=3,k=0,n=None):
    q=spl(P,n,step); R=rad(r,len(q)); return sum((rc(q[i],q[i+1],R[i],R[i+1],k) for i in range(len(q)-1)),[])
def sheet(G,th,k=0): # G[i][j]=点の格子
    G=np.array(G,float); o=[]; t=lambda i,j:th if np.isscalar(th) else th[i]
    for i in range(len(G)-1):
        for j in range(len(G[0])-1): o+=tri(G[i,j],G[i+1,j],G[i,j+1],t(i,j),k)+tri(G[i+1,j],G[i+1,j+1],G[i,j+1],t(i,j),k)
    return o
def mir(ps): 
    o=[]
    for p in ps:
        p=list(p); p[3]*=-1
        if p[0]!=1: p[6]*=-1
        p[11]*=-1; o.append(p)
    return o
def bbox(ps,pad):
    lo=np.full(3,1e9); hi=-lo
    for p in ps:
        if p[1]: continue
        a=np.array(p[3:6]); b=np.array(p[6:9]); c=np.array(p[11:14])
        if p[0]==0: r=max(p[9],p[10]); Q=[a-r,a+r,b-r,b+r]
        elif p[0]==1: r=max(b); Q=[a-r,a+r]
        else: r=p[9]; Q=[a-r,a+r,b-r,b+r,c-r,c+r]
        lo=np.minimum(lo,np.min(Q,0)); hi=np.maximum(hi,np.max(Q,0))
    return lo-pad,hi+pad
def field(ps,o,h,n):
    out=np.empty(n,np.float32); P=np.array(ps,np.float32); L.prims(len(P),F(P),F(o),ctypes.c_float(h),*map(int,n),out.ctypes.data_as(ctypes.c_void_p)); return out
def grid(ps,h,pad=None,G=None):
    lo,hi=bbox(ps,pad if pad else 3*h)
    if G: lo=G[0]+np.floor((lo-G[0])/h)*h
    return lo,np.ceil((hi-lo)/h).astype(int)+1
def mc(D,o,h,lev=0.):
    if D.min()>=lev or D.max()<=lev: return None
    D=np.pad(D,1,constant_values=5); v,f,_,_=marching_cubes(D,lev); return (v-1)*h+o,f
def area(v,f): a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; return .5*np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()
def simp(v,f,t):
    v=v.astype(np.float32); f=f.astype(np.int32)
    for g in(4,6,8,9):
        if len(f)>t*1.1: v,f=fs.simplify(v,f,target_reduction=1-t/len(f),agg=g)
    return v,f
