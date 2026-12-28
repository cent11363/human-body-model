from muscles import *
WORK=os.environ.get('HEN_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'));os.makedirs(WORK,exist_ok=True)
import lib;lib_=lib.L
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
import time;T0=time.time()
OUT=WORK+'/raw/';os.makedirs(OUT,exist_ok=True);SC=4.;META=[]
hG=.8;G0=A(-78,-3,-180.);
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def main_only(v,f,frac=.1):
    n=len(v);_,l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)
    c=np.bincount(l[f[:,0]],minlength=l.max()+1);k=(c>=frac*c.max())[l[f[:,0]]];f=f[k];u,i=np.unique(f,return_inverse=True);return v[u],i.reshape(-1,3)
def loft(P,r,seg=8):
    q=spl(P,step=2.5);R=rad(r,len(q));t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t[0],[.3,.5,.8]);V=[];n=len(q)
    for i in range(n):
        u=u-t[i]*(u@t[i]);u/=np.linalg.norm(u);w=np.cross(t[i],u);a=np.linspace(0,2*np.pi,seg,endpoint=False);V.append(q[i]+R[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.r_[np.concatenate(V),q[:1],q[-1:]];f=[]
    for i in range(n-1):
        for j in range(seg): a,b=i*seg+j,i*seg+(j+1)%seg;f+=[[a,b,b+seg],[a,b+seg,a+seg]]
    e=n*seg
    for j in range(seg): f+=[[e,(j+1)%seg,j],[e+1,e-seg+j,e-seg+(j+1)%seg]]
    return V,np.array(f)
def save(p,v,f,w=None,tgt=None,i=None,ax=None):
    ar=area(v,f); t=int(np.clip(tgt or 34*np.sqrt(ar)+60,120,60000))
    v2,f2=simp(v,f,t)
    if w is not None and len(v2)!=len(v): w=w[cKDTree(v).query(v2)[1]]
    if w is None: w=np.zeros(len(v2))
    i=i or f"C{len(META)}"; np.savez(OUT+i+'.npz',v=(v2*SC).astype(np.float32),f=f2.astype(np.uint32),w=np.clip(w,0,1).astype(np.float32))
    m={k:x for k,x in p.items() if k not in('prims','order','st','ten','tt','cut') and x!='' and x is not None}; m['id']=i
    if ax is not None: m['ax']=[round(float(a),3) for a in ax]
    META.append(m)
class Vol: # 全身の格子に合併した場
    def __init__(s): s.o=G0;s.n=np.ceil((A(78,440,205)-G0)/hG).astype(int);s.D=np.full(s.n,9.,np.float32)
    def add(s,D,o):
        a=np.round((o-s.o)/hG).astype(int);b=a+D.shape;c=np.maximum(a,0);e=np.minimum(b,s.n);sl=tuple(slice(*x) for x in zip(c,e)); s.D[sl]=np.minimum(s.D[sl],D[tuple(slice(p-q,r-q) for p,q,r in zip(c,a,e))])
    def at(s,o,h,n):
        g=[(o[i]+np.arange(n[i])*h-s.o[i])/hG for i in range(3)]; return map_coordinates(s.D,np.meshgrid(*g,indexing='ij'),order=1,cval=9.,output=np.float32)
bone=Vol()
for p in PARTS:
    if p['sys'] in('bone','cart'):
        o,n=grid(p['prims'],hG,3,(G0,)); bone.add(field(p['prims'],o,hG,n),o)
print('bone field',time.time()-T0)
# ---------- 体の外形
E=el((0,206,-6),(55,56,100),(0,.06,1))+el((24,186,34),(38,37,64),(0,.1,1),14)+el((-24,186,34),(38,37,64),(0,.1,1),14)+el((0,204,-78),(46,42,56),(0,.12,1),14)+el((0,257,-132),(20,15,34),(0,.2,-1),16)+el((-14,240,100),(19,20,18),k=10)+rc((0,232,70),(0,244,96),32,20,18)
E+=rc((0,251,58),(0,248,-20),19,20,14)+rc((0,248,-20),(0,248,-110),20,17,12)+el((0,229,-116),(21,20,20),k=12)+el((0,262,-138),(13,12,22),(0,.2,-1),12)
E+=rc((-27,236,86),(27,236,86),17,17,14)+rc((0,200,90),(0,186,84),12,12,14)
for s_ in(1,-1): E+=rc((s_*25,246,64),(s_*24,244,-14),15,13,12)
E+=[q for q in K(tube([nk(s) for s in np.linspace(.02,.97,16)],[23,17.5,15.4,14.4,14],k=6,n=20),6)]
HD=rc(h(7,-8.5,-8),h(5.4,-8.5,21),7.6,5.2,4)+rc(h(-7,-8.5,-8),h(-5.4,-8.5,21),7.6,5.2,4)+el(h(0,1.5,-3),(15.6,15,18.5),HF)+el(h(0,1,13),(12.5,12.5,14),HF,6)+rc(h(0,-6,4),h(0,-4,28),10,6.4,5)
E+=K(HD,6)
LEG=rc((38,226,-34),(46,190,10),32,27,14)+rc((48,196,-26),(48,178,20),24,22,12)+rc((49,172,24),(47,134,2),22,16,12)+rc((47,134,2),(42.5,95,-24),16,7.6,8)
WING=rc((40,242,74),(60,226,18),13,10.5,8)+rc((62,218,12),(64,207,76),10,6.6,5)+rc((64,203,80),(63,182,12),6.4,3,4)
SHK=rc((42.5,97,-24),(42,84,-27),7.4,7.2,4)+tube([(42,84,-28),(42,50,-13),(42,22,0)],[6.8,5.6,6],k=3)+el((42,17,2),(10.5,5.5,9),k=5)
for n_ in TOES: SHK+=tube([TOES[n_][0]]+[q+A(0,-.3,0) for q in TOES[n_][1:-1]]+[TOES[n_][-2]*.75+TOES[n_][-1]*.25],[4.4,3.9,3.6,3.2],2.5,1.5)
ALL=E+LEG+mir(LEG)
eyes=sub(el(h(14.8,1,13.2),(8,5.7,5.7))+el(h(-14.8,1,13.2),(8,5.7,5.7)),1.2)
# ---------- 筋肉: 左半身で「最も近い筋束」に空間を分け合わせる
o=A(-2.0,0,-164);o=G0+np.round((o-G0)/hG)*hG;n=np.ceil((A(76,430,170)-o)/hG).astype(int)
Ef=field(ALL+SHK,o,hG,n);Wf=field(WING,o,hG,n);Env=np.minimum(Ef,Wf);B=bone.at(o,hG,n)
C=field(CO,o,hG,n);z=o[2]+np.arange(n[2])*hG;y=o[1]+np.arange(n[1])*hG
flo=(172+.26*np.maximum(z,-60)+3)[None,None,:]-y[None,:,None];C=np.maximum(C,np.where(z>-62,1,0)[None,None,:]*flo+np.where(z>-62,0,-99)[None,None,:]);C=C.astype(np.float32)
S=[]
for i,q in enumerate(M):
    for pts,r in q['st']:
        c=spl(pts,step=4);R=rad(r,len(c));t=np.linspace(0,1,len(c))
        for a in range(len(c)-1): S.append([i,*c[a],R[a],*c[a+1],R[a+1],t[a],t[a+1]])
ids=np.empty((*n,3),np.int32);dd=np.empty((*n,3),np.float32);par=np.empty(n,np.float32);vp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
lib_.strands(len(S),F(S),F(o),ctypes.c_float(hG),*map(int,n),F(Env),ctypes.c_float(1.5),vp(ids),vp(dd),vp(par))
print('strands',len(S),time.time()-T0)
hard=np.maximum(np.maximum(Env+1.0,.25-B),-C+.3)
WINGM={'手羽元','手羽中','手羽先'}
for i,q in enumerate(M):
    f=np.full(n,3.,np.float32)
    k0=ids[...,0]==i; f[k0]=(dd[...,0]-dd[...,1])[k0]/2
    for j in(1,2): k=ids[...,j]==i; f[k]=(dd[...,j]-dd[...,0])[k]/2
    own=np.where(k0,dd[...,0],np.where(ids[...,1]==i,dd[...,1],dd[...,2]))
    slack=5. if q['meat']=='ハラミ' or q['k'].startswith('external inter') else 2.4 if q['meat'] in('手羽中','手羽先','') else 1.6 if q['meat']in WINGM or q['meat']=='ハラミ' else 3.2
    f=np.maximum(np.maximum(f+.28,own-slack),hard) if True else f
    # 細い腱は周りに広げない
    # 筋束の細い所ほど余裕を減らす
    ix=np.argwhere(f<0)
    if not len(ix): print('EMPTY',q['k']);continue
    a=np.maximum(ix.min(0)-2,0);b=np.minimum(ix.max(0)+3,n);sl=tuple(slice(*x) for x in zip(a,b));D=f[sl]
    if (n>0).all() and a[0]==0: D[0]=np.maximum(D[0],.5)
    from scipy.ndimage import gaussian_filter
    D=gaussian_filter(np.clip(D,-2.5,2.5),.95);r=mc(D,o+a*hG,hG)
    v,fc=main_only(*r)
    if q['tt']: # 細い腱は管で作り直す
        c=v[fc].mean(1)[:,1]; fc=fc[c>q['cut']] if q['cut'] else fc
        v,fc=main_only(v,fc)
    tr=cKDTree(np.concatenate([spl(p,step=2) for p,_ in q['st']]));tt=np.concatenate([np.linspace(0,1,len(spl(p,step=2))) for p,_ in q['st']]);T=tt[tr.query(v)[1]]
    w=np.maximum(np.clip((q['ten'][0]-T)/.06+.0,0,1) if q['ten'][0]>0 else 0,np.clip((T-q['ten'][1])/.08,0,1) if q['ten'][1]<1 else 0)
    w=np.where(v[:,1]<78,1,w)
    for P_,r_ in q['tt']: a_,b_=loft(P_,r_);fc=np.r_[fc,b_+len(v)];v=np.r_[v,a_];w=np.r_[w,np.ones(len(a_))]
    pts=np.array(q['st'][0][0],float);ax=pts[min(2,len(pts)-1)]-pts[0];ax/=np.linalg.norm(ax)
    for s,sg in(('L',1),('R',-1)): save(dict(q,sys='muscle',side=s,en=('left ' if s=='L' else 'right ')+q['k']),v*[sg,1,1],fc[:,::sg] if sg==1 else fc[:,::-1],np.broadcast_to(w,len(v)),tgt=min(9000,26*np.sqrt(area(v,fc))+100),ax=ax*[sg,1,1])
print('muscle',len(META),time.time()-T0)
# ---------- 骨・臓器
org=Vol()
for p in sorted(PARTS,key=lambda p:p.get('order',0)):
    ext=np.ptp(bbox(p['prims'],0),axis=0).max(); hh=float(np.clip(ext/130,.22,.8)); 
    if p['sys'] in('artery','vein','nerve'): hh=min(hh,.45)
    if p['k'] in('trachea','jejunum','synsacrum','sternum'): hh=.5
    if p['k'] in('scleral ring',): hh=.18
    lo,hi=bbox(p['prims'],3*hh);nn=np.ceil((hi-lo)/hh).astype(int)+1;D=field(p['prims'],lo,hh,nn)
    if 'order' in p:
        if p['order']>.9: D=np.maximum(D,.3-org.at(lo,hh,nn))
        if p['sys'] in('digest','sac','resp','urin','lymph','genital') and p['order']>=1 and p['k'] not in('larynx','tongue','crop','trachea','oesophagus','thymus','cloacal bursa','egg','uterus'): D=np.maximum(D,.35-bone.at(lo,hh,nn))
        if p['order']>=1 or p['k'] in('gizzard tendon',): o_,n_=grid(p['prims'],hG,3,(G0,)); org.add(field(p['prims'],o_,hG,n_),o_)
    r=mc(D,lo,hh)
    if r is None: print('EMPTY',p['k'],p['side']);continue
    v,f=r;w=None
    if p.get('eye'):
        c=A(*h((1 if p['side']!='R' else -1)*9.4,1,12.6));e=v-c;e/=np.linalg.norm(e,axis=1)[:,None];ax=A(1 if p['side']!='R' else -1,0,.1);ax/=np.linalg.norm(ax);w=np.clip(e@ax,0,1)
    save(p,v,f,w,tgt=(None if p['k'] not in('trachea','jejunum') else 14000))
print('organs',len(META),time.time()-T0)
# ---------- 皮膚
beak=sub(tube([h(0,.5,34),h(0,.5,42),h(0,-3,54)],[8.4,7,4.4],4)+rc(h(0,-8.6,34),h(0,-8,50),6.8,4.4),1)
SK=ALL+WING+mir(WING)+eyes+beak
lo,hi=bbox(SK,3);nn=np.ceil((hi-lo)/1.).astype(int)+1;D=field(SK,lo,1.,nn);v,f=mc(D,lo,1.)
hd=(v-H0)@HF;w=np.clip((hd-2)/6,0,1)*np.clip(((v[:,1]-374)/5),0,1)
save(dict(k='skin',ja='皮膚',en='skin',sys='skin',side='',d='薄く、汗腺がない。暑いときは口を開けて息で熱を逃がす。羽は決まった帯(羽域)にだけ生える',meat='かわ'),v,f,w,tgt=70000,i='SKIN')
SV,SF=v,f
for sgn,s in((1,'L'),(-1,'R')):
    q=SHK if sgn==1 else mir(SHK);lo,hi=bbox(q,2);nn=np.ceil((hi-lo)/.6).astype(int)+1;v,f=mc(field(q,lo,.6,nn),lo,.6)
    save(dict(k='scaled skin of the foot',ja='脚の鱗(脚鱗)',en=('left ' if sgn>0 else 'right ')+'scaled skin of the foot',sys='skin',side=s,d='恐竜や爬虫類と似た、角質の鱗。黄色は餌の色素で、卵をたくさん産むと薄くなる',meat='もみじ',scale=1),v,f,None,tgt=14000)
np.savez(WORK+'/skin.npz',v=SV,f=SF)
json.dump(META,open(WORK+'/meta.json','w'),ensure_ascii=False)
print(len(META),sum(len(np.load(OUT+m['id']+'.npz')['f']) for m in META),time.time()-T0)
