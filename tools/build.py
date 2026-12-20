"""汎用RPGメーカーを組み立てる。
使い方:  python3 tools/build.py 104
  ・リポジトリ直下に index.html / sw.js / manifest.webmanifest を作る（GitHub Pagesでそのまま公開される）
  ・build/artifact.html … アプリ用の部分を除いたもの（Claudeのアーティファクトに載せる版）
  ・build/test.html     … テスト用のつなぎ口（window.__G など）を足したもの
"""
import base64,re,sys,os,json,hashlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=lambda *p:os.path.join(ROOT,*p)
ver=sys.argv[1]
s=open(A('src','template.html'),encoding='utf-8').read()
def uri(name,mt='image/png'):return f'data:{mt};base64,'+base64.b64encode(open(A('src','assets',name),'rb').read()).decode()
rep={'__GIRL__':uri('sachi_sheet_64.png'),'__GRASS__':uri('grass_64.png'),'__MOUNT__':uri('mountain_64.png'),'__FACE_SACHI__':uri('face_sachi_192.png'),
     '__ENEMY_BANDIT__':uri('bandit_400.webp','image/webp'),'__SACHI_FULL__':uri('sachi_full_480.webp','image/webp'),'__SACHI_POISON__':uri('sachi_poison_480.webp','image/webp')}
for k,v in rep.items():s=s.replace(k,v)
s=s.replace('__MANUAL__',json.dumps(json.load(open(A('src','manual.json'),encoding='utf-8')),ensure_ascii=False).replace('</','<\\/'))
s=s.replace('__CHANGELOG__',json.dumps(json.load(open(A('src','changelog.json'),encoding='utf-8')),ensure_ascii=False).replace('</','<\\/'))
s=s.replace('試作版 2</small>','試作版 '+ver+'</small>')
os.makedirs(A('build'),exist_ok=True)
open(A('build','artifact.html'),'w',encoding='utf-8').write(s)
open(A('build','check.js'),'w',encoding='utf-8').write(re.findall(r'<script>(.*?)</script>',s,re.S)[0])  # node --check build/check.js で文法確認
t=(s.replace("const G={active","const G=window.__G={active").replace("let P=null;","let P=null;window.__getP=()=>P;")
   .replace("function startBattle(","window.__sb=(...a)=>startBattle(...a);window.__pf=(...a)=>pickFreq(...a);window.__put=(...a)=>putAsset(...a);window.__run=(...a)=>runEvent(...a);window.__status=()=>{hud();status()};window.__cond=c=>condOK(c);window.__startAt=(...a)=>startTestAt(...a);function startBattle(")
   .replace("function sync(){","window.__sync=()=>{G.ver=-1;sync()};function sync(){")
   .replace("const frame=e=>","const frame=window.__frame=e=>").replace("let npcDrag=null;","let npcDrag=null;window.__cam=()=>cam;window.__mc=()=>mc;").replace("const asset=ref=>","window.__asset=r=>asset(r);const asset=ref=>").replace("const BGM_EL=new Audio();","const BGM_EL=window.__bgmEl=new Audio();").replace("function leaderSprite(){","window.__leader=()=>leaderSprite();function leaderSprite(){").replace("async function autoGenParts(c){","window.__agp=c=>autoGenParts(c);async function autoGenParts(c){").replace("async function buildTC(){","window.__buildTC=()=>buildTC();async function buildTC(){"))
open(A('build','test.html'),'w',encoding='utf-8').write(t)
head='''<link data-app-only rel="manifest" href="manifest.webmanifest">
<meta data-app-only name="theme-color" content="#13112e">
<meta data-app-only name="mobile-web-app-capable" content="yes">
<meta data-app-only name="apple-mobile-web-app-capable" content="yes">
<link data-app-only rel="apple-touch-icon" href="apple-touch-icon.png">
<script data-app-only>
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost')){addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{})})}
if(navigator.storage&&navigator.storage.persist){navigator.storage.persisted().then(p=>{if(!p)navigator.storage.persist()}).catch(()=>{})}
</script>
'''
m='<meta charset="utf-8">';i=s.index(m)+len(m)
app=s[:i]+'\n'+head+s[i:]
open(A('index.html'),'w',encoding='utf-8').write(app)
h=hashlib.sha1(app.encode()).hexdigest()[:8]
man={"name":"汎用RPGメーカー","short_name":"RPGメーカー","description":"スマホで作れるRPGツクール風のゲーム制作ツール","lang":"ja","start_url":"./","scope":"./","display":"standalone","orientation":"any","background_color":"#13112e","theme_color":"#13112e",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}
open(A('manifest.webmanifest'),'w',encoding='utf-8').write(json.dumps(man,ensure_ascii=False,indent=1))
sw=open(A('tools','sw_template.js'),encoding='utf-8').read().replace('__VER__',ver).replace('__HASH__',h)
open(A('sw.js'),'w',encoding='utf-8').write(sw)
print('試作版',ver,'hash',h,'size',len(app.encode()))
