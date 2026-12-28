import os;WORK=os.environ.get('BODY_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))+'/'
import json,numpy as np,struct
R=WORK+'raw/'
M=json.load(open(WORK+'meta.json'))+json.load(open(WORK+'meta2.json'))
b=bytearray(); idx=[]
for m in M:
    z=np.load(R+m['id']+'.npz'); v,f,w=z['v'],z['f'],z['w']
    used=np.unique(f); mp=np.zeros(len(v),np.uint32); mp[used]=np.arange(len(used)); v,w,f=v[used],w[used],mp[f]
    lo=v.min(0); s=float((v.max(0)-lo).max())/65535*1.0001+1e-9
    q=np.c_[np.round((v-lo)/s),np.round(w*65535)].astype('<u2')
    m['o']=[round(float(x),2) for x in lo]; m['s']=s; m['nv']=len(v); m['nf']=len(f)
    idx.append([len(b),len(v),len(f)]); b+=q.tobytes()+f.astype('<u4').tobytes()
open(WORK+'all.bin','wb').write(b); json.dump([M,idx],open(WORK+'all.json','w'),ensure_ascii=False)
