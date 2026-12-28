import os;WORK=os.environ.get('BODY_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))+'/'
# 元データに無い神経・四肢血管などを、骨・筋の座標を手がかりに模式的に作る
import json,numpy as np
from scipy.ndimage import binary_fill_holes,label
from scipy.interpolate import CubicSpline
from build import load,save
ID={m[1]:m[0] for m in json.load(open(WORK+'scan.json'))}
C={}
def V(n):
    if n not in C: C[n]=load(ID[n])[0]
    return C[n]
def c(n,z,h=5):
    v=V(n); 
    while True:
        p=v[abs(v[:,2]-z)<h]
        if len(p)>4: break
        h*=1.6
    r=(p.min(0)+p.max(0))/2; r[2]=z; return r
def mn(n): v=V(n); return (v.min(0)+v.max(0))/2
def P(*a): return np.array(a,float)
def tube(p,r,seg=8,step=5):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)]
    keep=np.r_[True,np.diff(d)>1e-6]; p=p[keep]; d=d[keep]
    L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); n=max(4,int(L/step))
    q=CubicSpline(d,p)(np.linspace(0,d[-1],n)) if len(p)>2 else np.linspace(p[0],p[-1],n)
    r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)) if np.ndim(r) else np.full(n,r)
    if 'fb' in globals(): 
        from scipy.ndimage import gaussian_filter1d,minimum_filter1d
        for _ in range(2):
            d_=np.array([clampskin(a,b) for a,b in zip(q,r)])-q; d_=np.array([x if np.linalg.norm(x)<22 else x*0 for x in d_]); q=q+gaussian_filter1d(d_,3,axis=0,mode='nearest')
    if 1: pass
    t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    u=np.cross(t[0],[.3,.8,.5]); vs=[]
    for i in range(n):
        u=u-t[i]*(u@t[i]); u/=np.linalg.norm(u); w=np.cross(t[i],u)
        a=np.linspace(0,2*np.pi,seg,endpoint=False); vs.append(q[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    v=np.r_[np.concatenate(vs),q[:1],q[-1:]]; f=[]
    for i in range(n-1):
        for j in range(seg):
            a,b=i*seg+j,i*seg+(j+1)%seg; f+=[[a,b,b+seg],[a,b+seg,a+seg]]
    e=n*seg
    for j in range(seg): f+=[[e,(j+1)%seg,j],[e+1,(n-1)*seg+j,(n-1)*seg+(j+1)%seg]]
    return v,np.array(f)
SK=load(ID['skin'])[0]
def clampskin(q,r):
    q=q.copy(); x,y,z=q
    arm=abs(x)>150 and z<1330 and z>800; leg=abs(x)<175 and z<765 and z>22
    if not(arm or leg) or x>0: return q
    if arm: k=c(R+'humerus',z) if z>hb else c(R+'radius',z)*.5+c(R+'ulna',z)*.5
    else: k=c(R+'femur',z) if z>fb else c(R+'tibia',z) if z>tb+8 else c(R+'talus',max(z,30))
    p=SK[(abs(SK[:,2]-z)<5)&((SK[:,0]<-140) if arm else (SK[:,0]<-2))]; d=p[:,:2]-k[:2]; e=q[:2]-k[:2]
    da=abs((np.arctan2(d[:,1],d[:,0])-np.arctan2(e[1],e[0])+np.pi)%(2*np.pi)-np.pi); m=da<.16
    if m.sum()<2: return q
    lim=np.percentile(np.linalg.norm(d[m],axis=1),70)-r-2.5; l=np.linalg.norm(e)
    if l>lim>5: q[:2]=k[:2]+e*lim/l
    return q
def join(ts):
    vs,fs,o=[],[],0
    for v,f in ts: vs.append(v); fs.append(f+o); o+=len(v)
    return np.concatenate(vs),np.concatenate(fs)
def mir(t): v,f=t; return v*[-1,1,1],f[:,::-1]
OUT=[]
def add(k,ja,sys,d,ts,pair=True,en=None,**kw):
    v,f=join(ts)
    for s in ('R','L') if pair else ('',):
        a=(v,f) if s!='L' else mir((v,f)); i='X_'+k+s; save(i,a[0],a[1],np.zeros(len(v)))
        OUT.append(dict(id=i,k=k,en=(('right ' if s=='R' else 'left ')if pair else '')+(en or k),ja=ja,sys=sys,d=d,side=s,sch=1,ax=None,**kw))
# --- 椎孔の中心
O_='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split()
VT=['atlas','axis']+[f'{x} cervical vertebra' for x in O_[2:7]]+[f'{x} thoracic vertebra' for x in O_]+[f'{x} lumbar vertebra' for x in O_[:5]]
can=[]
for n in VT:
    from build import load as _l
    v,f=_l(ID[n]); lo=v.min(0)-3; g=np.zeros(np.ceil((v.max(0)-lo)[:2]+4).astype(int),bool)
    p=v[f].reshape(-1,3,3); 
    for w in [(1/3,1/3,1/3),(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5)]:
        q=(np.einsum('i,nij->nj',w,p)-lo)[:,:2].astype(int); g[q[:,0],q[:,1]]=1
    h=binary_fill_holes(g)&~g; l,m=label(h); best=None
    for i in range(1,m+1):
        ix=np.argwhere(l==i)
        x=ix.mean(0)+lo[:2]
        if len(ix)>40 and abs(x[0])<9 and (best is None or len(ix)>best[0]): best=(len(ix),x)
    can.append([n,None if best is None else best[1],(v[:,2].min()+v[:,2].max())/2])
ok=[(z,x[1]) for n,x,z in can if x is not None]; print('canal found',len(ok),'/',len(can)); ok.sort()
_y=[b for a,b in ok]; _y=[_y[0]]+[float(np.median(_y[i-1:i+2])) for i in range(1,len(_y)-1)]+[_y[-1]]; ok=[(a,b) for (a,_),b in zip(ok,_y)]
cy=lambda z:float(np.interp(z,[a for a,b in ok],[b for a,b in ok]))
print([(round(a),round(b)) for a,b in ok])
zv=[z for _,_,z in can]
def cord(z): return P(0,cy(z),z)
med=V('medulla oblongata'); mb=med[med[:,2]<med[:,2].min()+4].mean(0)
zs=np.linspace(1465,zv[19],40)
add('spinal cord','脊髄','nerve','脳と体を結ぶ、太さ約1 cm・長さ約40〜45 cmの神経の束。背骨の中を通り、第1〜2腰椎の高さで終わる。反射の中枢でもある',[tube([mb]+[cord(z) for z in zs],[6]+[5.5]*30+[4.5,3,1])],False)
sac=V('sacrum'); st=sac[:,2].max()
def sacp(z): 
    p=sac[(abs(sac[:,2]-z)<4)&(abs(sac[:,0])<12)]; return P(0,np.percentile(p[:,1],62),z)
cq=[]
for i in range(9):
    x=(i-4)*1.6; cq.append(tube([cord(zv[19])]+[cord(z)+P(x,(i%3-1)*2,0) for z in np.linspace(zv[20],zv[23],5)]+[sacp(st-18)+P(x*1.6,0,0),sacp(st-50)+P(x*2,0,0)],.9,5))
add('cauda equina','馬尾','nerve','脊髄の下端から馬のしっぽのように下る神経根の束。下肢と膀胱・直腸の神経が集まる',cq,False)
# 神経根 C1〜L5
roots=[]
for i,(n,_,z) in enumerate(can):
    zz=z-6; b=cord(z+ (6 if i<19 else 14)); h=11 if i<7 else 15 if i<19 else 19
    roots.append(tube([b+P(-3,0,0),b+P(-8,-1,-5),cord(zz)+P(-h-8,-6,-6),cord(zz)+P(-h-16,-10,-12)],[.9,1.5,2.1,1.5],6,3))
add('spinal nerve','脊髄神経(神経根)','nerve','脊髄から椎骨の間を抜けて左右に出る、全31対の神経。前根は運動、後根は感覚を伝える',roots)
R='right '
tp=lambda i:cord(can[i][2])+P(-24,-14,-14)
# --- 上肢
fem,tib,fib=(V(R+x) for x in('femur','tibia','fibula')); fz,fb=fem[:,2].max(),fem[:,2].min(); tz,tb=tib[:,2].max(),tib[:,2].min()
hum,rad,uln=(V(R+x) for x in('humerus','radius','ulna')); hz,hb=hum[:,2].max(),hum[:,2].min(); rz=rad[:,2].min()
cl=V(R+'clavicle'); cm=cl.mean(0)
sA,sM=mn(R+'scalenus anterior'),mn(R+'scalenus medius')
gap=(c(R+'scalenus anterior',1375)+c(R+'scalenus medius',1375))/2
co=mn('right coracobrachialis'); ax=P((cm[0]*.35+hum[hum[:,2]>hz-50].mean(0)[0]*.65)+4,co[1]+8,hz-40)
sub=P(cm[0]-4,cm[1]+14,cm[2]-14)
med=lambda z,m,a:c(R+'humerus',z)+P(m,-a,0)
U=np.linspace(hz-85,hb+25,6)
el=c(R+'humerus',hb+8)
def fa(z,x,a): return (c(R+'radius',z)*(1-x)+c(R+'ulna',z)*x)+P(0,-a,0)
F=np.linspace(hb-45,rz+30,6); wr=mn('flexor retinaculum of right wrist')
tipn=lambda b,fi:V(f'{b} phalanx of right {fi}').mean(0)
def dig(fi,mc,st,a=8,r=1.0,sh=0):
    m=V(f'{mc} metacarpal bone' if 0 else ID and f'right {mc} metacarpal bone').mean(0)
    L=[st,m+P(sh,-a-5,0),tipn('proximal',fi)+P(sh,-a*.8,a*.4)]+([tipn('middle',fi)+P(sh,-a*.7,a*.5)] if fi!='thumb' else [])+[tipn('distal',fi)+P(sh*.7,-a*.5,a*.45)]
    return tube(L,[r*1.2,r,r*.8,r*.6,r*.4],6,4)
bp=[tube([tp(i),gap+P(0,2,(6-i)*5-6),sub+P(0,5,(6-i)*2),ax+P(3,(i-6)*2,0)],2,7) for i in range(4,9)]
add('brachial plexus','腕神経叢','nerve','首から出た神経(C5〜T1)が網目のように組み替わり、腕全体の神経になる',bp)
mp=[ax]+[med(z,24,8) for z in U]+[P(el[0]+12,el[1]-20,hb+5)]+[fa(z,.5,13) for z in F]+[wr+P(0,6,0)]
palm=wr+P(-2,-1,-22)
add('median nerve','正中神経','nerve','前腕の多くの屈筋と親指側の指の感覚を担う。手首の手根管で圧迫されやすい',[tube(mp+[palm],[2.4,2.2,2,1.8])]+[dig(a,b,palm,8,1.1,s) for a,b,s in(('thumb','first',0),('index finger','second',3),('middle finger','third',3))])
mede=hum[hum[:,2]<hb+45]; me=mede[mede[:,0].argmax()]
pis=V('right pisiform').mean(0)
up=[ax+P(4,5,0)]+[med(z,24,-8) for z in U[:-1]]+[me+P(-3,9,2),me+P(-8,2,-38)]+[fa(z,1.05,12)+P(3,0,0) for z in F[1:]]+[pis+P(-9,-4,0)]
pu=pis+P(-10,-6,-25)
add('ulnar nerve','尺骨神経','nerve','肘の内側を通り、手の細かい動きを担う。ぶつけると小指までしびれる「ファニーボーン」の正体',[tube(up+[pu],[2.2,2,1.8,1.6])]+[dig('little finger','fifth',pu,8,1.1),dig('ring finger','fourth',pu,8,1.1,3)])
late=mede[mede[:,0].argmin()]; H=np.linspace(hz-85,hb+70,5)
sp=[c(R+'humerus',z)+17*P(np.cos(t),np.sin(t),0) for z,t in zip(H,np.radians([20,60,95,135,175]))]
rp=[ax+P(2,10,0)]+sp+[late+P(3,-14,8)]+[c(R+'radius',z)+P(-9,-11,0) for z in F[:5]]+[c(R+'radius',rz+18)+P(-16,3,0),V('right first metacarpal bone').mean(0)+P(2,12,6),tipn('proximal','thumb')+P(0,9,0)]
add('radial nerve','橈骨神経','nerve','上腕骨の後ろをらせん状に回り、肘・手首・指を伸ばす筋を動かす。腕枕で圧迫されると手首が垂れる',[tube(rp,[2.5,2.3,2,1.5,1])])
mcp=[ax+P(-3,-3,0),c(R+'coracobrachialis',co[2])+P(-1,-4,0)]+[(c('short head of right biceps brachii',z)+c(R+'brachialis',z))/2 for z in np.linspace(hb+130,hb+40,4)]+[P(late[0]+6,late[1]-24,hb+5)]+[c(R+'radius',z)+P(-8,-18,0) for z in F[:4]]
add('musculocutaneous nerve','筋皮神経','nerve','上腕二頭筋と上腕筋を動かし、前腕外側の感覚を伝える',[tube(mcp,[1.8,1.5,1])])
# 上肢動静脈
s0=V('right subclavian artery'); s0=s0[s0[:,0]<s0[:,0].min()+3].mean(0)
sv=V('right subclavian vein'); sv=sv[sv[:,0]<sv[:,0].min()+3].mean(0)
ex=P(el[0]+7,el[1]-19,hb+5)
ar=[s0,ax+P(0,-5,0)]+[med(z,20,3) for z in U]+[ex]
ra=[ex]+[c(R+'radius',z)+P(3,-11,0) for z in F]+[c(R+'radius',rz+8)+P(-6,-12,0)]
ua=[ex]+[fa(z,.9,12) for z in F]+[pis+P(-13,-5,2)]
arch=V('right third metacarpal bone').mean(0)+P(0,-12,4)
ar2=[ra[-1],V('right trapezium').mean(0)+P(-8,-12,-8),arch+P(-16,0,2),arch,pis+P(-13,-6,-24),ua[-1]]
add('brachial artery','腋窩・上腕動脈','artery','腕へ血液を送る主幹。血圧計はこの動脈で測る',[tube(ar,[4,3.4,3,2.6])],en='axillary and brachial artery')
add('radial artery','橈骨動脈','artery','手首の親指側で脈をとる動脈',[tube(ra,[2.4,2])])
add('ulnar artery','尺骨動脈・掌動脈弓','artery','手のひらで橈骨動脈とつながって輪をつくり、指先へ血液を送る',[tube(ua,[2.6,2]),tube(ar2,1.8)]+[dig(a,b,arch+P(x,0,0),7,1,-3) for a,b,x in(('thumb','first',-14),('index finger','second',-10),('middle finger','third',0),('ring finger','fourth',8),('little finger','fifth',14))],en='ulnar artery and palmar arch')
add('brachial vein','腋窩・上腕静脈','vein','上腕動脈に寄り添い、腕の血液を心臓へ戻す',[tube([sv,ax+P(5,-8,-2)]+[med(z,26,1) for z in U]+[ex+P(5,-1,0)],[4.4,3.6,3,2.6])],en='axillary and brachial vein')
wl=lambda z:c(R+'radius',z)+P(-15,-10,0)
cv=[sub+P(4,-6,2),P(cm[0]-22,cm[1]-20,cm[2]-26)]+[c('long head of right biceps brachii',z)*P(1,1,1)+P(-13,-16,0) for z in np.linspace(hz-70,hb+50,5)]+[P(late[0]+4,late[1]-28,hb+8)]+[wl(z) for z in F]+[V('right first metacarpal bone').mean(0)+P(4,14,14)]
add('cephalic vein','橈側皮静脈','vein','腕の外側の皮膚のすぐ下を通る静脈。採血や点滴に使われる',[tube(cv,[2.4,2,1.7])])
# --- 肋間神経・動脈
def rib(i):
    n='right '+O_[i]+' rib'; v=V(n); cx=v[:,0].max(); o=P(-20,(v[:,1].min()+v[:,1].max())/2,0)
    a=np.arctan2(-(v[:,0]+10),-(v[:,1]-o[1])); pts=[]  # 0=前 π=後
    for t in np.linspace(a.max()-.02,max(a.min()+.03,.05),16):
        p=v[abs(a-t)<.09]
        if len(p)>3: q=p.mean(0); q[2]=p[:,2].min(); pts.append(q)
    return pts
ins,ias=[],[]
ao=V('descending aorta')
for i in range(11):
    p=rib(i); inn=[q+P(3 if q[0]<-40 else 0,0,0) for q in p]
    ins.append(tube([tp(7+i)]+[q+P(0,0,-4) for q in inn],[1.5,1.2,.8],5,7))
    if i>1: ias.append(tube([P(-3,ao[:,1].max()-4,min(can[7+i][2],1290)),]+[q+P(0,0,-1) for q in inn],[1.4,1.1,.8],5,7))
add('intercostal nerve','肋間神経','nerve','各肋骨の下縁に沿って走り、肋間筋を動かし、胸と腹の皮膚感覚を伝える',ins)
add('intercostal artery','肋間動脈','artery','大動脈から出て肋骨の下縁を走り、胸壁に血液を送る',ias)
# --- 体幹
ca=V('right common carotid artery'); cz=np.linspace(ca[:,2].max()-4,ca[:,2].min()+4,4)
hw=V('wall of heart'); dz=V('diaphragm')[:,2].max(); eso=V('esophagus')
ph=[tp(3),c(R+'scalenus anterior',1390)+P(-1,-9,0),c(R+'scalenus anterior',1362)+P(4,-9,0),P(-30,cm[1]+22,1310),P(-42,hw[:,1].mean()+8,1270),P(-55,hw[:,1].mean()+4,1225),P(-58,hw[:,1].mean(),dz-14)]
add('phrenic nerve','横隔神経','nerve','首(C3〜C5)から心臓の脇を下り、横隔膜を動かす。呼吸に欠かせない神経',[tube(ph,1.5)])
vg=[mb+P(-9,-2,14),P(-20,mb[1]-8,1470)]+[c('right common carotid artery',z)+P(-7,5,0) for z in cz]+[P(-14,c('esophagus',1290)[1]-4,1290)]+[c('esophagus',z)+P(-8,-3,0) for z in np.linspace(1260,1180,4)]+[mn('stomach')*P(-.15,1,0)+P(-4,0,1135)]
add('vagus nerve','迷走神経','nerve','脳から首・胸・腹の内臓まで届く副交感神経の主役。心拍を落ち着かせ、消化を促す',[tube(vg,[1.9,1.7,1.4])])
# --- 下肢
fem,tib,fib=(V(R+x) for x in('femur','tibia','fibula')); fz,fb=fem[:,2].max(),fem[:,2].min(); tz,tb=tib[:,2].max(),tib[:,2].min()
e0=V('right external iliac artery'); e0=e0[e0[:,2]<e0[:,2].min()+3].mean(0)
v0=V('right external iliac vein'); v0=v0[v0[:,2]<v0[:,2].min()+3].mean(0)
T=np.linspace(e0[2]-60,fb+130,5)
def th(z): return (c(R+'vastus medialis',z)+c(R+'adductor longus',max(z,V(R+'adductor longus')[:,2].min()+8)))/2*P(1,1,0)+P(0,0,z)
kn=c(R+'femur',fb+30); kn=P(kn[0],fem[(fem[:,2]<fb+50)][:,1].max()+7,fb+20)
hi=c(R+'femur',fb+85)+P(20,16,0)
kb=c(R+'tibia',tz-25); kb=P(kb[0],tib[tib[:,2]>tz-40][:,1].max()+6,tz-35)
S=np.linspace(tz-90,tb+70,5)
def po(z): return (c(R+'soleus',max(z,V(R+'soleus')[:,2].min()+6))+c(R+'tibialis posterior',z))/2*P(1,1,0)+P(0,0,z)
mm=tib[tib[:,2]<tb+14]; mm=mm[mm[:,0].argmax()]
beh=P(mm[0]-3,mm[1]+18,tb+8); cal=mn(R+'calcaneus'); sole=P(cal[0]+16,cal[1]-28,cal[2]-2)
mt=lambda n:V(f'right {n} metatarsal bone')
def toe(i,st,r=1,a=-14): m=mt(O_[i]); lo=m[m[:,1]<m[:,1].min()+12].mean(0); return tube([st,m.mean(0)+P(0,0,a),lo+P(0,-6,a*.8),lo+P(0,-28,a*.6)],[r*1.2,r,r*.6],6,4)
fa_=[e0]+[P(e0[0]-2,e0[1]-2,e0[2]-25)]+[th(z) for z in T]+[hi,kn]
add('femoral artery','大腿動脈','artery','鼠径靱帯の下から太ももの内側を下る太い動脈。カテーテルの入り口にもなる',[tube(fa_,[4.6,4.2,3.6])])
an=lambda z:(c(R+'tibialis anterior',max(z,tb+60))+c(R+'tibialis posterior',z))/2*P(1,1,0)+P(-3,0,z)
tal=mn(R+'talus'); dor=P(tal[0]+2,tal[1]-30,V(R+'talus')[:,2].max()-3)
m2=mt('second').mean(0)+P(6,0,3)
add('popliteal artery','膝窩動脈・後脛骨動脈','artery','膝の裏からふくらはぎの深部を通り、足の裏へ血液を送る',[tube([kn,kb]+[po(z) for z in S]+[beh,sole],[3.6,3,2.4,2])]+[toe(i,sole+P(0,-25,0)) for i in(0,1,2,3,4)],en='popliteal and posterior tibial artery')
add('anterior tibial artery','前脛骨動脈・足背動脈','artery','すねの前面を下り、足の甲で脈を触れる',[tube([kb+P(0,0,-6),(an(tz-75)+kb)/2]+[an(z) for z in S]+[dor,m2],[2.4,2.1,1.6])],en='anterior tibial and dorsalis pedis artery')
o=P(6,6,0)
add('femoral vein','大腿静脈・膝窩静脈','vein','脚の深部の血液を集める太い静脈。長時間動かないと血栓ができやすい',[tube([v0]+[P(v0[0],v0[1]-2,v0[2]-25)]+[th(z)+o for z in T]+[hi+P(2,6,0),kn+P(4,5,0),kb+P(4,5,0)]+[po(z)+P(5,2,0) for z in S]+[beh+P(0,5,0)],[5.2,4.6,4,3,2.4])],en='femoral and popliteal vein')
def skin_med(z):
    n=R+('gracilis' if z>fb+60 else 'tibia'); v=V(n); p=v[abs(v[:,2]-z)<6]; q=p[p[:,0].argmax()]; return P(q[0]+4,q[1]+(4 if z>fb+60 else 6),z)
sm=[P(v0[0],v0[1]-7,v0[2]-38),P(v0[0]+1,v0[1]-1,v0[2]-75),(P(v0[0]+1,v0[1]-1,0)+skin_med(v0[2]-240)*P(1,1,0))/2+P(-4,0,v0[2]-150)]+[skin_med(z) for z in np.linspace(v0[2]-240,fb+80,3)]+[P(kn[0]+52,kn[1]-22,fb+10)]+[skin_med(z) for z in np.linspace(tz-70,tb+40,5)]+[P(mm[0]+3,mm[1]-22,tb+4),mt('first').mean(0)+P(6,10,7)]
add('great saphenous vein','大伏在静脈','vein','足の内くるぶしから鼠径部まで続く、体で最も長い静脈。弁が壊れると下肢静脈瘤になる',[tube(sm,[3,2.6,2.2,1.8])])
fn=[tp(21),c(R+'psoas major',1000)+P(-14,8,0),c(R+'psoas major',920)+P(-14,-2,0),P(e0[0]-13,e0[1]-1,e0[2]+4),P(e0[0]-14,e0[1]-2,e0[2]-30)]
add('femoral nerve','大腿神経・伏在神経','nerve','大腿四頭筋を動かして膝を伸ばす。膝蓋腱反射の経路でもある',[tube(fn+[th(z)+P(-7,-3,0) for z in T]+[P(kn[0]+44,kn[1]-26,fb+5)]+[skin_med(z)+P(-3,3,0) for z in np.linspace(tz-70,tb+40,4)],[2.6,2.4,1.6,1.1]),
 tube([fn[-1],c(R+'rectus femoris',e0[2]-90)+P(2,8,0),c(R+'rectus femoris',e0[2]-170)+P(0,10,0)],[1.8,1,.6]),tube([fn[-1],c(R+'vastus lateralis',e0[2]-120)+P(12,-6,0),c(R+'vastus lateralis',e0[2]-200)+P(10,-4,0)],[1.8,1,.6])],en='femoral and saphenous nerve')
pir=mn(R+'piriformis'); qf=mn(R+'quadratus femoris'); gm=c(R+'gluteus maximus',qf[2])
su=sacp(st-35)+P(-26,-14,0)
W=np.linspace(qf[2]-60,fb+110,4)
bk=lambda z:(c('long head of right biceps femoris',z)+c(R+'semitendinosus',z)+2*c(R+'adductor magnus',z))/4
sc=[su,P(pir[0]+8,pir[1]-2,V(R+'piriformis')[:,2].min()+4),P(qf[0]+4,(qf[1]*.6+gm[1]*.4),qf[2]+10)]+[bk(z) for z in W]
top=P(kn[0],kn[1]+8,fb+75)
add('sciatic nerve','坐骨神経','nerve','小指ほどの太さがある人体最大の末梢神経。腰から出て太ももの裏を下る。圧迫されると坐骨神経痛になる',[tube(sc+[top],[5.5,5,4.6,4])]+[tube([tp(i) if i<24 else sacp(st-30-(i-24)*18)+P(-14,-6,0),su+P(0,0,(24-i)*4)*P(1,1,1),sc[1]],2.2,6) for i in(22,23,24,25)])
fh=fib[fib[:,2]>fib[:,2].max()-25].mean(0)
add('tibial nerve','脛骨神経・足底神経','nerve','ふくらはぎと足の裏の筋を動かし、足裏の感覚を伝える',[tube([top,kn+P(-3,9,0),kb+P(-3,8,0)]+[po(z)+P(-5,2,0) for z in S]+[beh+P(-2,5,0),sole],[3,2.6,2,1.7])]+[toe(i,sole+P(0,-20,0),.9,-12) for i in range(5)],en='tibial and plantar nerve')
add('common fibular nerve','総腓骨神経・深腓骨神経','nerve','膝の外側の皮下を回り、足首を反らす筋を動かす。ギプスなどで圧迫されやすい',[tube([top,P((top[0]+fh[0])/2-6,(top[1]+fh[1])/2+6,fb+20),fh+P(-7,10,2),fh+P(-10,-6,-22)]+[an(z)+P(-4,-1,0) for z in S]+[dor+P(-4,0,1),m2+P(-3,0,2)],[2.4,2.2,1.7,1.2])],en='common and deep fibular nerve')
# --- 甲状腺・舌
def blob(ce,r,n=20,fn=None):
    a=[];f=[]
    for i in range(n+1):
        for j in range(2*n):
            t,p=np.pi*i/n,np.pi*j/n; q=P(np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)); 
            if fn: q=fn(q)
            a.append(q*r+ce)
    for i in range(n):
        for j in range(2*n):
            A,B=i*2*n+j,i*2*n+(j+1)%(2*n); f+=[[A,A+2*n,B],[B,A+2*n,B+2*n]]
    return np.array(a),np.array(f)
tr=c('trachea',1395); 
def lobe(q): q=q.copy(); w=1-.35*max(q[2],0); q[0]*=w; q[1]*=w; q[0]-=q[2]*.12; return q
add('thyroid gland','甲状腺','endo','のどぼとけの下で気管を抱く蝶形の腺。甲状腺ホルモンで全身の代謝の速さを決める',[blob(tr+P(-17,0,5),P(8.5,10,25),14,lobe),mir(blob(tr+P(-17,0,5),P(8.5,10,25),14,lobe)),blob(tr+P(0,-12,-6),P(15,3.5,8),10)],False)
inc=V('lower central secondary incisor tooth' if 0 else 'right lower central secondary incisor tooth' if 'right lower central secondary incisor tooth' in ID else [k for k in ID if 'lower central' in k][0]); yi=inc[:,1].max(); zt=inc[:,2].max()
def tong(q): 
    q=q.copy(); y=q[1]; q[2]=q[2]*(.75+.45*y) if q[2]>0 else q[2]*(.35+.9*max(y+.3,0)); q[0]*=.72+.28*np.sin((y+1)*1.4); q[2]-=.5*max(y-.4,0)**2; 
    if q[2]>0: q[2]*=1-.18*np.exp(-(q[0]/.12)**2)
    return q
add('tongue','舌','digest','ほぼ筋肉でできた器官。食物を混ぜて飲み込み、発音し、味蕾で5つの基本味を感じる',[blob(P(0,yi+34,zt-6),P(23,31,16),26,tong)],False)
json.dump(OUT,open(WORK+'meta2.json','w'),ensure_ascii=False); print(len(OUT))
