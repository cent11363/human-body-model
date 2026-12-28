import os;WORK=os.environ.get('BODY_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))+'/'
import json,re,os,numpy as np,fast_simplification as fs
from multiprocessing import Pool
from scipy import ndimage as nd
from names import info,SKIP
D=WORK+'bp3d/assets/BodyParts3D_data/stl/'; O=WORK+'raw/'; os.makedirs(O,exist_ok=True)
DT=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
def load(i):
    v=np.fromfile(D+i+'.stl',dtype=DT,offset=84)['v'].reshape(-1,3)
    q=np.round(v*200).astype(np.int64)+2**20
    key=(q[:,0]<<42)|(q[:,1]<<21)|q[:,2]
    _,ix,inv=np.unique(key,return_index=True,return_inverse=True)
    f=inv.reshape(-1,3); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    return v[ix].astype(np.float32),f.astype(np.int32)
def area(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; return .5*np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()
BOOST={'heart':1.7,'brain':1.1,'bone':1.35,'tooth':1.0,'artery':1.3,'vein':1.2,'resp':1.3,'skin':2.6,'muscle':.8}
def axis(v):
    c=v.mean(0); u,s,vt=np.linalg.svd(v[::max(1,len(v)//4000)]-c,full_matrices=False); s=s/np.sqrt(len(u)); return c,vt[0],s
def tendon(v,vo):
    c,ax,s=axis(vo); el=s[0]/max(s[1],1e-3)
    if el<3: return np.zeros(len(v)),ax
    t=(vo-c)@ax; lo,hi=t.min(),t.max(); N=30; b=np.clip(((t-lo)/(hi-lo)*N).astype(int),0,N-1); r=np.zeros(N)
    for i in range(N):
        p=vo[b==i]
        if len(p)>3: r[i]=np.linalg.norm(p-p.mean(0),axis=1).mean()
    r=nd.gaussian_filter1d(r,1,mode='nearest'); r/=r.max()
    w=np.clip((.62-r)/.25,0,1); x=(np.arange(N)+.5)/N; w*=np.clip((abs(x-.5)-.12)/.12,0,1)
    return np.interp(((v-c)@ax-lo)/(hi-lo),x,w),ax
def work(a):
    i,name=a; k=re.sub(r'\b(left|right) ','',name)
    if k in SKIP: return None
    m=dict(info(k)); side='L' if re.search(r'\bleft\b',name) else 'R' if re.search(r'\bright\b',name) else ''
    v,f=load(i); A=area(v,f); t=int(np.clip(18*np.sqrt(A)*BOOST.get(m['sys'],1),260,70000))
    if k in('bronchus','pulmonary artery','pulmonary vein'): t=20000
    if k=='skin': t=170000
    vo=v
    for g in (4,6,7,8,9,10):
        if len(f)>t*1.12: v,f=fs.simplify(v,f,target_reduction=1-t/len(f),agg=g)
    w=np.zeros(len(v)); ax=None
    if m['sys']=='muscle': w,ax=tendon(v,vo)
    if k in('calcaneal tendon','iliotibial tract','linea alba','inguinal ligament','flexor retinaculum of wrist','long plantar ligament','aponeurosis of epicranius','intermediate tendon','tendinous arch of levator ani') or k.startswith('interosseous membrane'): w[:]=1
    save(i,v,f,w)
    m.update(id=i,en=re.sub(', nsn','',name),k=k,side=side,ax=None if ax is None else [round(float(ax[0]),3),round(float(ax[2]),3),round(float(-ax[1]),3)])
    return m
def save(i,v,f,w):
    v=np.c_[v[:,0],v[:,2],-v[:,1]].astype(np.float32)
    np.savez(O+i+'.npz',v=v,f=f.astype(np.uint32),w=w.astype(np.float32))
if __name__=='__main__':
    o=json.load(open(WORK+'scan.json')); o.sort(key=lambda x:-x[2])
    with Pool(2) as p: M=[m for m in p.imap_unordered(work,[(x[0],x[1]) for x in o],chunksize=4) if m]
    json.dump(M,open(WORK+'meta.json','w'),ensure_ascii=False)
    n=sum(len(np.load(O+m['id']+'.npz')['f']) for m in M); print(len(M),n)
