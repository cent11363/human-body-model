from muscles import *
WORK=os.environ.get('HEN_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'));os.makedirs(WORK,exist_ok=True)
from scipy.spatial import cKDTree
OUT=WORK+'/raw/';SC=4.;META=json.load(open(WORK+'/meta.json'));META=[m for m in META if m['sys']!='feather']
z=np.load(WORK+'/skin.npz');V,Fc=z['v'],z['f'];rng=np.random.default_rng(5)
a,b,c=V[Fc[:,0]],V[Fc[:,1]],V[Fc[:,2]];N=np.cross(b-a,c-a);ar=np.linalg.norm(N,axis=1);N/=ar[:,None]+1e-9
cen=(a+b+c)/3
if ((cen-A(0,205,0))*N).sum(1).mean()<0: N=-N
i=rng.choice(len(Fc),160000,p=ar/ar.sum());u=rng.random((160000,2));u[u.sum(1)>1]=1-u[u.sum(1)>1];Q=a[i]+(b-a)[i]*u[:,:1]+(c-a)[i]*u[:,1:];QN=N[i];k=Q[:,0]>-.5;Q,QN=Q[k],QN[k]
NT=cKDTree(NP);dn,ni=NT.query(Q);ns=ni/140
def segd(p,a,b): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)
dl1,dl2=segd(Q,A(40,215,-10),KN),segd(Q,KN,AN);dw=np.minimum(segd(Q,A(48,236,60),A(62,222,14)),np.minimum(segd(Q,EL,WR),segd(Q,A(64,203,80),A(63,182,12))))
hd=(Q-H0)@HF;hu=(Q-H0)@HU
T=np.full(len(Q),'back',dtype=object);T[Q[:,1]<222]='belly';T[(Q[:,2]>8)&(Q[:,1]<226)]='breast'
T[(Q[:,2]<-108)]='tail'
T[(dn<27)&(ns>.1)&(Q[:,1]>262)]='neck';T[(dn<25)&(ns>.52)]='neck'
T[((dl1<33)&(Q[:,0]>44)&(Q[:,1]<222)&(Q[:,2]<48))|(dl2<24)&(Q[:,1]<184)&(Q[:,0]>26)]='thigh'
T[(dw<15)&(Q[:,0]>56)]='wing'
T[Q[:,1]>383]='head';T[(Q[:,1]>374)&((hd>1)|((hu<-1)&(hd>-5)&(Q[:,0]>7)))]='';T[(Q[:,1]<94)]=''
T[(hu>8)&(hd>-13)&(Q[:,0]<3.5)]=''
tan=np.gradient(NP,axis=0);tan/=np.linalg.norm(tan,axis=1)[:,None]
D=np.tile(A(0,-.16,-1.),(len(Q),1));k=(T=='neck')|(T=='head');D[k]=-tan[ni[k]];k=T=='head';D[k]=A(0,-.45,-1)
low=np.clip((Q[:,1]-150)/50,0,1)[:,None];k=T=='thigh';D[k]=(low*A(0,-.55,-.85)+(1-low)*A(0,-.85,-.5))[k];D[T=='wing']=A(0,-.02,-1);D[T=='tail']=A(0,.35,-1);D[T=='belly']=A(0,-.3,-1)
D[(T=='breast')]=A(0,-.42,-.9)
KT=cKDTree(Q);nb=KT.query(Q,40)[1];D=D[nb].mean(1);SN=QN[nb].mean(1);SN/=np.linalg.norm(SN,axis=1)[:,None]
D-=SN*(D*SN).sum(1)[:,None];D/=np.linalg.norm(D,axis=1)[:,None]+1e-9
LEN=dict(head=7,neck=20,breast=25,back=27,belly=25,thigh=20,wing=20,tail=26);SP=.25
ROW=7;prof=lambda s:np.where(s<.55,.35+.65*np.sin(s/.55*np.pi/2),np.sqrt(np.clip(1-((s-.55)/.45)**2,0,1)));
def blade(p,d,nr,L,W,lift=.12,arch=.32,curl=0.,rows=ROW,pf=prof):
    sd=np.cross(d,nr);S=np.linspace(0,1,rows);v=[];w=[]
    for t in S:
        wd=W/2*max(float(pf(np.array(t))),.04)
        for x in(-1,-.5,0,.5,1): v.append(p+d*L*t+sd*wd*x+nr*(lift*L*t-arch*wd*x*x-curl*L*t*t));w.append(.02+.97*t if True else 0)
    f=[]
    for r in range(rows-1):
        for x in range(4): q=r*5+x; f+=[[q,q+1,q+5],[q+1,q+6,q+5]]
    return np.array(v),np.array(f),np.array(w)
def put(key,ja,d,bl,pair=True,meat=''):
    o=0;v=[];f=[];w=[]
    for a_,b_,c_ in bl: v.append(a_);f.append(b_+o);w.append(c_);o+=len(a_)
    v,f,w=np.concatenate(v),np.concatenate(f),np.concatenate(w)
    for s,g in(('L',1),('R',-1)):
        i='F_'+key.replace(' ','_')+s;np.savez(OUT+i+'.npz',v=(v*[g,1,1]*SC).astype(np.float32),f=(f if g>0 else f[:,::-1]).astype(np.uint32),w=w.astype(np.float32))
        META.append(dict(k=key,ja=ja,en=('left ' if s=='L' else 'right ')+key,sys='feather',side=s,d=d,id=i))
NM=dict(head=('head feathers','頭の羽','頭を覆う小さな羽。顔は皮膚が出ている'),neck=('hackle feathers','頸羽(くびばね)','首を包む羽。オスでは長くとがって光る'),breast=('breast feathers','胸羽','胸を覆う正羽。根元はふわふわで、空気をためて体温を守る'),back=('back and saddle feathers','背羽・鞍羽','背中を覆い、雨をはじく'),belly=('abdominal feathers','腹羽','綿のように柔らかく、卵やひなを温める'),thigh=('leg feathers','腿羽(ももばね)','ももとすねを覆う。膝は羽の中に隠れている'),wing=('wing coverts','雨覆羽(あまおおいばね)','風切羽の根元を瓦のように覆い、翼の表面をなめらかにする'),tail=('tail coverts','尾の雨覆羽','尾羽の根元を覆う'))
for t,(k_,ja,ds) in NM.items():
    ix=np.where(T==t)[0];rng.shuffle(ix);l=LEN[t];tr=[];tree=[];sp=l*SP
    keep=[];grid={}
    for q in ix:
        g=tuple((Q[q]//sp).astype(int));ok=True
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for dz in(-1,0,1):
                    for r in grid.get((g[0]+dx,g[1]+dy,g[2]+dz),()):
                        if np.linalg.norm(Q[q]-Q[r])<sp: ok=False
        if ok: grid.setdefault(g,[]).append(q);keep.append(q)
    bl=[]
    for q in keep:
        j=rng.normal(size=3)*.05;d=D[q]+j;d-=SN[q]*(d@SN[q]);d/=np.linalg.norm(d);L_=l*rng.uniform(.88,1.14)
        bl.append(blade(Q[q]+SN[q]*1.1,d,SN[q],L_,L_*(.62 if t!='neck' else .42),.15 if t!='belly' else .18,.13,.06,rows=5))
    print(t,len(bl));put(k_,ja,ds,bl)
fp=lambda s:np.where(s<.12,.25+s*5,np.where(s<.8,.9,np.sqrt(np.clip(1-((s-.8)/.2)**2,0,1))*.9))
bl=[]
for i in range(14):
    t=i/13;p=A(70.5-i*.22,226-17*t,2+74*t-6);d=A(-.02-.0*t,-.03+.03*t,-1);d/=np.linalg.norm(d);bl.append(blade(p,d,A(1,.12,0)/np.linalg.norm(A(1,.12,0)),100+38*t-8*(i<3),15,-.02,.16,.05,rows=9,pf=fp))
put('secondary remiges','次列風切羽','尺骨に並ぶ羽。翼に揚力を生む',bl)
bl=[]
for i in range(10):
    t=i/9;p=A(67-i*.25,196-14*t,62-54*t);d=A(-.03,.06+.05*t,-1);d/=np.linalg.norm(d);bl.append(blade(p,d,A(1,0,0),128-20*t,12.5,-.02,.12,.05,rows=9,pf=fp))
put('primary remiges','初列風切羽','手の骨につく10枚の羽。羽ばたくと前へ進む力を生む。たたむと次列風切羽の下に隠れる',bl)
bl=[]
for i in range(9):
    t=i/8;p=A(72-i*.15,229-15*t,10+66*t);bl.append(blade(p,A(-.01,-.05,-1),A(1,.1,0),46+10*t,14,.0,.2,.08,rows=7,pf=fp))
put('greater coverts','大雨覆','次列風切羽の根元を覆う、一段大きな羽',bl)
bl=[]
for i in range(7):
    d=A(.05+.045*i,.86-.1*i,-.62-.03*i);d/=np.linalg.norm(d);nr=A(1,.25+.05*i,.2);nr-=d*(nr@d);nr/=np.linalg.norm(nr);bl.append(blade(A(1.4+i*.9,268-i*1.6,-147-i*.5),d,nr,104-i*3.5,17,.0,.14,.06,rows=9,pf=fp))
put('rectrices','尾羽','左右7枚ずつ。向きを変えるときや、バランスをとるときの舵になる',bl)
bl=[]
for i in range(9):
    d=A(.08+.05*i,.72-.09*i,-.75);d/=np.linalg.norm(d);nr=A(.75,.6,.35);nr-=d*(nr@d);nr/=np.linalg.norm(nr);bl.append(blade(A(1+i*1.3,272-i*1.8,-132+i*.5),d,nr,50,17,.04,.25,.16,rows=7))
put('upper tail coverts','上尾筒','尾羽の付け根の上を覆う羽。オスでは長く垂れる',bl)
json.dump(META,open(WORK+'/meta.json','w'),ensure_ascii=False);print(len(META),sum(len(np.load(OUT+m['id']+'.npz')['f']) for m in META))
