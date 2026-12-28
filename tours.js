// しくみ: k = パーツのキー(左右の語を除いた英名)。末尾 @L/@R で片側。v = 見る角度
var TOURS=[
{t:'血液が体を一周する',s:'心臓、肺、全身をめぐる約1分',steps:[
 ['全身から戻る','酸素を使い終えた血液は、上大静脈と下大静脈を通って右心房へ戻ります。青は酸素の少ない血液、赤は酸素の多い血液です。',['superior vena cava','inferior vena cava','wall of heart'],0],
 ['右心室が肺へ送り出す','血液は三尖弁を通って右心室へ入り、肺動脈弁を押し開けて肺動脈へ出ます。弁は一方通行で、逆流を防ぎます。',['tricuspid valve','pulmonary valve','pulmonary artery'],0],
 ['肺で酸素を受け取る','肺胞を包む毛細血管で二酸化炭素を捨て、酸素を受け取ります。赤くなった血液は肺静脈で左心房へ戻ります。',['pulmonary vein','bronchus'],180],
 ['左心室が全身へ押し出す','僧帽弁を通って左心室へ。厚い筋肉の壁が強く縮み、1回に約70 mLを大動脈へ送り出します。',['mitral valve','ascending aorta','arch of aorta','descending aorta','papillary muscle of ventricle, nsn'],20],
 ['心臓自身も養う','大動脈の付け根から出る冠動脈が、心筋に酸素を届けます。ここが詰まると心筋梗塞になります。',['stem of coronary artery','trunk of coronary artery','anterior interventricular branch of coronary artery, nsn','circumflex branch of coronary artery','marginal branch of coronary artery','posterior interventricular branch of coronary artery, nsn','great cardiac vein'],10],
 ['手足の先まで','動脈は枝分かれして毛細血管になり、細胞に酸素と栄養を渡します。帰りの静脈は弁と筋肉の収縮に助けられて心臓へ戻ります。',['femoral artery','popliteal artery','anterior tibial artery','brachial artery','radial artery','ulnar artery','femoral vein','great saphenous vein','common iliac artery','external iliac artery','descending aorta','inferior vena cava'],0]]},
{t:'息を吸って吐く',s:'横隔膜が下がると空気が入る',steps:[
 ['合図は延髄から','延髄が呼吸のリズムをつくり、首から出る横隔神経が横隔膜へ伝えます。眠っていても止まりません。',['medulla oblongata','phrenic nerve','diaphragm'],20],
 ['横隔膜が下がる','ドーム形の横隔膜が縮んで平らになり、外肋間筋が肋骨を引き上げます。胸の中が広がり、圧力が下がります。',['diaphragm','external intercostal muscle'],0],
 ['空気が流れ込む','空気は鼻で温められ、喉頭、気管、左右の気管支へ進みます。気管支は20回以上枝分かれします。',['set of nasal cartilages','inferior nasal concha','thyroid cartilage','trachea','bronchus'],15],
 ['肺胞で交換する','約3億個以上の肺胞で酸素と二酸化炭素が入れ替わります。右肺は3葉、左肺は心臓の分だけ小さく2葉です。',['upper lobe of lung','middle lobe of lung','lower lobe of lung'],0],
 ['吐くときは力を抜く','安静時は、横隔膜がゆるみ肺が自然に縮むだけで息が出ます。強く吐くときは内肋間筋と腹筋が働きます。',['internal intercostal muscle','rectus abdominis','transversus abdominis'],0]]},
{t:'食べ物の旅',s:'口から出口まで1〜3日',steps:[
 ['噛んで混ぜる','歯が砕き、舌が唾液と混ぜます。咬筋と側頭筋があごを強く引き上げます。',['tongue','superficial part of masseter','temporalis','mandible','lower first secondary molar tooth','upper first secondary molar tooth'],50],
 ['飲み込んで胃へ','食道の筋肉が波のように縮み、食べ物を数秒で胃へ運びます。逆立ちしていても届きます。',['esophagus','stomach'],10],
 ['胃で溶かす','強い酸とペプシンがタンパク質を分解し、2〜4時間かけて粥状にします。',['stomach','duodenum'],0],
 ['胆汁と膵液を加える','肝臓がつくり胆嚢にためた胆汁が脂肪を細かくし、膵臓の酵素が糖・タンパク質・脂肪を分解します。',['liver','gallbladder','pancreas, nsn','pancreatic duct','duodenum'],0],
 ['小腸で吸収する','空腸と回腸のひだと絨毛が表面積を大きく広げ、栄養のほとんどを吸収します。血液は肝臓へ向かいます。',['jejunum','ileum','superior mesenteric vein','superior mesenteric artery'],0],
 ['大腸で水を回収する','結腸が水分を吸い取り、直腸に便がたまると便意が起こります。',['colon, nsn','appendix','rectum','external anal sphincter'],0]]},
{t:'尿ができるまで',s:'腎臓は1日に原尿を約150 Lつくる',steps:[
 ['血液が腎臓へ','心臓が送り出す血液の約2割が、腎動脈から左右の腎臓に入ります。',['descending aorta','renal artery','kidney'],0],
 ['ろ過して取り戻す','糸球体でろ過した原尿の約99%を再吸収し、不要なものだけを残します。きれいな血液は腎静脈へ。',['kidney','renal vein','inferior vena cava'],180],
 ['尿管が運ぶ','尿管の蠕動運動が、尿を少しずつ膀胱へ送ります。',['ureter','kidney','urinary bladder'],0],
 ['ためて出す','150〜250 mLほどで尿意を感じます。排尿時は膀胱が縮み、尿道が開きます。男性では前立腺が尿道を囲みます。',['urinary bladder','prostate','urethra'],60]]},
{t:'ものが見える',s:'目から後頭葉へ',steps:[
 ['光が像を結ぶ','角膜と水晶体が光を曲げ、眼球の奥の網膜に上下逆さの像を結びます。',['eyeball'],30],
 ['半分ずつ交差する','視神経は視交叉で半分だけ反対側へ渡ります。右脳は左の視野を、左脳は右の視野を受け持ちます。',['eyeball','optic nerve','optic chiasm','optic tract'],-20,50],
 ['中継して届ける','外側膝状体が信号を整え、頭の一番後ろにある後頭葉へ送ります。',['optic tract','lateral geniculate body','occipital lobe'],110],
 ['意味がわかる','紡錘状回が顔や文字を、上頭頂小葉が位置や動きを見分けます。逆さの像は脳の中で正しく解釈されます。',['occipital lobe','fusiform gyrus','inferior temporal gyrus','superior parietal lobule precuneus'],130]]},
{t:'指を動かす指令',s:'脳から指先まで約0.02秒',steps:[
 ['計画する','前頭葉が動きを計画し、大脳基底核が必要な動きを選びます。',['superior frontal gyrus','middle frontal gyrus','caudate nucleus','putamen','globus pallidus'],60],
 ['命令を出す','左の中心前回が、右半身への命令を出します。手と顔には特に広い領域が割り当てられています。',['precentral gyrus@L','postcentral gyrus@L'],80],
 ['左右が入れ替わる','信号は大脳脚と橋を下り、延髄の下端で大部分が反対側へ渡ります。だから左脳が右手を動かします。',['peduncle of midbrain','pons','medulla oblongata','spinal cord'],160],
 ['腕の神経へ','首から出た神経が腕神経叢で組み替わり、正中・尺骨・橈骨神経になって指先へ向かいます。',['spinal cord','brachial plexus@R','median nerve@R','ulnar nerve@R','radial nerve@R'],0],
 ['筋肉が腱を引く','指を曲げる筋肉は指ではなく前腕にあります。長い腱が手首をくぐり、指の骨を引きます。',['flexor digitorum profundus@R','flexor pollicis longus@R','flexor retinaculum of wrist@R','median nerve@R'],0]]},
{t:'肘を曲げる、伸ばす',s:'筋肉は引くことしかできない',steps:[
 ['曲げる','上腕二頭筋と上腕筋が縮み、前腕を引き上げます。このとき裏側の三頭筋はゆるみます。',['long head of biceps brachii@R','short head of biceps brachii@R','brachialis@R','brachioradialis@R','humerus@R','radius@R','ulna@R'],-20],
 ['伸ばす','今度は上腕三頭筋が縮みます。筋肉は押せないので、反対向きの筋肉が必ず組になっています。',['lateral head of triceps brachii@R','long head of triceps brachii@R','medial head of triceps brachii@R','anconeus@R','humerus@R','ulna@R'],-150],
 ['手のひらを返す','橈骨が尺骨の上を回ります。円回内筋と方形回内筋が下向きに、回外筋と二頭筋が上向きにします。',['radius@R','ulna@R','humeral head of pronator teres@R','pronator quadratus@R','supinator@R'],0]]},
{t:'立って歩く',s:'骨盤と脚の連携',steps:[
 ['体重を伝える','頭と胴の重さは背骨から仙骨、寛骨、大腿骨、脛骨、距骨の順に足へ伝わります。',['sacrum','hip bone','femur','tibia','talus','calcaneus','fifth lumbar vertebra'],20],
 ['骨盤を水平に保つ','片足になる瞬間、支える側の中殿筋が骨盤の傾きを止めます。',['gluteus medius','gluteus minimus','hip bone','femur'],150],
 ['脚を前へ振る','大腰筋と腸骨筋が太ももを引き上げ、前脛骨筋がつま先を持ち上げてつまずきを防ぎます。',['psoas major','iliacus','rectus femoris','tibialis anterior'],10],
 ['地面を蹴る','大殿筋とハムストリングスが脚を後ろへ押し、腓腹筋とヒラメ筋がアキレス腱でかかとを引き上げます。',['gluteus maximus','long head of biceps femoris','semitendinosus','semimembranosus','lateral head of gastrocnemius','medial head of gastrocnemius','soleus','calcaneal tendon'],180]]},
{t:'脳を守る水',s:'脳脊髄液の循環',steps:[
 ['脈絡叢でつくる','側脳室などにある脈絡叢が、血液から1日約500 mLの脳脊髄液をつくります。',['lateral ventricle','choroid plexus of cerebral hemisphere'],70],
 ['脳室を下る','室間孔、第三脳室、中脳水道、第四脳室の順に流れます。',['lateral ventricle','interventricular foramen','third ventricle','cerebral aqueduct','fourth ventricle'],80],
 ['脳と脊髄を包む','第四脳室から外へ出て脳と脊髄を浮かせ、衝撃を和らげます。最後は静脈へ戻ります。',['fourth ventricle','cerebellum','spinal cord'],140]]}];
