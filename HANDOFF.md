# 引き継ぎメモ（汎用RPGメーカー）

新しい会話（Claude）でこの続きを頼むときは、このリポジトリをつないで「HANDOFF.md を読んで続きをお願いします」と伝えれば足ります。

## これは何か
- スマホのブラウザで動く、RPGツクール風の「汎用RPGメーカー」。HTMLファイル1つで全部動く。
- 出発点は台湾のDOSゲーム『侠客英雄伝』（韓国版『협객영웅전』）の分析。ただし原作の絵・曲・シナリオは一切使わず、素材は外部AIで作ったオリジナル。原作の素材やシナリオを同梱しないこと。
- 公開先（アプリ）: https://hasunosorarpg.github.io/Sachi-RPG/ （GitHub Pages・mainブランチの直下）
- 以前の置き場（Claudeのアーティファクト）: slug `b42e7287-edfa-454f-af39-5e8e1d80822e`。今後はこちらでなくアプリが本番。

## 作者（ユーザー）とのやりとり
- 日本語で、短く。スマホ（Android）から操作している。
- 小さな一歩ずつ進め、1回の更新ごとに「試作版 N」を上げる（直前は 試作版 356）。
- 機能を足したら必ず動かして確かめてから公開する。
- 作者が決めること（見た目の大きな方針など）は、いくつか案を出して選んでもらう。

## ファイル
- `src/template.html` … 本体のソース（これを直す）。`__GIRL__` などの印は組み立て時に `src/assets/` の画像に置き換わる。
- `tools/build.py` … 組み立て。`python3 tools/build.py 104` で直下の `index.html`・`sw.js`・`manifest.webmanifest` と、`build/`（アーティファクト版・テスト版・文法確認用JS）を作る。
- `tools/sw_template.js` … オフライン用の仕組みのひな形（本体はネット優先、つながらなければ保存分）。
- `tools/icons.py` … アイコン作り直し。`tools/japan_map.py` … 日本列島4島の1024×1024地図画像を作る（「画像からマップを作る」用）。
- 直下の `index.html` などは組み立ての結果。手で直さない。

## 更新して公開する手順
1. `src/template.html` を直す。
   - `src/changelog.json` の `log` の先頭に、その版の記録を足す（アプリの「開発ログ」と、更新後に出るお知らせになる）。目標が変わったら `goals` も直す。
2. `python3 tools/build.py <版>` → `node --check build/check.js` で文法確認。
3. `build/test.html` を Playwright で開いて確かめる（下の「テスト」）。
4. commit して main に push。1〜2分で公開され（GitHub Pagesの反映待ち）、そのあと作者がアプリを開き直すと新しい版になる。作者には「1〜2分後に開き直して」と伝える。

## データの持ち方（大事）
- 作品データ P は localStorage `wuxia-maker-v2` に保存（地図の t/z/r 配列は `{L:[値,個数,...]}` の形に詰める＝packJSON、読むときは rleD）。
- 画像・曲は IndexedDB `wuxia-maker` の `assets`。MIDI以外の曲は LAZY（起動時に読まない）。assetGet() で必要なときに読み、書き出しは exportFull()（async）を使う。exportData() を画面の描画で呼ばないこと（重くなる）。タイルの小さな絵は tcUrl()（キャッシュ）、使用数は tileUses()（TU キャッシュ。タブ切替とタイル削除で消す）を使う。予備（バックアップ）は同じ所に `bk:<時刻>:<名前>` で12個まで（5分ごと自動）。
- 古いデータは normalize の中の mig3〜mig36 で順に新しい形に直す。データの形を変えたら mig37 以降を足す（既存の作品を壊さないため）。
- 「ファイルに保存」/「ファイルから読み込む」は絵や曲も含めて丸ごと移せる（引っ越し・保管用）。
- 「ゲームとして書き出す」は遊ぶ専用の1ファイルを作る（window.GAME_DATA があると PLAYER モード）。`data-app-only` の付いた要素はそこから除かれる。

## 仕組みのメモ
- パーティー: G.S が主人公。memView(m) は仲間ごとの値（名前・レベル・HP・装備・特技・状態など）だけを仲間側に向ける Proxy。最大4人。気絶(faint)は治療所・蘇生の霊薬・起死回生でのみ治る。全滅時はお金半分・主人公HP1・他は気絶で最後の記録所（なければ開始地点）へ。
- 敵は最大3体（G.EN）。戦闘の命令は G.bq に積んで execTurn で順に実行。
- NPC の表示は npcShown(n)：倒した／命令で消した(S.hid)／「最初は出さない」(n.hide0 と S.shown)／出てくる条件 condOK(n.cond)。
- NPCの発動 n.trig：talk（話しかけ）／touch（となり）／near（n.range マス以内）。npcAuto() が範囲に入った瞬間に talkTo(n) を呼ぶ（_in で入り直しまで再発動しない）。動き n.move='chase' は n.see マス以内なら近づく（速さ n.spd）。
- キャラ画像：自分で足した絵は P.sprites（cat でカテゴリー）。標準の絵（girl と NPC_STYLES）は SHEET0 が元で、P.spriteOver[id] に name/cat/asset（差し替え）/hide を持つ。カテゴリー名は P.spriteCats。
- 画像の読み込み（キャラ画像・顔・全身絵・敵）では、背景を抜いたあと dropCornerMarks() で四隅の小さな離れた塊（AIの透かし等）を消す。
- 画面の色調：マップの tint {k,c,s} が基本、命令で G.S.tint が上書き（null でマップの色調へ）。draw() は drawField() のあと drawTint() で multiply を掛ける（キャンバスだけ）。道具の効果 7＝明かり（lsteps 歩・半径 lr）。使うと G.S.light={steps,r,name}、暗い所（baseTint() がある）を歩くたび減る。マップの tint.light（道具）を持っていれば mapLight() で clear か circle（半径 lr マス、G.view が主人公の画面位置）。
- 昼と夜：P.day={on,len,light,lmode,lr}。マップの dayCycle がオンなら afterStep() で G.S.tod が進む。todOf() で朝0〜15%・昼〜55%・夕方〜70%・夜。色は TOD_TINT、条件は {tod,on}、命令 kind 'tod'、宿は n.wake（''=朝 / night / ask）で起きる時間を決める、夜の戦闘背景は tile.bbgN / map.bbgN。敵の e.tod（day/night）は enemyTodOK() で出現の候補を絞る。
- レア：敵の e.rare。pickFreq() で出やすさに (1+fxSum('rare')/100) を掛ける。
- 読み物：命令 kind 'read'（style/title/text）。readDoc() が #readw に表示し、ui.stack に積む。本文は「---」行でページ分け。
- 成長：levelUpOnce() が P.growth の各欄（カンマ区切り10段階、Lv2〜5,6〜10…）から growRoll() で上がる量を決める。「4」=1〜4、「2-5」=2〜5。仲間も同じ表。必要経験値は expTable(a,r%,N) で式から作れる（expGenHTML、逆算は expSolveR）。
- タイルの調査：tile.search={to,msg,get,n,need,use,lock}。need（カギ）がなければ lock のメッセージで止まる、use なら開けたときに1つ減らす。get があれば give 命令として渡す（道具を消したときは shiftRefs で付け替え）。
- 日数と育つタイル：G.S.dayN（addDay で増える：宿・昼夜の一巡）。tile.grow={to,days}。調べて変わったマスは S.cellT['マップ:位置']={t,d}（setCell）。applyGrowth() がマップを作るとき・日が進んだときに growStep() で今のタイルを決める。古い S.opened も先に反映する。
- 動くタイル：tile.anim={to,ms}。drawField() で animTile() が描く絵だけ差し替える（G.t は変えない）。
- 特技のメッセージ：skill.say。戦闘の1行目は skHead(k,使い手の名前,敵か) で作る。
- 会心率：baseCrit()＝P.player.crit か 仲間の設定 crit（空なら5）＋ fxSum('crit')。
- 戦闘中のセリフ：敵の lines=[{on:start|turn|hp|defeat,n,who,text}]。bLines('start') は開始時、bLines('end') は turnEnd() で G.bturn を進めたあと。G.bfired（敵の番号:行）で1回だけ。効果は line.fx（LINE_FX）を lineFx() で実行。
- 町の発展：P.towns=[{id,name,wmap,wx,wy,stages:[{id,name,from,label,gold,k1,n1,k2,n2,msg,map,ex,ey,tile}]}]。今の段階は G.S.townSt[町id]（なければ stages[0]）。townDevelop() が命令 kind 'town'。applyTowns() がワールドマップのタイルを差し替える（applyGrowth の最後）。ワープの town で townDest()。条件 {town,st,on}。
- 条件で変わるマス：マップの ctiles=[{x,y,t,c}]。applyCondTiles() が applyGrowth の最後と refreshNpcs() で、条件を満たせば t、満たさなければ cellBase()（元のマス＋育つ・調べた変化）に戻す。
- タイルの並び順：P.tileOrder（見せる順だけ。番号は変えない）。tileOrder() が足りない番号を後ろに足して返す。タイル削除時は番号を詰め直す。
- 先頭の見た目 leaderSprite() は、並び順で最初の気絶していない人。
- 書き出したゲームは、最初に「画面のボタン／キーボード」を聞き、キーボードなら画面を最大に（body.kb）。

## テスト（Playwright, Python）
- `build/test.html` には window.__frame（歩きの絵の番号）, __bgmEl（BGMの audio 要素）, __asset（素材の中身）, __cam / __mc（マップ編集のカメラとキャンバス。座標→画面位置の計算に使う）, __leader（先頭の歩く絵）, window.__G（ゲームの状態）, __getP（作品データ）, __sb（戦闘開始）, __put（素材登録）, __run（イベント実行）, __status, __cond, __startAt, __sync, __pf がある。
- 画面幅 412 と 360 で確かめるのが基本。fonts.googleapis.com に届かないエラーは環境のせいなので無視してよい。

## 直すときの注意（過去につまずいた所）
- 置き換えは「1か所だけ一致する」ことを確かめてから行う。
- 同じ行で `//` コメントのあとにコードを書かない（1行に詰めた所が多いので壊れる）。
- `.map(fn)` に関数をそのまま渡すと、番号などの余分な引数が入る（`t=>f(t)` と書く）。
- 選択肢の値を文字で持つ欄は、数値に変換される一覧に入れない（以前 NaN になった）。

## これからの候補
- 見た目だけのドット絵（高解像度の偽ドット絵）を本当のドット絵に直して背景を抜く処理を、画像の読み込みに入れる（作者は「おいおい」と言っている）。
- 作品データ P も IndexedDB に移す（今は localStorage。大きくなると上限5MB前後に当たる）。
- 実際に短いゲームを1本作ってもらい、抜けている命令を見つけて足す。

- 試作版137：tile.flip（絵の左右反転、tileCanvasで反転キャンバスを作る）、tile.top（キャラより上に描く。TC[i].base=下地だけ、TC[i].top=絵だけ。drawFieldでキャラの後に描く。エディタは合成済みを表示）
- 試作版138：効果音の合成を作り直し（synth：[波形,高さ,高さ,長さ,音量,開始,lowpass始,終]、seOutでコンプレッサー経由、arpで1オクターブ下を重ねる）。イベント用SE追加（thunder等）。P.seEx=[{id:'sx..',n,asset}] 自作効果音。命令 'se'{se,wait}。fx 'blink'{col,n,spd}。EVCMD_OPTS に tint/tod/npc/read/town が抜けていたのを追加
- 試作版139：マップの範囲コピー（#zCopy、copyMode 1=なぞって選ぶ/2=タップで貼る、clip={w,h,t,r,z}、clipPasteはundoのstroke形式。capture側のpointerdownで先に受けてcopyGrabで本来の処理を止める）
- 試作版140：マップ上のボタン列に #zUndo（#undo を押すだけ）
- 試作版141：localStorage 'rpgmaker-view' = {マップid:{x,y,z(=cam.s/camFit)}, _ed:最後のマップ}。drawMap で keepView()（400ms遅らせて保存）、cam.key が変わった時に復元。bindMaps で ED の初期値に _ed
- 試作版142：.catrow を1行の横スクロールに（続きがある側の端を .l/.r でぼかす）。catFit(el) が選択中を見える位置へ
- 将来の構想（ユーザーと合意、タイルが揃ってから）：マップ専用の編集画面。左に大きな地図、右にカテゴリー→タイルの棚。スマホ縦横・Galaxy Tab S6（約1280×800）・PCなど色々な解像度に対応。オートタイル（海岸線12枚などをセット登録し、塗るだけで境目を自動で選ぶ）、四角塗り・塗りつぶし・直線、最近使ったタイルの棚
- 試作版143：敵の e.ox（-40〜40、画面幅の%）。drawEnemy は中央＋ox、drawBattle の複数体は各枠＋ox/n。oxTxt で「左へ/右へ」表示
- 試作版144：#enPv を pointer でドラッグ（enDrag）。差分で ox(-40〜40)・oy(-20〜50) を変え、つまみと表示も合わせる。離した時に save
- 試作版145：大きなNPC。n.big(2〜4)、n.bimg(一枚絵の資産)。n.x,n.y は足元＝下段の真ん中、左端 x-((big-1)>>1)。npcCovers/npcDist/drawNpc/bigImg。npcAt・npcInRange・npcTap が体全体を見る。big の NPC は loop で動かさない。書き出しの資産集めに maps[].npcs[].bimg を追加
- 試作版146：n.bimg2・n.roar('idle'|'talk')・n.roarSe。n.bb1/bb2＝元の絵の中での切り抜き位置[x0,y0,x1,y1(割合),縦横比]で2枚を重ねる（bb が無い古いデータは各自の下端合わせ）。G.talkN は talkTo で入り、歩きに戻ると消える。bigImport(f,k2) が読み込み共通
- 試作版147：標準の顔の改名。P.faces に {id,name,builtin:'沙知'}（絵は BUILTIN_FACES から）。bOver(n) で標準を隠す。faceRename(old,new) が player.face・allies[].face を追従。faceSrc は改名済みの元の名前に null を返す
- 試作版148：敵の e.noShadow（drawFoe の影を描かない）。チェックは data-enshadow、change で保存
- 試作版149：「戦闘の背景」の窓（#bbgList・#bbgFile）を data-g="tile" から data-g="art" の最後へ移動。id はそのまま
- 試作版150：bLines のセリフを空行でページ分け。各ページ頭の「名前：」で話者を上書き。{主人公}→fill の {名前}（主人公名）
- 試作版151：n.rEvery（秒、既定5）・n.rLen（秒、既定0.9）。roarOn の idle が使う
- 試作版152：P.bIntro（open/flash/both/fade/none、既定 open）。battleIntro() が startBattle で #bpic に CSS アニメ（clip-path）、flash は #fade を2回点滅
- 試作版153：敵の e.boss。startBattle の isBoss＝npc.noFlee か e.boss（ボス曲にも効く）。P.bIntroBoss（red/shake/slow/same、既定 red）。battleIntro(boss)
- 試作版154：敵の e.noFlee。flee() は生き残っている敵に noFlee があれば逃げられない
- 試作版155：調合。P.recipes=[{id,out,outN,ins:[{k,n}],place,flag}]、P.craftName。recipesAt(place)/recipeOK/craftMenu(place,done,start)。フィールドメニューは recipesAt('') がある時だけ10番目に追加（i===9）。命令 'craft'{place}。DB タブ data-db="craft"。roarOn の talk は G.talkN（NPCのid）と比べる（talkTo が id を入れるため）
- 試作版156：レシピの r.cut/r.cside（battleCut を流用、閉じたら battleCut(null)）・r.se・r.msg
- 試作版157：調合レベル。P.craftLv={on,max,need,base,up,down,fail}（CL() で既定値）。S.craftLv/S.craftExp。craftRate(r)＝base＋差×up／差×down（5〜100）。成功で r.exp（既定2）、失敗で1。cntOf().crafts。変数 auto 'craftLv'・'crafts'
- 試作版158：status() の基本ページ末尾に調合レベル（CL().on かつ主人公の時）
- 試作版159：FX.crumble（ボス撃破）。点滅8回→explode＋#screen.bshake→1.5秒で e._cr 0→1、crumbleDraw が24列のブロックを上から崩す。win/deaths で e.boss なら crumble
- 試作版160：レシピ編集は #rcpSel で1つずつ（rcpSel）。#rcpDup で複製。CL().curve＝lin/sq/exp、craftExpNeed が使う
- 試作版161：TL_OPEN（称号の details の開閉を覚える、toggle を capture で拾う）。FXT に 'craft'（craftRate に fxSum('craft')）
- 試作版162：cntOf().craftsOk・craftOk[作った物のキー]（できた個数）。変数 auto 'craftsOk'・'craftItem'(target＝物のキー)
- 試作版163：still.csz（s/m/l、既定 m）を battleCut が使う。side 'c' は中央に in-zoom（調合の cside に「真ん中」）
- 試作版164：craftMenu の成功・失敗の後に checkTitles(out)
- 試作版165：P.craftAcc={on,rate}。r.safe。事故は P.items の lock!=='key' から（できる物自身は除く）。cntOf().craftAcc
- 試作版166：P.craftAcc.cut/cside（既定 c）/se/msg（{作る物}{できた物}）
- 試作版167：battleCut(id,side,csz)。ページの csz がスチルの csz より優先。r.csz・craftAcc.csz
- 試作版168：攻撃エフェクト。#efc（#bpic の上の透明キャンバス）。playEfx(id,E,cv)、drawStdEfx（EFX_STD 10種、絵なし）、P.effects=[{id,name,asset,frames,fps,size,add}]（横並びコマ）。pickEfx(src,elem,isSkill)＝src.efx→P.elemFx[elem]→P.efxDef.atk/skill→slash/burst。hitEnemy が E._efx を決め、FX.hit が再生。G.efxSrc/efxSkill は pAttackOnce と特技で入れる。drawFoe が e._box（中心と高さ）を残す
- 試作版169：エフェクトの標準・属性の設定を #efxTgt（atk/skill/el:属性）＋ data-efxset の1組に
- 試作版170：読み込んだエフェクトは #efxSel で1つずつ（efxSel）
- 試作版171：efxOpts は optgroup（自作→標準）。P.efxHide＝一覧に出さない標準のキー
- 試作版172：会話（msg）の本文も「---」の行でページを分ける（ボックス実行の pg 作成部分）
- 試作版173：イベントの命令追加（data-ecmd）で def に無い種類が JSON.parse(undefined) で落ちていた。既定値の表と ||{} で対処。今後、命令を足したらここの def にも足すこと
- 試作版174：P.readSkin[letter|book|stone|paper]={asset,col,noBorder,pad}。readSkin(el,k) を readDoc と見本（.rdpv、#readw の CSS を複製）で使う。紙の絵は JPEG 最大1400px。フォントの読み込みは「重くなるので単独で試したい」とのことで保留
- 試作版175：readSkin の spread（見開き：.rbs の2列、2ページずつ進む）と fs（文字の大きさ%）
- 試作版176：readSkin の rtl（見開きで1ページ目を右に）
- 試作版177：.rdpv の font-size の !important を外す（見本の文字の大きさが効かなかった）。見本の文字はゲーム画面との幅の比で計算
- 試作版178：P.docs=[{id,name,style,title,text}]。DB タブ data-db="docs"（見た目の設定もここへ移動）。命令 read の p.doc（docResolve）。readHTML(p,pages,i,kind,f) を本番と見本で共用。docPreview は隠し要素で全ページの溢れを調べて警告
- 試作版180：autoPages(p,pages,kind,box)。readHTML の A ページに class ra を付け、box に入れて溢れを測り二分探索で区切る（改行・句読点を優先）。ゲームは #readw を見えなくして測る。見本は隠した .rdpv
- 試作版181：P.craftFail={cut,cside,csz,se,msg}（調合失敗時）。UI は #craftLvBox 内、data-cf
- 試作版182：autoPages の高速化（readSkin は最初の1回、前ページの文字数 guess で二分探索の範囲を絞る）。文書の本文入力は 350ms 遅らせて見本を更新
- 試作版183：P.winTheme={k,c1,c2,dir}。.gw の背景は var(--gwbg)。applyWinTheme() を起動時と renderDB で
- 試作版184：.rdpv の縦横比を #readw と同じ 577/403（画面704:448の82%×90%）に。見本の文字はゲーム画面の幅（localStorage 'rpgmaker-scrw'、テストプレイを開いた時に記録）との比で計算
- 試作版185：P.gfont={asset,name,size,scope}。lazyIds に含める。loadGameFont()（FontFace 'GameFont'）→ gameFontCss()（#gfcss の style）。readDoc・docPreview は GF_PENDING の間待つ。フォントを軽くするには fontTools でサブセット化（作業場に fontTools 4.67 あり、brotli 無しなので woff2 不可→ttf か woff）
- 試作版186：文書の brk（''＝段落優先：最後の40%で改行を探す／'fill'＝最後の10%だけ探す）。docResolve が渡す

- v188: タイル `t.ctr`（カウンター）。talk() は npcFront(x,y,dir) を使い、正面が無人でctrタイルなら2マス先のNPCと話す。理由：店のカウンター越しに話せなかった（ユーザー報告）。
- v189: ctr の欄名を「向こう側の人と話せる（カウンター・鉄格子など）」に。理由：牢屋の鉄格子にも使えると分かるように（ユーザー提案）。
- v190: #zPin「📌 固定」。body.mpin で .mapwrap を position:sticky top:0。高さは camView で スマホ42%/PC70% に抑える。下の説明文は隠す。状態は localStorage 'rpgmaker-pin'。理由：ユーザー提案「上段にマップ、下段でタイルをスクロール」。専用マップ編集機ができるまでのつなぎ。
- v191: マップ下の操作説明を <details class="mhint"> に畳んだ。理由：邪魔だが消すのは惜しい（ユーザー）。他の長い説明文も同じく畳む候補。将来の説明書タブにも載せる予定。
- v192: 説明書タブ（data-tab=manual）。中身は src/manual.json {intro, chapters:[{id,title,secs:[{h,body,note}]}]}、build.py が __MANUAL__ に埋め込む。body/note は \n で段落。note は「注」＝ユーザーが実際に作って分かったこと（曹操の孫子注にならう、ユーザー発案）。注は私が会話から下書き→ユーザーが直す方針。openManual(id)／[data-manjump]で章へ飛ぶ。章を増やすときは manual.json に足すだけ。作りながらバグも直していく方針。
- v193: 料理＝道具 kind 8。列 msteps（効き目の歩数）、x.fx（FXT と同じ効果、fxEditorHTML を流用）、val>0 ならHP回復。食べると actor.meal={name,fx,steps}（満腹：1人1つ、上書き）。gearOn() に meal を含めるので fxSum の全効果がそのまま効く。歩数は afterStep→mealStep で全員分減らし、0で meal=null と withActor(a,applyBonus)。切れた知らせは出入口マスの上なら G.mealMsg に回して次の歩で出す（ワープを止めないため）。ステータス基本ページに「料理（残りN歩）」。fxText/mealText で効果を文章に。理由：回復はポーションと魔法があるので食べ物は持続強化で差別化（ユーザー発案）、満腹でバランス制御（ユーザー決定）。
- v194: 道具 it.cut/cside/csz（使った時のスチル）。useItem は useItem0 を包み、buzzer や「何も起こらなかった」以外なら結果に cut を付ける（say がスチルを出す）。明かりの点火にも付く。編集は data-icut="i|f"。スチル削除時に道具の参照も消す。理由：料理を食べた時に映える（ユーザー）。
- v195: 大きなNPC n.pass（通れるマス番号＝上の段から 段×b＋列）、n.prop（置物＝話しかけ・自動起動なし）。npcSolid(n,x,y) を free() の当たりに使う（npcAt は従来どおり全身）。話しかけは npcTalkAt（prop除外）。編集は #nPass のマス目（背景に絵、緑/赤）、大きさを変えると pass は消える。描画は足元のyで並べ替え済みなので、奥の段を歩くと絵が上に重なりくぐって見える。注意：#npcForm の input ハンドラが change より先に走るので、renderPassGrid では #nProp に触らない（showNpcForm で設定）。理由：巨大NPCで門を作ったら見た目より広くぶつかった（ユーザー）。
- v196: bigN の上限 4→8。bigImport は大きさ5以上なら1024px、それ以外は512px。NPCの描画は画面外で間引いていないので、足元が画面外でも体が見える。理由：大きな山・施設用（ユーザー）。
- v197: ゲーム内システム文の韓国語化（第1段）。P.lang='ko'。J(日本語,韓国語) で切り替え、KO() で判定。韓国語の助詞は pj(w,a,b)（パッチムで選ぶ、ㄹ終わりの으로/로も対応、日本語名など判定不能なら「은(는)」形）、ke/ki/ku/kr＝名前＋은는/이가/을를/으로로。対象：メニュー、状態画面、道具使用、装備、捨てる、特技（フィールド/戦闘）、戦闘の文全部、勝利・レベルアップ・全滅、店/宿/記録/倉庫のボタン、イベント命令の結果文、調合、町の発展。NPC種類の決まり台詞は SYS_KO（type.key）で、NPCに独自の文があればそちら優先。FXT_KO は料理効果の文用。設定は全般の data-glang。
  - まだ日本語のまま：編集画面すべて、初期サンプルデータ（名前など＝利用者が書き換える）、手紙のページ送り表示など細かい所。新しくゲーム内の文を足すときは必ず J() で韓国語も書くこと。
  - 依頼：韓国の方から「システムメッセージがハングルなら良い」と（ユーザー経由）。日本語は読めない方。
- v198: 称号の自動付け替えを既定オフに（P.titleOpt.auto===true の時だけ付け替え、mig198 で既存データも false に）。オフの時は称号がなくても付けない。獲得メッセージに「（メニューの「称号」で付けられる）」。理由：知らないうちに称号が変わるのを避け、付けるかはプレイヤーに任せる（ユーザー）。
- v199: 会話の窓の固定行数と自動送り。P.msgFix={on(既定true),lines(既定3)}、msgLines()。#msg.fix の高さ＝max(行数×1.6em, 顔の大きさ(.hasf))＋余白。say の show() で描いたあと msgSplit(el,pages,i,f)：はみ出したら文字数を二分探索→改行＞文末（。！？」など）＞読点の順に後ろ40%の範囲で区切り、残りを pages に差し込む（_cont＝効果音・演出・スチルを繰り返さない）。話し手：p.who なら続きも who（続きが自分の「名前：」で始まれば消す）、本文の「名前：」なら続きの頭に付ける。理由：本の自動ページ分けを会話にも（ユーザー発案）。
- v200: 店などのNPC n.sysWho（話す人の名前）。talkTo で G.spkN を設定（talk/battle/event 以外で sysWho があるとき）、backToField で消す。sysText の結果を SYS_OUT に記録し、say と note(=noteShow) は SYS_OUT で始まる文字列だけ {who:sysWho} に包む（「手に入れた」などのシステム文には顔を付けない）。理由：店主にも顔を（ユーザー）。
- v201: 直し。G.npcs はマップに入ったときの写しなので、テスト中にエディタで直した sysWho・sys が効かなかった。liveNpc(n)＝RM().npcs から同じidの元データを引き、talkTo の spkN と sysText で使う。教訓：ゲーム中のNPCは写し。エディタで直す値を読むときは元データを見る。
- v202: 直し2つ。(1) v197 の J() 一括置換で `return\`…\`` が `returnJ(` になり、記録所の記録帳選びで ReferenceError→会話から出られない。教訓：文字列を関数で包む一括置換のあとは、`\wJ(` のようにキーワードとくっついていないか検索すること。(2) v201 の liveNpc が条件つき会話のパターン（eff.variant）でも本体NPCを返し、種類違いでせりふが空・顔なし。liveNpc はパターンなら本体の variants から同じidを取り直して合成、本体なら種類が同じときだけ元データを使う。G.spkN は sysText の中で設定（talkTo では null に戻すだけ）。
  - 教訓：自分のテストは「普通の店NPC」だけだった。パターン（条件つき会話）で店にしている場合も必ず試すこと。
- v203: 乗り物の8コマ。読み込み時、幅が高さの4倍以上なら vehSheet8（8等分→コマごとに中身を切り出し→全コマ同じ縮尺で128×128に下ぞろえ、不透明なら白を透明に）、v.frames=8。drawVeh(g,v,px,py,dir,part)：コマ＝dir*2＋(450msごとの揺れ)、v.size(1〜3)で足元中心に大きく描く、part=1は下47%だけ（上半身表示で船体を主人公の上に重ねる用）。降りた時 S.veh[id].dir を保存し、停まっている船もその向き。上半身表示は大きさに合わせて主人公を (size-1)*T*0.53 上げる。理由：ユーザーが船の8コマを作った。
- v204: openCellPicker(mapId,x,y,done,opt)：opt.mapSel（#cpMap でマップも選ぶ）、opt.title、opt.cond/onCond（#cpCond で出てくる条件）。done(x,y,M) に選んだマップを渡す（以前は done の前に cpState=null にしていたので、乗り物は最初のマップのままだった＝不具合の原因）。拡大 cpState.z（＋×1.6／－／全体、上限はマス48px）、cpCenter で選んだマスへスクロール。.cpw は overflow:auto、.cpscroll は 56vh（スマホで下の欄が切れないように）。
- v205: NPCの動き 'flee'（see 以内なら距離が増える向きへ。遠いときはたまにうろつく）と 'route'（n.route＝U/D/L/R/W の文字列、W＝1秒休み、n.rloop===false で最後に止まる、ふさがれたら0.4秒ごとに再挑戦。実行中の位置は写しの n.ri）。速さ n.spd は chase/flee/route 共通。編集は #nRouteRow（data-rt ボタン、最大200歩）。理由：ユーザー提案。
- v206: タイル lift を -50〜70 に。ly<0 でも c.ov（はみ出し描画）を作る。はみ出し描画のループを1段上(y0-1)から回し、上のマスから下がってきた絵も描く（エディタ・ゲーム両方）。
- v207: 命令 look {who:'hero'|仲間id, sprite, face, portrait}（''＝変えない、'-'＝戻す、face 'none'＝顔なし）。実行で S.look[who] に入る（セーブに残る）。lookOf(who,k,既定) を leaderSprite・faceFor（{名前}と仲間の名前）・状態画面の立ち絵で使う。立ち絵は [data-lookimg] ボタン→pendingPortrait→#portraitFile。exportData は maps/events を歩いて kind==='look' の portrait も書き出す。NPC会話（CMD_KINDS）とイベント（EVCMD_OPTS）の両方、def 表2つにも追加済み。理由：夏侯惇の独眼竜のように途中で顔グラを変えたい（ユーザー）。
- v208: イベント命令 branch {cond, yes:[], no:[]}。編集は choice と同じ入れ子の仕組み（evList の lp パス）、条件は condOpts/condParse（data-ek=cond / condn）。実行は runList(condOK(cond)?yes:no, next)。allEntries/mapEntries も branch を辿る。NPC会話の命令には入れていない（NPCは「条件つきの会話」で分岐できるため）。理由：温泉の出入りを1イベントで（ユーザー）。
- v209: 条件ピッカー。condOpts の先頭 option に data-cond を付け、MutationObserver で見つけた条件 select を隠してボタン（.cpkb）を後ろに置く（cpkEnhance）。押すと #condPick（タブ＝optgroup、町は1つにまとめる／検索は全種類から部分一致、最大300件）。選ぶと元の select の value を変えて input と change を送るので、保存処理は従来のまま。select の中身が innerHTML で入れ替わるとボタンの文字も更新。理由：2日で条件が100超え、長い一覧で探せない（ユーザー）。
- v210: NPCの会話の編集をイベントと共通化。evList(ei,lp) は ei='n~欄名'（msgs / afterMsgs / v:番号）なら選択中NPCの boxArr を返す。renderBoxes は各 .boxes を evListHTML('n~'+欄,'') で描く（旧 boxAddRow は空に）。イベント編集の処理は evInput(t)（ef と ecmd）と evClick(b)（epick/eroute/eadd/edel/emv）に切り出し、#data と #npcForm（キャプチャで横取り）の両方から呼ぶ。描き直しは evRerender(ei)。npc 命令は NPC 側なら「このNPC」を選べる（self）。
  - 実行：say() は、EV_ONLY（choice/branch/end/move/fx/cutin/battle）か still（'none' 以外）を含むと runEvent({pages},done) に回す。runEvent(ev,after) は G.inEv で入れ子を防ぎ、終わりに backToField→after。titleScreen で G.inEv=false。
- v211: 名前の枠 #msgName（#msg の直後の兄弟、#msg[hidden]+#msgName で一緒に消える）。nameSplit(p)＝p.who か1行目の「名前：」を外に出す（P.nameBox===false でオフ）、msgBody(p,f)＝顔つきHTML＋名前、showName(el,name) で #msg の上に位置合わせ。say の show・msgSplit・noteShow・イベントの選択肢で使う。#msg の中身が他の処理で書き換わったら MutationObserver で名前の枠を隠す（el._nmH と比べる）。
- v212: fitSub()：名前の枠（#msgName）が出ていて #sub（戦闘の .bt 以外）と重なるなら、#sub を名前の枠の上へずらす（上限はHUDの下）、入りきらなければ maxHeight で縮める。#sub と #msgName の変化を MutationObserver で見て呼ぶ。理由：店のメニューと名前の枠が重なった（ユーザー報告）。
- v213: NPCの複製。#nStamp で npcStamp＝元NPC、npcTap で足元が空いたマスなら npcClone（深いコピー＋新id）を置く（snap で戻せる）。ほかのNPCを押すと終わる。範囲コピー clipTake は足元が範囲内のNPCも clip.npcs（dx,dy付き）に入れ、clipPaste で同じマスが空いていれば置く。undo の object 版に npcAdd（置いたidの一覧）を足し、戻すとき m.npcs から splice で消す（P.npcs は m.npcs と同じ配列なので作り直さないこと）。理由：桜並木で同じNPCを何百も作り直していた（ユーザー）。
- v214: 命令 stat {who:'hero'|'all'|仲間id, stat(STATK), n, dur:'perm'|'steps', steps, quiet}。perm は基本値を直接変える（maxhp/maxmp は hp/mp も増やす）、steps は actor.buffs に {name,fx:[{t:stat,v}],steps} を足し gearOn に含める（料理と別に重なる）。mealStep で buffs も減らし、切れたら知らせて applyBonus。状態画面に「強化」行。PERS に meal と buffs を追加（以前は仲間の料理が主人公に付いていた＝不具合も直った）。理由：秘伝の書の伝授（ユーザー）。
- v215: 敵の lines に on:'item' {item:'iN', consume}。bItemHook(k)＝生きている敵にその道具のセリフがあるか。戦闘の道具選びで、効果なしの道具（kind 0/6/7）でもフックがあれば使える（「〇〇を使った！」＋ bLines('item')、consume なら take）。効果のある道具も使ったあとに bLines('item') を足す（G.bUsed で照合）。理由：ゾーマと光の玉（ユーザー）。
- v216: LINE_FX 'morph'（x.fe＝変身後の敵の番号）。lineFx で同じ敵オブジェクトの中身を mkFoe(変身後) に入れ替え（参照は同じなので G.E などはそのまま、HP満タン、_i が変わるのでセリフの発火済みキーも別になる）、FX.morph で点滅。bLines は変身で _i が変わったら残りの旧セリフを止める。deaths は「倒されたとき」に未発火の変身があれば倒したメッセージ・崩れる演出を出さない（turnEnd の bLines('end') で復活してから勝敗判定）。理由：ドラクエ4のラスボスの変身（ユーザー）。
- v217: 特技 heal=3＝かばう。bSkills で対象選びなしに G.bq へ {cover:true}。execTurn のはじめに G.coverBy＝かばう人（敵が先に動いても効く）、foesAct で狙いが別の仲間なら coverBy（立っていれば）に差し替えて「AがBをかばった！」を前に付ける。turnEnd で解除。フィールドでは使えない。理由：ユーザー提案（スキルの効果を増やしていく第一弾）。
- v218: 敵の特技 kind 'cover'。enemyTurn で E._cov＝今のターン+1（次のターンの終わりまで）。runQ で狙いの敵とは別に _cov の生きた敵がいれば G.E をその敵にして実行し、当たったら「AがBをかばった！」を前に出す（全体攻撃は対象外）。仲間がいない・すでに構えているときは使わない。skHead は名前が空なら見出しなし。
- v219: 宿屋 n.restBgm / n.restStill（NPC_FIELDS.innfx）。泊まると innShow(L,#fade,fin)：スチルは #fade の中に img、曲は playBgm(id,true) で1回だけ、終わり（音声は BGM_EL.ended、MIDIは MIDI.timer が消えたら）かタップ／キーで fin、最後に playBgm(sceneBgm())。曲もスチルもなければ従来の効果音。
- v220: 倉庫 S.store.gold。預ける／引き出すの一覧の先頭に「お金」、金額は goldAsk（全部・半分・10000/1000/100/10/1 のうち上限未満）。倉庫中のHUDはお金・預けたお金・持ち物。全滅の半減は S.gold だけなので預金は守られる。理由：全滅ペナルティ対策（ユーザー）。
- v221: 帰還。道具 kind 9、特技 heal 4（フィールドのみ）。行き先 returnDest()＝S.lastRecord（記録所で記録した時の位置）か旅立ちの場所、doReturn でメッセージ→warpTo。マップ m.noReturn（#mapNoRet）で使用不可。理由：地域移動は施設で行い、魔法は記録所への脱出だけにする方針（ユーザー）。
- v222: 塗りつぶし #zFill（fillMode）。tile/roof/zone 層でタップすると floodFill（4方向、同じ値のつながり、Uint8Array で既訪問）、undo は cells の object 1つ。コピー・移動とは排他。理由：島の輪郭→中を埋める手間（ユーザー）。
- v223: 主武器の固定 P.fixW（主人公タブ data-fixw、主人公だけ：装備画面で武器欄を選ぶと「手放せない」）。補助武器 S.sub（武器の番号、PERS にも追加＝仲間も持てる）、武器の w.sub で補助可。SubW() を gearOn に入れて fx だけ効かせる（atk() は W() だけなので攻撃力は足さない）。isEq は補助中の武器も装備中扱い（売る・捨てる・預けるを防ぐ）。装備画面は subOK() のとき「補助」行、状態画面にも「補助」。理由：主武器は育て、補助で個性（ユーザー）。
- v224: #fileLite＝P から assets を空にした JSON（〇〇_テスト用.json）。ユーザーの実データは絵と音込みで400MB超なので、不具合調査にはこれを送ってもらう。読み込むと絵は出ないが、会話・NPC・イベント・条件などの動きはそのまま試せる。
  - 次のための約束：ユーザーからテスト用データが届いたら、作業用ディレクトリ（公開リポジトリの外）に置いて試すこと。リポジトリには絶対に入れない（ユーザーの物語・設定は非公開）。
- v225: drawChar は絵が無い・読めないとき 'villager' などの仮の絵で描く（以前は null.width でエラー）。ユーザーの実データ（テスト用、173KB、マップ6・NPC124・イベント6）で、全NPCの会話・全イベント・全NPCの編集欄を自動で回し、エラーなしを確認。データは /tmp/ud にだけ置き、リポジトリには入れていない。
  - 実データでの確認手順：localStorage 'wuxia-maker-v2' にJSONを入れて再読み込み → 各NPCに talkTo して Enter/Escape で進める・__run で各イベント・setED＋地図クリックで各NPCの編集欄を開く。
- v226: タイルピッカー #tilePick。タイルを選ぶ select に data-tpk を付ける（ato/gto/sto/under/imc/町の ts）→ tpkEnhance で隠してボタン化（MutationObserver）。窓はカテゴリータブ（tileCatList/inCat）、名前・番号の検索、TCの絵の一覧、数字以外の option（なし等）は上にボタン。選ぶと select の value を変えて input/change を送る。注意：グリッドの中のボタンは min-height:0 だと潰れるので grid-auto-rows:max-content。新しくタイルの select を作るときは data-tpk="1" を付けること。
- v227: 店NPCに n.noSell（NPC_FIELDS.noSell、shopのfieldsに追加）。ユーザーが牛乳の自販機を店で作ったら「買い取りもする自販機は変」と言われたため。オンなら main→そのまま buy、buy の取消・品切れは back（=bye）で店を出る。
- v228: 店に n.noBuy（買取屋：main→そのまま sell）と n.sellRate（買取の％、標準50）。ユーザーの発想：「どこの店でも買い取るのは変。野菜屋がロングソードを買い取るとか」→店ごとに買取の有無と率を変え、買取屋を探す楽しみを作る。noSell と noBuy が両方オンなら noSell が勝つ。
- v229: 店 n.sellVar（売った額を自作の変数に足す）＋町の段階 st.nv/st.nn（必要な実績＝変数≥nn、減らない。townNeed、townCost に表示、lack 判定）。ユーザーの考え：買い取るのは店にも利益があるから。たくさん売れば店や町が繁栄するのが理にかなう。経済を深くはしない方針なので、専用の仕組みは作らず変数につないだ（条件・称号・イベントにもそのまま使える）。
- v230: 状態異常タブを1つずつ表示（stSel、#stChips の data-stsel）。全身絵の大きさ x.portScale / P.dying.portScale（scRow、空なら P.player.portScale）。仲間ごとの状態異常の全身絵 x.allyP={仲間id:{p,sc}}（P.dying にも）→ allyStHTML、data-alst/alstdel/alstsc、stObj('st|i'/'dy|0')。status() は仲間を見ているとき allyP だけを使う（以前は主人公用の状態の絵が仲間にも出ていた＝直した）。exportData に allyP を追加。
- v231: 全身絵のプレビュー #portPv（#statPv は #stat の CSS を写したもの）。ボタン data-pv（絵のref）data-pvwho（'hero|状態名' か '仲間id|状態名'）。pvDraw は placePort/trimPic/fitText を使い、ゲームと同じ置き方。窓のつまみ #pvSc は元のつまみ（ボタンの親の range）に値を入れて input を送る＝保存される。#stat の CSS を変えたら #statPv もそろえること。
- v232: 仲間の称号 a.title（称号id）。curTitle() は仲間を見ているとき（S.__view）は m.title ?? allyDef.title を返す。gearOn と状態の窓の称号行も仲間に出すようにした。m.title は今は誰も書かない（あとで「仲間の称号を変える」命令を作るときの置き場）。称号の獲得（S.titles）は主人公だけのまま。
- v233: 状態異常の絵を見た目ごとに。x.lookP={変えた後の全身絵ref:{p,sc}}（P.dying も）。lookPics() が P.maps/P.events を歩いて kind:'look' の portrait を集める→ lookStHTML（data-lkst/lkstdel/lkstsc、ref に '|' が入っても良いよう残りを join）。status() は今の全身絵（lookOf）が lookP にあればそれを最優先、なければ今まで通り（主人公＝x.portrait、仲間＝allyP）。
- v234: 消す前の確認 #delAsk。document の capture の click で、.pane（#play 以外）の中の、文字が「消す／削除」で終わるボタンを止めて確認を出す（DEL_RE）。名前は近くの text input から（delName）。「消す」を押したら data-delok=1 と data-arm=1 をつけて押し直す＝昔の「もう一度押す」式（arm）も通る。mapDel のように変数で arm するボタンは、文字が「本当に」で始まったらもう一度押す。ユーザーが状態異常をうっかり消したのが3回あったため。新しく消すボタンを作るときは、文字を「〜を消す」にすれば自動でこの確認がかかる。
- v235: 見た目を変える に値 '<'（直前の見た目に戻す）。S.lookH[誰][sprite|face|portrait] に変える前の値（なければ null＝最初の見た目）を積み、'<' で1つ戻す（最大20）。'-'（最初に戻す）も積むので、その後の '<' で戻れる。ユーザーの例：基本A、冒険中B、入浴中C→出たらAでなくBに戻したい。
- v236: stat 命令の一時強化に key（能力:量）。同じ key がかかっていれば重ねず steps=max(残り,新しい歩数)。p.stack=true で昔どおり重ねる。理由：温泉に何度も入ると強化が重なり強くなりすぎる。v236 より前にかかった強化は key が無いので重なる（歩けば消えるので放置）。入浴のアイデア（状態異常を治す湯、噂話、湯巡りの称号、入浴中は装備が外れる、湯冷め）はユーザーと話しただけで未実装。「装備が外れる」は新しい命令が要る。
- v237: [data-lookimg] のハンドラが、読み込み後に renderEvents() しか呼ばず save() もしていなかった→NPCの会話（ei='n~…'）では画面が変わらず保存もされなかった。evRerender(ei)+save() に。v210 で NPC をイベント編集機に移したときの取りこぼし。NPC側で似たボタンを足すときは evRerender を使うこと。
- v238: faceFor()：話す人＝主人公の今の名前（fill('{名前}')）なら lookOf('hero','face') を使う。無ければ名前の顔→P.player.face。これまで今の顔に従うのは '{名前}' と仲間の名前だけだった。ユーザー：「顔を一つ決める仕様だと姿が3、4以上に増えると対応できない」。{名前} の候補に「主人公（今の名前・今の顔）」のラベル。
- v239: fitSub→fitSub0。入りきらないとき #sub に .tight（line-height1.3・上下の余白小）を付けて測り直し、それでも無理なら今まで通り上へ動かし最後に maxHeight（スクロール）。.tight を付け外しすると #sub の MutationObserver（class を見ている）が回り続けるので、fitSub の最後に subMO.takeRecords() で捨てる。
- v240: マップ m.dayKeep（外の時間帯を引き継ぐ）。mapDay()＝時間帯が効くか（dayCycle か dayKeep）、新しい mapDayRun()＝歩くと時間が進むか（dayCycle だけ）。afterStep の時間を進める所だけ mapDayRun に。UI は dayCycle がオフのときだけ #mapDayKeep を出す。ユーザー：フィールドだけ時間が進む設定で、夜のまま村に入ったら村も夜にしたい。ダンジョン・室内はしたくないのでマップごとのチェック。
- v241: スチル st.full（データベース→画像→スチルの「出し方」data-stfull）。setStill で #evimg に .full（inset0・object-fit:cover・枠なし）。syncVN() が #evimg/#evbg の hidden と class を MutationObserver で見て #screen.vn を付け外し→ .gw を rgba(6,5,15,.5) に（窓の色のテーマより優先）、#msg の文字に影。絵の縦横比が画面と違うと端が切れる（cover）。顔はスチルが出ている間は今まで通り出ない。
- v242: st.full はカットイン（cutinCmd の #evcut、battleCut の #bcut）でも効く：className='full'（+in-fade）。CSS #evcut.full/#bcut.full。syncVN は #evcut が full で出ていても .vn。ユーザーがカットインで画面いっぱいのスチルを出したら「カットインの大きさ」に従ってしまったため。
- v243: 特技 s.lookCut={変えた後の立ち絵ref:スチルid}（COLS.skills に 'lookcut' 列、select data-lkc="i|ref"）。skCut(s,A) が使った人（A.__view なら仲間）の今の立ち絵（lookOf）で選び、無ければ s.cut。主人公・仲間の特技の cut:s.cut を全部 skCut(s,S) に。スチルを消すと lookCut からも外す。状態異常の lookP（v233）と同じく「見た目を変える」の立ち絵がキー（lookPics）。
- v244: スチル st.lookAlt={主人公の変えた後の立ち絵ref:スチルid}（データベース→画像のスチルの「見た目を変えたときの差し替え」、data-stalt）。altSt(id) が今の主人公の立ち絵で差し替える。setStill・cutinCmd・battleCut・innShow の4か所で使う＝会話/カットイン/戦闘/調合/道具/宿すべて。ユーザー：「主人公のスチルを使うどこにでも」。特技の lookCut（v243、使った人の立ち絵で選ぶ＝仲間にも効く）はそのまま残し、skCut→battleCut→altSt と両方効く。
- v245: エフェクト ex.wide/shake/flash。playEfx の頭で wide なら playEfxWide：#screen を覆う canvas #efs（#bcut のあと・#msg の前＝会話の窓は上）に cover の大きさ×size% で中央に描く。efsId/efsUntil で、全体攻撃で敵ごとに呼ばれても流れている間はやり直さない。shake は #screen.bigshake を全体の35%の所で。flash は 30〜55% で白を重ねる。プレビュー（#efxPv）ではその小さい canvas に描く。ユーザーの例えはイオナズン。
- v246: 衣装＝GEAR.o（list:'outfits',own:'ownedO',eq:'outfit',stat:'def'）。P.outfits は normalize の頭で作る（[0]=なし）。o.look={sprite,face,portrait}（outfitLookHTML、data-olk/olkimg/olkdel）。lookOf(who='hero') はイベントの look が無ければ outfitNow() の look を使う＝優先：イベント＞衣装＞最初。OU() は仲間を見ているとき（__view）は無し＝主人公だけ。def()・gearOn・playerRes に衣装を足した。装備の窓は衣装が「なし」しか無いゲームや仲間では衣装の行を出さない。lookPics に衣装の立ち絵も入れた。COLS/RS/REC_KEY/REC_N/REC_EL/renderDB/data-add に outfits。
- v247: (1) 衣装の画面に outfitLinksHTML(ref)：状態異常（data-lkst/lkstdel を使い回し。lkstdel は renderDB に変更）・特技（data-lkc）・スチルの差し替え（data-stalt、足すのは data-oaltadd＝いったん lookAlt[ref]=自分のid を置き場にして選ばせる。altSt は自分自身は無視）。衣装の立ち絵を読み込み直すと remapLookRef(old,new) で lookP/lookCut/lookAlt のキーを付け替える。(2) スチル st.cat、画像タブに #stQ と #stTabs（stCat、描画は renderEvents の中）。(3) スチルの select は自動で見つけて（isStillSel：value がスチルidか ''/none/black だけ）data-spk+data-tpk を付け、タイルの窓 #tilePick を tpkMode='still' で使い回す。MutationObserver は select が足されるたびに tpkEnhance。
- v248: details に data-keep を付けると、toggle を KEEP_OPEN に覚えて描き直しても開いたまま（今は衣装の3つの欄だけ）。衣装の状態異常の行にも scRow（data-lkstsc＝既存の handler、プレビューは data-pv）。ユーザー報告：絵を入れると欄が閉じて不便、大きさとプレビューも欲しい。
- v249: スチルの画面＝#stillList（.stgal、data-stpick の絵のボタン）＋#stillEdit（選んだ stEd の1枚だけ figure.sted）。data-stsel は状態異常で使っているので使わないこと。足したスチルは stCat のカテゴリーに入れて stEd に。#stTabs/#tpkTabs のボタンは flex:0 0 auto＋nowrap（縦に潰れていた）。一覧のスクロールは g.scrollTop で（scrollIntoView はページごと動くので使わない）。
- v250: 状態の窓の .v は 80% までしか縮めず、それでも入らなければ white-space:normal＋word-break:keep-all で2行に（前は45%まで縮めて行がずれた）。料理は「名前\u200b（あと○歩）」で、（ の前で折れる。
- v251: S.outfit が undefined だと keyName('oundefined')＝「？」。新しいゲームの G.S に outfit:0,ownedO:[]、loadGame でも補う、装備の窓は +S[eq]||0。新しい装備の種類を足すときは初期値を忘れないこと。
- v252: 装備品タブに #gearTabs（data-gt）。各 .win に data-gw=w/a/c/o、showGearTab() で1つだけ出す（gearTab）。防具・アクセの .two は .gtwo で block に。
- v253: skHead の末尾に見えない印 HEADM（U+2063）。say() の頭の splitHeads が、cut のあるページを ①{text:名前＋セリフ,cut,cside,csz,se:'magic'} ②{残り＝ダメージ文, fx, tgt, se…} に分ける。cut が無ければ印を消すだけ。ユーザー：エフェクト→一瞬でカットインの順だと何が起きたか分かりにくい。
- v254: 道具 x.cat（COLS.items の 'icat'＝datalist #iCatDl つき input）。renderRec('items') の上に #iCatTabs（data-icat、iCat）で select の option をしぼる。cat の change で描き直し。ユーザーは調合で道具がかなり増える見込み（いなほの中で考えていた）。ゲーム内の袋の分類はまだ（必要なら次に）。
- v255: 宿の innShow 中に編集タブへ行くと、戻ったとき enterPlay が sceneBgm を流して宿のBGMを上書き→「BGMが終わった」が来ず（上限180秒まで）#fade.on＋スチルが残った。タイトルへ戻っても #fade は誰も片付けないので残り続けた。直し：G.innEnd（タブを離れるときに呼ぶ）、end() は G.S が変わっていたら fadeReset() だけ、titleScreen の頭で fadeReset()。
- v256: P.cur（curU()、空なら「両」）。sysText の置き換えに {単位}、宿 ask・鍛冶屋 ask の既定文と韓国語を {単位} に（ユーザーが自分で書き換えて保存した文は「両」のまま＝自分で直してもらう）。スチルの枠 P.stillFrame={kind,img,cut}／st.frame。applyFrame(im,st)：.fr-ornate（box-shadow の重ねで金の額縁）・.fr-none・.fr-img（border-image: url ${cut}% fill stretch）。setStill と innShow の img に付ける。カットインには付けていない。
- v257: NPC n.floor（#nFloor）。drawField で ents の前に floor のNPCだけ y 順で描く（ents からは外す）。npcSolid は floor なら常に false（通れる）。npcTalkAt は floor でないNPCを優先。ユーザー：巨大NPCが下になれば大きなカーペットや魔法陣を数十のタイル無しで描ける。
- v258: 仲間タブ alSel（data-alsel のボタン、2人以上のとき出す）。renderAllies は alSel の1人だけ描く。名前を変えたらボタンの文字も変える。
- v259: 特技 s.pmp/pmin/pboost（力を合わせる）と s.allmp/amul（使い切り）。bSkills で仲間の数とMPを確かめ、実行時に spendSk(s,S)（MPを払い {mult,flat,line}）→ skPow2 → headSp（skHead の HEADM の前に「○○が力を貸した！」などを入れる＝カットインのページに出る）。仲間の判定は sameActor（ally id）。今は戦闘の攻撃特技（単体・全体）だけ。回復特技やフィールドでは未対応。
- v260: 戦闘中だけの補助 S.bb（PERS に 'bb'＝仲間ごと）。heal=5 属性付与（s.elem、atkElem() がふつうの攻撃の属性。W().elem||'' を全部 atkElem() に置き換えた）、heal=6 能力（s.bst/bpct/turns、bbMul(k) を atk/def/spdT/magT に掛ける）。supportSk(s,list)、turnEnd で bbTick、endBattle で bbClear。フィールドでは使えない。敵へのデバフ（ルカニ型）・敵の補助はまだ。
- v261: NPC 種類 tavern（tavern(n,pages)）。待っている仲間＝H.mem にいて H.order にいない人（leaveAlly は mem を消さないので、外れた仲間も自然に酒場にいる）。sysText に {仲間}。joinAlly は満員でも hasTavern() なら mem を作って 'tavern' を返す（event 'party' は「酒場で待っている」と言う）。パーティの上限は4のまま。
- v262: 酒場の n.tvShow（既定オン）。addGuests(keep)：マップに tavern がいれば、待っている仲間ごとに {id:'tg_'+仲間id, guest, move:'wander'} の仮NPCを主人の近く（半径5）の空いたマスに足す。G.npcs を作る所（マップに入る・refreshNpcs）で呼ぶ。talkTo の頭で n.guest なら guestTalk（はい→H.order に足して仮NPCを消す）。仮NPCは保存されない（毎回作り直す）。
- v263: 仲間 a.growth={str,vit,spd,mag,hp,mp}（無い欄は P.growth）、a.growType。GROW_T の倍率（力,耐久,速さ,魔力,HP,MP）で scaleGrow(P.growth[k],倍率) して表を作る（「n」は 1〜n として lo/hi に倍率）。levelUpOnce は S.ally の growth を先に見る。主人公の成長は今まで通り P.growth（＝標準）。
- v264: オートタイル。中心タイル t.auto={l,r,t,b,otl,otr,obl,obr,itl,itr,ibl,ibr,also}。autoIndex() で AUTO_OF（タイル→中心）、autoImg(t,get) が周り8マスから角ごとの部品を選んで 64px の絵を合成（AUTO_CACHE、キー＝中心:8ビット）。角の選び方：縦横とも仲間→斜めも仲間なら中心、でなければ内の角／縦横とも違う→外の角／縦だけ違う→上下の辺／横だけ違う→左右の辺。マップの外は仲間扱い。drawField と drawMap（編集）で使う。buildTC で索引を捨てる。test.html に __buildTC を足した（tools/build.py）。ユーザーの海岸線タイル：140〜155,187,156〜160,186,188〜193（野）、水=2、海岸107〜139（水）、野水境界161〜168。どれがどの役かはユーザーが選ぶ。
- v265: autoImg は角ごとに [部品, 下に敷く隣のタイル] を選ぶ（辺＝その向きの隣、外の角＝縦の隣、内の角＝斜めの隣）。隣が別のオートタイルの仲間ならその中心の絵を敷く。a.key='green' なら keyedPart() で部品の緑っぽい画素（g−max(r,b)>18、6〜18は半透明）を抜く（AUTO_KEYED）。キャッシュのキーに敷くタイルも入れた。ユーザーの望み：水と砂漠・雪原の境も、草と水の境と同じ形で統一したい（＝部品は1セット）。
- v266: タイル t.gnd（地面）。autoImg の under(u)：別のオートタイルの仲間→その中心／それ以外は t.gnd→t.under→u（その地面がオートタイルの仲間なら中心）。一括：data-gndcat/data-gndto/data-gndset（カテゴリーが一致・gnd 未設定・オートタイルの仲間でないタイルだけ）。ユーザー報告：山の絵の10%が岸に切れ端として残る。
- v267: タイル t.hide。buildPalette は palHid が false なら隠す（#palHidBtn で切り替え）、tpkDraw のタイル窓も今選んでいる物・番号で探した物以外は出さない、DB の一覧は opacity .45。data-auhide で auto.also のタイルを一括で隠す。理由：オートタイルで使わなくなった組み合わせタイルを、消すのは不安なのでまず隠したい。
- v268: auto.also を絵の一覧（data-aurm で外す）＋ data-tf="au_add"（data-tpk のタイル窓で1枚ずつ足す。中心と12部品と入っている物は候補から外す）。番号の入力欄は details の中に残した。
- v269: タイルの窓の複数選択。select に data-multi があると tpkMulti（Set）、押すと切り替え（.on）、#tpkOk で sel.dataset.mv='1,2,3' を付けて input を送る。受け取る側は d.mv を読む（今は au_add だけ）。
- v270: data-auhide は 12部品＋also を隠す（中心は隠さない）。ボタンはオートタイルがオンなら常に出す。
- v271: auto.z（重なり順）。autoImg の same() は、相手が別のオートタイルで z が自分より大きければ「仲間」扱い＝自分は境目を描かない（高いほうが描く）。同じ z なら今まで通り両方描く。ユーザーが砂もオートタイルにしたら、砂と水の境が二重（砂の縁＋水の岸）になった。
- v272: 隠す（hide）とオートタイルの関係：also から外す（data-aurm）・部品を替える・オートタイルをやめる、のときは関係していたタイルの hide を消す。タイル窓は select に data-showhid があれば隠したタイルも出す（au_add と 12部品の欄）。ユーザー報告：仲間から外しても隠れたまま。
- v273: タイルの一覧の上 #tgHid に data-unhide=loose（AUTO_OF に無い＝部品でも仲間でもない隠したタイル）／all。v272 より前に仲間から外して隠れたままのタイルの救済。
- v274: autoImg(t,get,depth) を作り直し。角ごとに [部品, 隣のdx,dy, 外の角なら横の隣ox]。下に敷くのは look(dx,dy)＝隣がほかのオートタイルなら autoImg(隣, ずらした get, depth+1)（深さ1まで）、それ以外は地面（gnd→under→自分）。隣の絵からは、こちらに接する側の4分の1を切って敷く（sx=dx<0?h:0 など）。外の角は縦の隣を敷いてから、横の隣に近い三角を clip して横の隣で敷き直す。合成した絵に _key を持たせ、キャッシュのキーに入れる。ユーザー報告：砂・水・草が接する所にパターンのあるぎこちなさ（四角い出っ張り・切れた境目）。
- v275: autoImg の内側の角の判定 dg=same(斜め)||!own(横)||!own(縦)。own は本当に同じグループ（上に重なる高いzのオートタイルは含まない）。理由：低いz（砂）は水を自分扱いするので、水の向こうの斜めの草に反応して砂の角に草の耳が出ていた（ユーザー報告の画像3・4）。試したがやめた案：外の角の『いちばん角の4分の1』を斜めの隣に合わせる／縦と横が同じグループなら三角分けをやめる→どちらも草の帯がはみ出して悪化。水の行き止まりが砂と草の境目にぴったり当たる所の小さな斜めの切れ目は、マス単位のオートタイルでは残る（角の点ごとに地形を持つ方式でないと消えない）。
- v276: autoGenParts(c)。真ん中の元画像（実寸）から12部品を作る。符号付き距離 sd で透明度（1pxやわらか）。辺の深さ＝B+w(位置)、w は半マス周期の sin の和で 0 と h でゼロ → 4分の1の継ぎ目で全部品がぴったり合う。外の角は半径Rで丸め、内の角は半径Bの四分円。ふちは sd が小さい所を暗く/明るく。a.gw/ga/gr/grim に設定、a.gen={部品キー:タイル番号}。新しいタイルは真ん中の複製（auto/under/gnd を消す）に genOf=c・hide=true。作り直しは genOf が合うときだけ同じ番号の img を差し替え。a.key は '' にする（透明で抜くので緑抜きは不要）。テスト用に build.py が window.__agp を足す。ユーザー案：街道と草地の境目を描かずに作りたい→雪原にも。
- v277: au_z の変更では renderTiles() を呼ばない（作り直しでスクロールが上に戻っていた。ユーザー報告）。数字だけなので画面を作り直す必要がない。
- v278: タイル t.autoKeep。autoImg で t が仲間（also）かつ autoKeep なら、真ん中の4分の1に TC[t]（cen）を使う。キャッシュのキーに cen。理由：also に入れたタイルは真ん中の水で描かれて絵が消えていた。手描きの海岸タイルも also に入っているので、全部を自分の絵にはできず、タイルごとの印にした。ユーザー案：蓮・暗礁に海岸線ができないように。
- v279: autoGenParts に a.grt（ふちの絵のタイル番号）・a.grw（ふちの太さ%）・a.gwall（下の壁の高さ%）。辺ごとに C(sd, 帯の幅) を取り、帯の中ならふちの絵の同じ座標の色（透明度は切り口のまま）。下の辺（B_）と、下を含む外の角だけ帯＝bw+wall。内の角には壁をつけない（つけると斜めのマスに大きなこぶが出た）。ユーザー案：洞窟タイルを1枚完結からオートタイルへ（黒が他と接すると境目）。
- v280: マップの遠景。エントリ（edm()/RM()）に bgSt（スチルid）・bgTile（透けるタイル番号）・bgPar（%、既定30）。drawField で黒く塗ったあと、絵を画面の高さ×1.15 にして横にくり返し、横は cx*T*par でずらし、縦はマップ内の位置の割合でずらす。BG_T（大域）を立ててからタイルを描き、BG_T のマスは描かない。autoImg の look は BG_T の隣を {im:null,k:'bg'} にして下に何も敷かない（境目の向こうが透ける）。描き終えたら BG_T=null（エディターの drawMap は今までどおり透けるタイルをそのまま描く）。BG_IMG に Image をためる。UI は #mapBgBox（fillBgUI）。ユーザー案：FF6の山のマップのように山脈と空の背景（北信五岳を見て）。
- v281: autoKeep のタイルは autoImg が null（自分の絵そのまま。v278 の cen は事実上使われない）。look でも autoKeep の隣はオートタイル扱いせず ground() を敷く。理由：砂漠の隣の壁に要らない境目が出た（ユーザー報告）。壁を砂漠の also に足すと壁のマスまで砂の部品で描かれるので、「この絵のまま」を部品ごと止める形にした。z はオートタイルどうしにしか効かない。
- v282: autoKeep のタイルは autoImg(c,get)（そのマスを真ん中として描いた姿＝岸も含む）を下に描き、その上に TC[t] を重ねる（キー 'k'+t+'|'+下の_key）。透明な背景の橋・蓮なら岸の波打ち際がつながる。ユーザー案：橋を3枚（上端・真ん中・下端）で済ませたい、岸へのつなぎ方に悩んでいた。
- v283: #tgHid をタイル一覧の窓のいちばん下（説明文のあと）へ。あまり使わないので（ユーザー案）。
- v284: 敵の特技 kind='summon'、k.sum＝敵の番号（shiftEnemyRefs も直す）。sumSlot：3体未満なら末尾、3体なら倒れた/逃げた敵の場所、1枚絵（imgMode scene）が絡むと null。summonFoe：mkFoe して _sumT=今のターン・gone=true で置き、表示は fx 'summon'（FX.summon で gone を外して描き直す）でメッセージに合わせて現れる。場所を譲った敵は G.ENX に入れ、win() の D に含める（経験値・お金）。foesAct は _sumT が今のターンの敵を動かさない。名前は同じ名前の生きている敵に A/B/C を振り直す。ユーザー案：特定の敵を召喚（魔法でも、チンピラが仲間を呼ぶでも）。最大数3は buildGroup と同じ。
- v285: 敵の split（%）・splitNo（属性、「、」区切り）・splitHalf（chk）。COLS と EN_GROUPS『分裂』。hitEnemy で傷が入って生きていれば判定し、summonFoe({sum:E._i}) を使う（空き判定も同じ）。分身は gone のまま E._kid に置き、FX.hit の点滅が終わったら見せる。fx が hit でない攻撃でも見え残りがないよう、battleMenu の頭で『gone なのに生きている敵』を全部見せる。ユーザー案：一般攻撃で分裂する敵、特定属性なら分裂しない（耐性とは別）。
- v286: autoImg を「角（頂点）ごとの重ね描き」に作り直し（v274〜275 の隣の絵を写す方式・三角分け・耳の判定は廃止）。
  各4分の1（角 ci）で、自分X・縦の隣V・横の隣H・斜めD の4マスを見る。layer(L)：L が present か（L の仲間／L より高いマスなら landAt(ほかの3マス, そのマスのz) が L 以上）で部品を選び、真ん中でなければ下に landAt([V,H,D], z(L)) を描いてから（オートタイルなら再帰、ふつうのタイルなら地面 gnd→under→自分、透けるタイル BG_T なら何もなし）部品を緑抜き等で重ねる。zOf：ふつう -1、BG_T -2、オートタイルは z。描画は op 列（c=真ん中、g=地面、p=部品:キー）をキャッシュのキーにする。
  理由：ユーザーが『見せ方が変わってももっと自然なら』と希望。水の行き止まりで砂の肩・斜めの切れ目・草の耳が出ていたのは、低い地形が高い地形を常に自分扱いしていたため。角ごとに陸を決めると境目が1本の線でつながる（Warcraft3/デュアルグリッドの考え方を今の12部品で）。
- v287: isKeep(v)。present は keep を常に『ある』、landAt は keep を陸に選ばない。仲間に入っていない keep タイルは、上下左右のオートタイルのうち z がいちばん高いグループを c にして、その真ん中として描いた上に自分の絵を重ねる（なければ自分の絵だけ＝null）。ユーザー案：チェックだけで効くように（壁などわざと境目を作らない、困れば外す）。also に入った keep も同じく全オートタイルに対して境目なし。
- v288: 選択肢 p.n（2〜4）、3つ目と4つ目は c3L/c3・c4L/c4（evList の道筋は '3.c3' など、allEntries/mapEntries も対応）。キャンセル＝いちばん下。n を変えると evRerender。『イベントを終える』は G.evEndCmd=true を立ててから finish。戦闘NPCの talk は会話の前に G.evEndCmd=false、会話のあと立っていれば戦闘しない。ユーザー案：選択肢をもっと／戦闘NPCで引き下がれば戦闘なし。
- v289: move の who 一覧は edm()（今編集中のマップ）の NPC だけ。'self'＝G.talkN（話しかけたNPC）。今の値がほかのマップのNPCならその1人だけ『（ほかのマップ）』で残す。ユーザー報告：全マップのNPC（置物まで）が並んで選びにくい。
- v290: move に p.spd（0.45/0.8/1.2/1.7、既定0.8＝今までの速さ）。scriptTick の NPC の歩きに掛ける。主人公には出さない（主人公の歩きはふだんの処理）。who を変えたら evRerender。ユーザー案：チンピラが走って近づく。
- v291: 戦闘NPC n.winStay（''＝すぐ消える／'after'＝afterMsgs のあと消える／'stay'＝残る）、n.beatMsgs（stay のとき話しかけた会話）。stay は S.beat に id を入れ、talk の頭で S.beat にあれば beatMsgs（なければ『……』）で戦わない。パターン（variants）の枠の置き換えを afterMsgs/beatMsgs の両方に。winStay を変えたら renderTypePanel。ユーザー案：戦闘後に会話して倒れる／倒れずに居続ける。
- v292: move の p.nowait。moveCmd は G.script があれば movers に足す（同じ人は入れ替え）。nowait なら done を変えずすぐ next、待つ move が来たら done＝全員歩き終わってから next。npcCmdFields も edm() のNPC＋self（常に出す）＋ほかのマップの今の値だけ残す。イベント戦闘の敵2・3体はもともとある。ユーザー案：別れ道の両方から敵が1人ずつ迫り、2人同時に戦闘。
- v293: 主人公が着いた直後（afterStep のすぐあと）にも npcAuto。今まではループの後ろでだけ調べていたので、押しっぱなしだと先に次の一歩が始まり、1マス先で起きていた（ユーザー報告）。 npcAuto は歩いている途中（n.mv）のNPCも調べ、起きるときは arrive(n) で着いた所に置く。
- v294: 戦闘NPCの enemy2/enemy3（文字列、''＝なし、data-str）。buildGroup は cb.extra がなければ npc の enemy2/3 を足す。shiftEnemyRefs も対応（消した敵なら ''）。ユーザー指摘：戦闘NPCは敵1体しか選べない（イベントの戦闘命令は前から3体）。
- v295: タイル t.underAuto（下地の選択肢 'auto'、under は null）。autoImg の頭で、オートタイルの仲間でなく（keep でオートタイルの隣があるときは keep を優先）underAuto なら underAutoImg：上下左右の地面（gnd→under→自分、オートタイルなら真ん中）の多数決（同数は下・左・右・上）を下に敷いて自分の絵を重ねる。隣も underAuto なら数えない。キャッシュ 'u'+t+'|'+地面。ユーザー案：透明な背景のベッドを床ごとに作らずに済ませたい（蓮と同じ考え）。
- v296: マップの2層化。map.o（物、-1＝なし、rle で保存、読み込みで長さが合わなければ -1 で作る）。エディター：描くもの『物』（layer 'obj'、LK={tile:'t',roof:'r',obj:'o',zone:'z'}）、#objBox（消しゴム objErase・物だけ見る #objOnly）、塗る・塗りつぶし・戻す・コピー/貼り付け・広さ変更・新しいマップ・タイルの使用数/削除の番号ずらしも o に対応。drawMap は地面のあと物を描く（ov も両方）。
  実行時：G.o＝map.o の写し。tileAt＝物があれば物、なければ地面（通れる・調べる・宝箱・カウンター・free などの働きはこれで物優先）。groundAt＝地面だけ（描く・オートタイルの隣）。objAt。setCell は物があれば物を変え、cellT のキーは 'map:o'+i。applyGrowth と opened の復元も物に対応。drawField は地面→物（top でないもの）→ov（両層）→…→top（両層）。小さい地図にも物。
  理由：ユーザー案（家具と地面を分ける）。作業量が増える前に。今までのマップは物が空なのでそのまま動く。underAuto（v295）は残す（物の層に移すまでのつなぎ）。
- 今後（ユーザーと合意、まだ作らない）：使わなくなったタイルの安全な削除。今の削除はマップの t/r/o と一部しか番号をずらさない。オートタイル（部品・also・gnd・under・grt・gen/genOf・z）、ctiles、町の段階タイル、乗り物の tiles、遠景の bgTile、イベント命令のタイル番号、成長（grow.to）・調べる（search.to）・アニメ、戦闘背景などもずらす必要がある。案：『どこにも使われていないタイル』の一覧→まとめて削除（番号を全部の設定でずらす）。
- v297: タイルのカテゴリー改名：#tileCats の変更で、数が同じなら同じ位置で名前が変わったものを改名とみなし、t.cat も書き換え（新しい名前がもとの一覧にあれば並べ替えなので何もしない）。#tcMoveRow（tcFrom→tcTo、未分類も可）でまとめて移す。ユーザー案：途中でカテゴリー名を変えたい。
- v298: タイル一覧の窓で、カテゴリー編集（#tileCats・#tcMoveRow）と #tgHid を details.sysd に入れて畳む（静的HTMLなので開閉はそのまま残る）。ユーザー案：毎回は使わない欄は畳む。ほかのタブにも広げる候補。
- v299: move の一覧から n.prop を外す（今の値なら残す）。npc（出す・消す）は置物を別の optgroup『置物』で最後に。ユーザー案：桜など置物だらけのマップで選びにくい。
- v300: drawBattle の複数敵の縮み率 sc を .82/.68→.96/.9、横の上限を 480*.92/n→480*1.2/n。ユーザー報告：3体だと小さすぎる。
- v301: 複数の敵の並び POS＝[x, 大きさ, 持ち上げ]。3体 [[118,.8,26],[240,1,0],[362,.8,26]]、2体 [[175,.84,22],[305,1,0]]。大きさの小さい順（奥）から描く。drawFoe に lift（足元を上げる）を足し、見分けの文字も lift だけ上げる。横の上限は 480*.62。ユーザー案：並ばずに1体は少し前に。
- v302: 戦闘の始まり方 first（''/'pre'/'amb'）。命令 p.first→cb.first、戦闘NPC n.first（NPC_FIELDS）。startBattle で乱数の G.bfirst を上書き（先制・奇襲の文と動きは今までのものをそのまま使う）。ユーザー案：挟み撃ちと合わせたい。
- v303: 出現エリア 1〜99（#zoneNum で 6 以上を選ぶ）。zcol(z) で5色をくり返す。敵の zone は文字列も可（zonesOf：「、」区切りで複数）。COLS の zone を text に。理由：エリア番号は全マップ共通なのに5つしかなく、マップが増えると足りない（ユーザーの質問から）。
- v304: P.zoneEnc[エリア番号]＝出会いやすさ%（既定100、1歩ごと 1/12 に掛ける）。#zoneOpt に #zoneEncSel。ユーザー案：敵が出やすい所を作りたい。
- v305: 魔除け。道具 kind=10（wsteps・wweak）、特技 heal=7（wsteps・wweak、戦闘中は使えない）。startWard→S.ward={steps,weak,name}。afterStep で歩くたびに減らし、0で『効き目が切れた』。wardPool：weak なしなら出会わない、weak なら e.atk > def() の敵だけ（群れの仲間も同じ pool なので混ざらない）。ユーザー案：ドラクエのトヘロス・聖水。
- v306: fieldMenu の会話・調査は closeAll() してから talk()/search()。ユーザー案：会話中に右上のメニューが残るのを消したい。
- v307: qtyPick(el,max,price,onOk,onCancel)＝個数を選ぶ窓（ui.stack に積む。上+1/下-1/右+10/左-10、data-q ボタン）。shop の買うで、装備でなく、買える数（99−持ち数とお金）が2以上なら個数を選ぶ（はい/いいえは飛ばす）。1つしか買えないときは今までどおり。ユーザー案：まとめ買い。 売るときも同じ（道具を2つ以上持っていれば qtyPick、okL＝『これで売る』、sellVar には合計）。
- v308: qtyPick の見た目。#sub.qtyw（上の方に出す）と .qty のCSS（.opt の block/幅100%を上書き）。menu() の render で qtyw を外す。ユーザー報告：縦に並んで会話の窓に隠れていた。
- v309: body.mpin.typing でマップの sticky を外す。focusin（テキスト系の入力・textarea、#game の中は除く）で typing を付けて入力欄を真ん中へ scrollIntoView、focusout で外す。ユーザー報告：固定したマップの下で会話の入力欄の上の方が見えない。
- v310: NPC 種類 teach（道場・師匠）。n.lessons=[{k:'r'|'s',id（レシピid／特技番号）,price,lv,flag}]、編集は data-les/lesadd/lesdel（バリエーションも）。teach()：一覧（覚えたものに＊）→覚えている／条件フラグ／調合レベル不足→はい・いいえ→お金を払って覚える（レシピ S.rcp、特技は主人公の S.skills）。レシピ r.teach（教わって覚える）は recipesAt で S.rcp にないと出ない。文言 texts（ask・learned・needLv など、{名前}{値段}{レベル}）。ユーザー案：昔話した『道場』をレシピの先生に。各町ごとに違うレシピ、調合レベル条件。
- v311: status の stB(k,shown)：素＝S[k]−S.bonus[k]、差＝表示値−素。差があれば {h:'素<span 紫/赤>（±差）</span>'}。行の値が {h} なら生HTML、'\n' を含む文字列なら .v2（2行、行ごとに nowrap、55%まで縮める）。料理は名前\n（あと○歩）。縮める下限を80%→70%。ユーザー案。 表示は（±差）を素の値の前に（右端がそろう、ユーザー案）。
- v312: menu() の key で、2列の #menu 以外の一覧は ←→ で見えている行数ぶん動く（ページ送り）。ユーザー案：道具の一覧で→次のページ。
- v313: teach の免許皆伝。全部 known なら一覧の代わりに texts.master、n.masterFlag を ON。最後の1つを覚えた直後も learned→list で皆伝になる。ユーザー案：道場の寿命、皆伝も変数に。
- v314: gearInfo(k,back) を #stat に出す（決定・取消・タップで閉じて back）。道具の装備品のサブメニューに『詳しく見る』（3つ目、c===2）。特殊効果は fxText を1行ずつ、合う特技は武器の種類から。ユーザー案：魔法武器の詳細が分からない。 装備の説明は200字まで（cellHTML の desc で表を見て maxlength 切り替え）。横の #desc は40字で…。
- v315: .dbg[data-g=art] の直下の .win を見出し（h2）からタブ #artTabs（data-at／data-aw）に。1つだけ表示、localStorage 'rpgmaker-arttab' で覚える。ユーザー案：画像タブが長すぎる。
- v316: 称号 tlSel（data-tlsel のボタン、2つ以上のとき）。renderTitles は選んだ1つだけ描く。追加で選ぶ、名前を変えるとボタンの文字も変える。ユーザー案。 選び方はボタンの並びをやめて選ぶ欄 data-tlpick＋◀▶ data-tlstep に（称号が増えても場所を取らない、ユーザー案）。
- v317: 道具の uwhere（''/'maps'/'spot'）・umaps（マップid、data-umap のチェック）・uspot（目印のNPC名、前か足元を npcCovers で）・uev（イベントid、evsel）・ukeep。useOK(it)。フィールドで使うとき：場所が違えば『ここでは使えない。』、uev があれば（ukeep でなければ減らして）runEvent。戦闘中は uwhere があって場所が合わなければ使えない。kind=11 野営（tpct%回復、tmorn で朝へ＋addDay）。ユーザー案：特定マップのテント、鍵の挙動。
- v318: 道具の欄を ITEM_KF（効果の番号→出す欄）と itemColShow で絞る。kind・uwhere・uev を変えたら renderRec。カテゴリーは select（itemCats＋『＋新しいカテゴリー…』で prompt）。ユーザー案。
- v319: uwhere は ''/'lim'（前の 'maps'/'spot' もそのまま場所を決める扱い）。useOK＝umaps のマップならどこでも、または uspot の目印の前（両方空ならどこでも）。umaps の編集は選ぶ欄 data-umapadd と × data-umapdel。ユーザー案：マップが増えるので選ぶ欄に、決めたマップと決めた地点を同時に。
- v320: 道具 rstill（cut 型）・rbgm（新しい bgmsel 型）。野営は innShow({restStill,restBgm},#fade,fin) を宿と同じく使う（なければ効果音と1.1秒）。ユーザー報告：テントでスチルが出ない（もともと設定がなかった）。
- v321: gearInfo をページ式（特殊効果は2ページ目、全幅で1行ずつ）。←→/上下で切り替え、決定で次・最後で閉じる、取消で閉じる。ユーザー報告：効果が多いと行が重なる。
- v322: cellHTML の既定 input が値なしで 'undefined' を表示していた（esc(v)→esc(v??'')）。uspot に placeholder。
- v323: 条件 {gold:1,on,n}（値 '¥|1'/'¥|0'）。condOK は S.gold>=n。needN に gold。condOpts に optgroup「所持金」。ユーザー要望。
- v324: 会話パターン選び（talk時 variants.find）が条件の種類を手で列挙していて gold/tod/town が漏れていた → condVal(v.cond) が空でないかで判定。条件の種類を足すときは condOK/condVal/condParse/needN/condOpts の5か所だけでよくなった。
- v325: goldPick(el,max,onOk,onCancel,okL)（qtyPick の隣）。初期値は全額、桁 d を←→で選び↑↓で 10^d 増減、ボタンは桁数ぶん（最大4段）の±と全部・半分・決定。storage の goldAsk を差し替え。ユーザー要望（金額のリストが雑）。
  - 同 v325: storage の道具の個数も qtyPick（price=null で合計なし・右上 gpk 配置）。#sub.gpk は closeAll と menu render で外す。
- v326: スチル画像の入れ替え（data-strepl → 隠し #stillRepl、stillImgSrc(f) を追加と共用、古い asset は dropAsset、st.enemy を消す）。ユーザー要望。
- v327: atSpot(it) を useOK から切り出し。野営で目印の前なら rstill2/rbgm2（空なら rstill/rbgm）。目印の前ならマップ内でも目印側を優先。ユーザー要望。
- v328: イベント命令 cam {mode:'rel'|'npc'|'back',dx,dy,who,spd}。G.camT/G.camC/G.camV/G.camArr、drawField で px+ずれ を中心に（端のクランプは従来どおり）。camCmd は camArr まで待つ（最大6秒）。runEvent の finish で camReset(false)（滑らかに戻る）、warpTo で camReset(true)。EV_ONLY に cam（NPCの会話ページに入れてもイベントとして動く）。ユーザー要望：盗み聞きの演出。
- v329: NPC n.fixDir（#nFixDir）。talkTo の振り向き2か所を止める。明示の向き変え（move face）は効く。ユーザー要望：盗み聞き演出。
- v330: move p.keepDir（route のみ）。scriptTick で一歩ごとに元の向きへ戻す。ユーザー要望：凝視したまま後ずさり。
- v331: #nFixDir を #nBigRow（大きいNPCだけ見える）の外、向きの行の下へ。v329 の置き場所ミス。
- v332: 戦闘の曲 bbgm（NPC フィールド bbgm／event battle p.bbgm → cb.bgm）。''=自動（e.boss か一緒の敵に boss があればボス曲）、'battle'、'boss'、bgm id。以前は npc.noFlee でもボス曲だった → 外した（ユーザーのチンビラが逃げられない設定でボス曲になっていたのが原因）。
- v333: イベント命令 emo {who,k,img,sec,wait}。G.emo、emoShow、drawEmotes（drawField の屋根の前）。組み込みは EMO_BM の5x7ドット絵＋13x13のフキダシ枠（emoCanvas）、k='img' はスチル（stillImg、EMO_IM キャッシュ）。warpTo で消す。ユーザー要望：テイルズオブファンタジア風のフキダシ（仕組みだけ、絵は独自）。
- v334: NPC_TYPES.shrine（shrName/shrHeal/shrLim/shrSteps/shrVar/shrSave/shrWarp）。shrine(n,pages)：S.shr（訪れた像 'map:id'）、S.shrT（回復した時の cntOf().steps、once は true）。記録は record({type:'record',name,sys:{}},[],true)（id を付けると liveNpc が女神像に戻してしまうので付けない）（record に noInfo 引数を追加、経験値の案内を出さない）。移動は warpTo で像の1マス下・上向き。ユーザーと相談して決めた案（祈りの回数の変数・厳しめの回復制限・セーブ・像どうしの移動＝非常脱出）。
- v335: 女神像 shrGrp（数値、なし＝0）。移動の一覧は同じ番号の像だけ（行き先の像の番号は P.maps の元データ、今の像は liveNpc）。ユーザー要望。
- v336: n.one（#nBig の値 '1i'）。imgN(n)=bigN>1||n.one で「絵1枚で描く・アニメしない・歩かない・フキダシは絵の上」を判定。当たり・距離・通れるマスは1マス（bigN=1）のまま。ユーザー要望。
- v337: #sub.mtop（上の真ん中）。女神像のメニューと行き先一覧で付け、closeAll で外す。
- v338: warpTo の to.white で #fade を白い光に（終わったら background を戻す）。女神像の移動で使用。
- v339: fitSub0（名前の札がある時に #sub を上へ寄せる）が窓の max-height だけ縮めて .lst がはみ出していた → .lst の max-height を行単位で減らし、カーソル行が見えるようスクロール、mu/md も付け直す。ユーザー報告：メグミの店（顔絵あり）。
- v340: お店の画面。#screen.shopv（shop の buy/sell で付け、main/bye/backToField で外す）＋背景 #shopbg。一覧は #sub.shl（左の欄、fitList が行の高さで max-height）、shl 以外の #sub（はい/いいえ）と qtyw は真ん中。fitSub0 は shopv の時は何もしない。showDesc は shopv の時に説明を切らず、持っている数を足す。ユーザー要望：FF風の別画面・少し小さい文字。仲間ごとの装備の比べは「必要になったら」。
- v341: P.zoneOff[z]＝条件（condParse 形式）。afterStep のエンカウントで condOK なら出ない。UI は #zoneOpt に #zoneOffSel（condOpts、先頭を「なし（ずっと出る）」に）＋値 #zoneOffN。ユーザー要望：平和に戻った地域。
- v342: bagKinds が衣装（'o'）を数えない（P.outfitCount=true で数える）。全般に data-outfitcount。ユーザー要望：衣装が毎日増えて持ち物が埋まる。
- v343: P.player.items＝[[道具の番号,個数],…]（読み込み時に item/potions から作る。古い2つは残すが使わない）。始めるときに全部入れる。道具の削除・並べ替えの番号直し（pre==='i'）にも対応。UI は data-pit/pin/pidel/piadd。ユーザー要望。
- v344: craftMenu も #screen.shopv＋#sub.shl（render のたびに shl を付ける）。showD は innerHTML で 名前・説明・材料（○×・持っている数/必要数）・成功率、style.cssText='' で位置はCSSに任せる。close で shopv を外す。ユーザー報告：調合の説明欄が切れていた。
- 方針（2026-12-25 ユーザーと合意）：一覧が長くなる画面は、長期的にお店・調合と同じ専用画面（#screen.shopv＋#sub.shl＋右の #desc、せりふが無ければ nomsg）に寄せていく。候補：強化（鍛冶屋）、倉庫、交換所、道場、着せ替え。やり方は「使っていて窮屈と感じたところから一つずつ」。仲間ごとの装備の比べは必要になったら。
- v345: #stillFile に multiple。2枚以上なら prompt で名前の頭（初期値はファイル名から末尾の数字を除いたもの）→ 頭+連番。ファイル名で自然順に並べる。ユーザー要望：衣装ごとのスチルをまとめて入れたい。
- v346: NPC フィールド smithCut/smithCutS/smithCutZ（鍛冶屋の強化成功の say ページに cut）、teachCut/…（道場の learned）。差し替えは既存のカットイン処理が衣装で切り替える。ユーザー要望：衣装ごとの鍛冶屋・料理の伝習スチル。
- v347: #tilePick.spk（スチルのとき）で一覧を minmax(150px) の列・16:9 の大きな絵に。タイルの窓は今まで通り。
- v348: tpk 窓に tpkMode='item'（#tilePick.ipk）。isItemSel＝値が /^[iwaco]\d+$/ の選択肢10個以上・ほかは ''/gold/none/-1 だけの select を自動で置き換え（tpkEnhance）。タブは ipkCat（道具：カテゴリー／武器…）。ユーザー報告：渡す・受け取るの選択が長すぎる。
- v349: #screen.shopv の時 #bcut（full 以外）を top:27% に。専用画面ではメッセージが上の帯なので。
- v350: shrinkFit(el,start,min) 入りきるまで font-size を下げる（craftMenu の前に置いた）。調合の右の欄で .9〜.55em。
- v351: data-stmv（±1）で P.stills の中の同じカテゴリーの隣と入れ替え。id で参照しているので並べ替えは安全。ユーザー要望。
- v352: #stQ の横に data-stmv の ◀▶。
- v353: NPC 道順に小文字 u/d/l/r＝向きだけ（0.5秒）。道順の 1つ消す・全部消す に data-delok=1（消す確認の対象外）。ユーザー報告：ウェイトレスがテーブルを見る動き・確認文が物騒。
- v354: storage の dep/wd に shopv＋stor（#hud 3行なので #desc の下を33%に）。#hud は shopv で grid 2列に。showDesc は stor の時「預けている数」も。
- v355: NPC goods フィールドを「選んだ物の行（↑↓×）＋ data-goodadd の select（isItemSel で物を選ぶ窓になる）」に。古い data-good のチェックの処理も残してある。
- v356: showDesc の置き方を descPlace(el) に切り出し（maxHeight/fontSize を毎回消してから付け直す）。titleMenu も descPlace を使う。ユーザー報告：称号の説明が切れる。調合は専用画面なので別。
  - 同 v356: titleMenu も shopv＋nomsg＋shl（取消で外す）。
