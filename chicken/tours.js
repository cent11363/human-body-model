// しくみ: [見出し, 説明, パーツのキー(@L/@R で片側), 見る角度, 仰角]
var TOURS=[
{t:'卵ができるまで',s:'約25時間かけて1個ずつ',steps:[
 ['黄身が順番を待つ','左の卵巣には、大きさの違う黄身が並びます。いちばん大きいF1が、次の卵になります。右の卵巣は育ちません。',['ovarian follicle F1','ovarian follicle F2','ovarian follicle F3','ovarian follicle F4','ovarian follicle F5','ovarian follicle F6','ovary'],70],
 ['ラッパが受け止める','はじけ出た黄身を卵管漏斗部が包みます。オスがいればここで受精します。通るのは約15分です。',['ovarian follicle F1','infundibulum'],75],
 ['白身をまとう','膨大部を約3時間かけて進む間に、白身が何層にもつきます。',['magnum'],75],
 ['薄い膜に包まれる','峡部で1時間余りかけて、ゆで卵をむくときに見える2枚の膜ができます。',['isthmus','magnum'],75],
 ['殻と色がつく','子宮部で約20時間。血液から運ばれたカルシウムで殻ができ、最後に色がつきます。卵づくりの時間の大半はここです。',['egg','uterus~'],75],
 ['産む','総排泄腔を通って外へ。産んで30分ほどで、次の黄身が卵管へ送り出されます。',['egg','vagina of oviduct','cloaca','pubis'],100]]},
{t:'餌の旅',s:'歯の代わりに砂肝でつぶす',steps:[
 ['丸ごと飲み込む','歯がないので噛みません。頭を上げ、舌と重力で食道へ送ります。',['mandible','tongue','oesophagus','upper beak sheath','lower beak sheath'],80],
 ['そのうにためる','食道の途中の袋で餌を湿らせてためます。急いで食べ、安全な場所で消化するしくみです。',['crop','oesophagus'],20],
 ['酸で溶かす','腺胃が塩酸と消化酵素を混ぜます。人の胃にあたるのはこちらです。',['proventriculus','oesophagus'],75],
 ['小石ですりつぶす','筋胃(砂肝)が、飲み込んだ小石と一緒に餌をもみ砕きます。必要なら腺胃へ押し戻してやり直します。',['gizzard','gizzard tendon','proventriculus'],75],
 ['小腸で吸収する','十二指腸で膵液と胆汁が加わり、空腸と回腸で栄養を吸収します。',['duodenum','pancreas','gallbladder','jejunum','ileum'],-70],
 ['盲腸で発酵させ、出す','2本の盲腸で微生物が繊維を分解します。最後は尿と一緒に総排泄腔から出ます。糞の白い部分が尿です。',['caecum','colorectum','cloaca','kidney','ureter'],60]]},
{t:'一方通行の呼吸',s:'吐くときも酸素を取り込む',steps:[
 ['空気が入る','気管の輪をくぐり、鳴管で左右に分かれます。鳴き声もここで生まれます。',['trachea','larynx','syrinx','primary bronchus'],60],
 ['まず後ろの気嚢へ','吸った新しい空気の多くは、肺を通り越して後ろの気嚢に入ります。',['caudal thoracic air sac~','abdominal air sac~','primary bronchus','lung~'],65],
 ['吐くと肺へ流れる','気嚢が縮み、新しい空気が肺を後ろから前へ抜けます。肺自体はほとんど膨らみません。',['lung','caudal thoracic air sac~','abdominal air sac~'],65],
 ['前の気嚢から外へ','使い終えた空気は前の気嚢を経て、次に吐くとき外へ出ます。同じ空気が体を出るまでに、呼吸2回分かかります。',['cranial thoracic air sac~','clavicular air sac~','cervical air sac~','trachea'],55],
 ['横隔膜はない','人のような横隔膜はなく、肋骨と胸骨を動かしてふいごのように換気します。だから鶏の胸を強く押さえると息ができません。',['sternum','vertebral rib 3','vertebral rib 4','vertebral rib 5','vertebral rib 6','sternal rib 4','sternal rib 5','external intercostal muscles'],60]]},
{t:'羽ばたきの滑車',s:'むね肉で打ち下ろし、ささみで引き上げる',steps:[
 ['むね肉で打ち下ろす','胸骨の竜骨から上腕骨へ伸びる浅胸筋が縮み、翼を下へ打ちます。',['pectoralis','sternum','humerus'],40],
 ['ささみで引き上げる','翼を上げる筋肉も胸の下にあります。重い筋肉を低い位置に集めると、体が安定します。',['supracoracoideus','sternum','humerus'],45],
 ['肩の穴が滑車になる','ささみの白い腱は、烏口骨・肩甲骨・叉骨がつくる穴を通って上腕骨の上に回り込みます。下へ縮む力が、上へ引く力に変わります。',['supracoracoideus@L','coracoid@L','scapula@L','furcula','humerus@L'],60],
 ['ばねと風切羽','叉骨は羽ばたきのたびにしなります。風切羽は骨に直接つき、力を空気に伝えます。',['furcula','ulna','carpometacarpus','primary remiges','secondary remiges'],80]]},
{t:'止まり木で眠れるわけ',s:'しゃがむと趾が自動で握る',steps:[
 ['膝は羽の中','逆に曲がって見えるのは膝ではなく、かかとです。本当の膝は体のそばに隠れています。',['femur','patella','tibiotarsus','tarsometatarsus'],80],
 ['腱がかかとを回る','趾を曲げる筋肉の長い腱は、かかとの後ろを通って趾の先まで伸びます。',['digital flexor muscles@L','tibiotarsus@L','tarsometatarsus@L'],95],
 ['体重で締まる','しゃがむと足首が曲がり、腱が引っぱられて趾が閉じます。力を入れなくても枝を握れます。',['digital flexor muscles','gastrocnemius lateralis','gastrocnemius medialis','scaled skin of the foot'],110]]},
{t:'焼き鳥で学ぶ解剖学',s:'串の1本は体のどこか',steps:[
 ['むね・ささみ・もも','むねとささみは羽ばたく筋肉、ももは歩く筋肉です。ももは長く働くため、酸素をためるミオグロビンが多く赤く見えます。',['pectoralis','supracoracoideus','iliotibialis lateralis','iliofibularis','flexor cruris lateralis','gastrocnemius lateralis','fibularis longus'],65],
 ['手羽とせせり','手羽元は上腕、手羽中は前腕、手羽先は手です。せせりは、いつも動いている首の筋肉です。',['biceps brachii','triceps brachii','humerus','radius','ulna','carpometacarpus','extensor carpi radialis','biventer cervicis','intertransversarii'],75],
 ['砂肝・ハツ・レバー','砂肝は胃の筋肉、ハツは心臓、レバーは肝臓です。ハツモトは心臓から出る太い血管の付け根です。',['gizzard','ventricle of heart','right lobe of liver','left lobe of liver','ascending aorta and arch'],60],
 ['きんかんとちょうちん','きんかんは殻がつく前の黄身、ちょうちんはそれに卵管がついたもの。産卵を終えた雌鶏からしかとれません。',['ovarian follicle F1','ovarian follicle F2','ovarian follicle F3','ovarian follicle F4','infundibulum','magnum'],70],
 ['ぼんじり・ソリレス・軟骨','ぼんじりは尾を動かす筋肉と脂、ソリレスは骨盤のくぼみの肉、やげん軟骨は胸骨の端です。',['levator caudae','lateralis caudae','pygostyle','uropygial gland','iliotrochantericus caudalis','xiphoid cartilage','knee cartilage'],75]]},
{t:'鶏の中の恐竜',s:'鳥は恐竜の生き残り',steps:[
 ['叉骨','V字の叉骨は、ティラノサウルスなどの獣脚類にもありました。',['furcula','coracoid','scapula'],30],
 ['肋骨の突起','肋骨を補強する鈎状突起は、ヴェロキラプトルなどの化石にも見つかっています。',['uncinate process 2','uncinate process 3','uncinate process 4','uncinate process 5','vertebral rib 2','vertebral rib 3','vertebral rib 4','vertebral rib 5','vertebral rib 6'],80],
 ['3本の指','翼の中には3本の指が残っています。長い指をもつ恐竜の手が縮んで癒合したものです。',['alular digit@L','major digit proximal phalanx@L','major digit distal phalanx@L','minor digit@L','carpometacarpus@L'],90],
 ['短くなった尾','長かった尾は数個の尾椎と尾端骨に縮み、代わりに尾羽が広がりました。',['pygostyle','free caudal vertebra 1','free caudal vertebra 3','free caudal vertebra 5','rectrices'],80],
 ['鱗のある脚','脚の鱗と鋭い爪は、恐竜の足跡とよく似た形をつくります。',['scaled skin of the foot','claw 1','claw 2','claw 3','claw 4'],50]]}];
