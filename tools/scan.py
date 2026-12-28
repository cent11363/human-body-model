import os;WORK=os.environ.get('BODY_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))+'/'
import csv,os,re,struct,numpy as np,json
D=WORK+'bp3d/assets/BodyParts3D_data/'
names={}
for l in open(D+'parts_list_e.txt'):
    a=l.rstrip('\n').split('\t')
    if len(a)>1: names[a[0].strip('"')]=a[1].strip('"')
out=[]
for f in sorted(os.listdir(D+'stl')):
    i=f[:-4]; b=open(D+'stl/'+f,'rb').read()
    n=struct.unpack('<I',b[80:84])[0]
    d=np.frombuffer(b,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84,count=n)
    v=d['v'].reshape(-1,3); out.append((i,names.get(i,'?'),n,v.min(0).round().astype(int).tolist(),v.max(0).round().astype(int).tolist()))
json.dump(out,open(WORK+'scan.json','w'))
print(len(out),sum(o[2] for o in out))
for o in sorted(out,key=lambda o:re.sub(r'\b(left|right) ','',o[1])): 
    c=[(a+b)//2 for a,b in zip(o[3],o[4])]
    print(o[0].replace('FMA',''),o[1],o[2]//1000,*c,sep='|')
