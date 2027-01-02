"""データベースの欄を実際に選んでみて、選んだ値が残るかを調べる（欄の目印 data-○○ がほかの欄とぶつかると、選んでも元に戻る）。
使い方： python3 tools/check_fields.py [試験用データ.json]   ※データは公開リポジトリの外に置いたもの。なければ最初のデータ"""
import sys,os,json
from playwright.sync_api import sync_playwright
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build','test.html');D=open(sys.argv[1]).read() if len(sys.argv)>1 else None
JS='''async([g,done])=>{const BX=[...document.querySelectorAll(`.dbg[data-g="${g}"]`)];if(!BX.length)return null;const box={querySelectorAll:q=>BX.flatMap(b=>[...b.querySelectorAll(q)])};const wait=()=>new Promise(r=>setTimeout(r,5)),
 attr=e=>[...e.attributes].find(a=>a.name.startsWith('data-')&&!['data-cpk','data-tpk','data-keep'].includes(a.name));
 for(const e of box.querySelectorAll('select,input[type=checkbox],input[type=number],input[type=text],input:not([type])')){const a=attr(e),id=e.id&&!a?'#'+CSS.escape(e.id):null;if(!a&&!id||e.id==='evSel')continue;if(a&&['data-ecmd','data-piadd','data-multi','data-tmvafter','data-ppact','data-evcat'].includes(a.name))continue;/* 選ぶと何かを足して空に戻る欄 */const ek=e.dataset.ek&&e.dataset.ef?`[data-ek="${CSS.escape(e.dataset.ek)}"]`:'',cmd=ek?(e.closest('.evp').querySelector('.bh span')||{}).textContent.replace(/^[0-9. ]+/,''):'';const shape=(a?cmd+ek+a.name+'='+a.value.replace(/[0-9]+/g,'N').replace(/\\b(?=\\w*N)[\\w]{6,}\\b/g,'ID'):id)+e.type;if(done.includes(shape))continue;
  const sel=a?`[${a.name}="${CSS.escape(a.value)}"]`+ek:id,nth=[...box.querySelectorAll(sel)].indexOf(e);let want;
  if(e.tagName==='SELECT'){const o=[...e.options].filter(o=>!o.disabled&&o.value!==e.value&&o.value!=='');if(!o.length)continue;want=o[Math.min(1,o.length-1)].value;e.value=want}else if(e.type==='checkbox'){want=!e.checked;e.checked=want}else if(e.type==='number'){const mx=e.max===''?1e9:+e.max;want=String(+e.value+1<=mx?+e.value+1:+e.value-1);e.value=want}else{want=e.value+'x';e.value=want}
  e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));await wait();const n=box.querySelectorAll(sel)[nth];
  return{shape,want:String(want),got:n?String(n.type==='checkbox'?n.checked:n.value):'(欄が無い)',kind:e.tagName+':'+e.type}}return null}'''
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':412,'height':915});E=[];pg.on('pageerror',lambda e:E.append(str(e)));pg.on('dialog',lambda d:d.dismiss())
    def load():
        pg.goto('file://'+os.path.abspath(H));pg.wait_for_timeout(600)
        if D:pg.evaluate("d=>{localStorage.setItem('wuxia-maker-v2',d)}",D);pg.reload();pg.wait_for_timeout(2000)
        pg.click('[data-tab=data]');
        if not pg.evaluate("(__getP().towns||[]).length"):
            pg.evaluate("()=>{document.querySelector('#townAdd').click();document.querySelector('[data-tsadd]').click();document.querySelector('#questAdd').click()}")
    load();G=pg.evaluate("[...document.querySelectorAll('[data-db]')].map(x=>x.dataset.db)");n=0;bad=[]
    import time;ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None
    for g in G:
        if ONLY and g not in ONLY:continue
        t0=time.time();k0=len(bad)
        pg.evaluate("g=>document.querySelector(`[data-db=\"${g}\"]`).click()",g);pg.wait_for_timeout(150);done=[]
        if g=='event':pg.evaluate("()=>{const O=[...document.querySelector('#evList [data-ecmd]').options].map(o=>o.value).filter(Boolean);for(const v of O){const e=document.querySelector('#evList [data-ecmd$=\"|\"]');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}}")
        while len(done)<400 and time.time()-t0<150:
            try:r=pg.evaluate(JS,[g,done])
            except Exception as e:bad.append((g,'例外',str(e)[:120]));break
            if not r:break
            done.append(r['shape']);n+=1
            if r['want']!=r['got']:bad.append((g,r['shape'],r['want'][:24],'→',r['got'][:24]))
        print(g,len(done),'欄',round(time.time()-t0),'秒',flush=True)
        for x in bad[k0:]:print('  値が残らない',*x[1:],flush=True)
    print('調べた欄',n,'残らない',len(bad))
    print('errs',E[:5])
