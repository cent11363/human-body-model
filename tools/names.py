import os;WORK=os.environ.get('BODY_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))+'/'
import json,re
S=os.path.dirname(os.path.abspath(__file__))+'/'
ORD=dict(zip('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split(),range(1,13)))
FIN={'thumb':'母指','index finger':'示指','middle finger':'中指','ring finger':'薬指','little finger':'小指','big toe':'母趾','second toe':'第2趾','third toe':'第3趾','fourth toe':'第4趾','little toe':'小趾'}
PH={'proximal':'基節骨','middle':'中節骨','distal':'末節骨'}
T={}
for l in open(S+'muscles.txt'):
    k,n,r,ly,nv,d=l.rstrip('\n').split('|'); T[k]=dict(ja=n,sys='muscle',reg=r,layer=int(ly),nerve=nv,d=d)
for l in open(S+'organs.txt'):
    k,n,s,d=l.rstrip('\n').split('|'); T[k]=dict(ja=n,sys=s,d=d)
SKIP={'set of head hairs','set of pubic hairs','set of eyebrows'}
def info(k):
    if k in T: return T[k]
    m=re.match(r'(\w+) (cervical|thoracic|lumbar) vertebra$',k)
    R={'cervical':('頸椎','首を支え、横突孔を椎骨動脈が通る'),'thoracic':('胸椎','肋骨と関節をつくり、胸郭の後ろの柱になる'),'lumbar':('腰椎','上半身の重さを支える大きな椎骨')}
    if m: return dict(ja=f'第{ORD[m[1]]}{R[m[2]][0]}',sys='bone',d=R[m[2]][1]+('。首を前に曲げると最も出っ張る骨' if k.startswith('seventh cer') else ''))
    m=re.match(r'intervertebral disk of (?:(\w+) (cervical|thoracic|lumbar) vertebra|axis)$',k)
    if m: return dict(ja=(f'椎間板(第{ORD[m[1]]}{R[m[2]][0]}の下)' if m[1] else '椎間板(軸椎の下)'),sys='cart',d='椎骨の間のクッション。中央のゼリー状の髄核を線維輪が囲む。髄核が飛び出すと椎間板ヘルニアになる')
    m=re.match(r'(\w+) rib$',k)
    if m:
        n=ORD[m[1]]; return dict(ja=f'第{n}肋骨',sys='bone',d='真肋。自分の肋軟骨で直接胸骨につながる' if n<8 else '仮肋。軟骨が上の肋軟骨に合流し、肋骨弓をつくる' if n<11 else '浮遊肋。前端が胸骨につながらず筋肉の中に終わる')
    m=re.match(r'(\w+) costal cartilage$',k)
    if m: return dict(ja=f'第{ORD[m[1]]}肋軟骨',sys='cart',d='肋骨と胸骨をつなぐ弾力のある軟骨。呼吸で胸郭が広がるのを可能にする')
    m=re.match(r'(\w+) meta(carpal|tarsal) bone$',k)
    if m: return dict(ja=f'第{ORD[m[1]]}{"中手骨" if m[2]=="carpal" else "中足骨"}',sys='bone',d='手のひらの骨格をつくる長い骨' if m[2]=='carpal' else '足の甲の骨格。縦と横のアーチをつくり、体重を分散する')
    m=re.match(r'(proximal|middle|distal) phalanx of (.*)$',k)
    if m: return dict(ja=f'{FIN[m[2]]}の{PH[m[1]]}',sys='bone',d={'proximal':'指の付け根側の骨','middle':'指の中央の骨(親指にはない)','distal':'指先の骨。爪を支える'}[m[1]])
    m=re.match(r'(upper|lower) (.*) tooth$',k)
    if m:
        t={'central secondary incisor':('中切歯','食物を噛み切る'),'lateral secondary incisor':('側切歯','食物を噛み切る'),'secondary canine':('犬歯','食物を引き裂く。根が最も長い'),'first secondary premolar':('第1小臼歯','食物を砕く'),'second secondary premolar':('第2小臼歯','食物を砕く'),'first secondary molar':('第1大臼歯','6歳ごろ生える「6歳臼歯」。噛む力の中心'),'second secondary molar':('第2大臼歯','食物をすりつぶす')}[m[2]]
        return dict(ja=('上顎' if m[1]=='upper' else '下顎')+t[0],sys='tooth',d=t[1]+'。表面のエナメル質は人体で最も硬い組織')
    return None
if __name__=='__main__':
    o=json.load(open(WORK+'scan.json')); ks=set(re.sub(r'\b(left|right) ','',x[1]) for x in o)
    print('missing',[k for k in ks if k not in SKIP and not info(k)]); print('unused',[k for k in T if k not in ks])
