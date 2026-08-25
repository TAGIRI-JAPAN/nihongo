#!/usr/bin/env python3
"""Build index.html — the whole site, in one self-contained file.

    python3 make_book.py && python3 make_pdfs.py && python3 make_site.py

The page carries book.json inline, so every unit can be read in the browser
with no network round-trip, and the download buttons point at the real
per-chapter / per-level / per-situation PDFs in pdf/.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

BOOK = json.load(open(os.path.join(ROOT, "book.json"), encoding="utf-8"))
DLP = os.path.join(ROOT, "downloads.json")
DL = json.load(open(DLP, encoding="utf-8")) if os.path.exists(DLP) else {
    "full": None, "levels": [], "chapters": [], "scenes": []}

N5 = sum(1 for u in BOOK["units"] if u["level"] == "N5")
N4 = sum(1 for u in BOOK["units"] if u["level"] == "N4")

CSS = r"""
*{box-sizing:border-box}
:root{
  --maroon:#7B1E3B; --maroon-d:#5C1430; --gold:#C8A24A;
  --fill:#7B1E3B; --fill-h:#5C1430; --onfill:#fff;
  --ink:#1B1416; --grey:#6C6068; --paper:#FBF8F4; --card:#fff;
  --line:#E7DFD8; --soft:#F4EEE8; --tint:#FBF4F5; --tint2:#FAF6EE;
  --shadow:0 1px 2px rgba(27,20,22,.05),0 8px 24px rgba(27,20,22,.06);
  --nav:72px;
}
:root:not([data-theme="light"]){ }
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --ink:#F2EAEC; --grey:#AEA0A6; --paper:#15100F; --card:#211A1D;
    --line:#3A2C33; --soft:#2A2027; --tint:#2A1B21; --tint2:#272019;
    --gold:#D9B764; --maroon:#D98BA4; --maroon-d:#C7738F;
  --fill:#8E2647; --fill-h:#A02D53; --onfill:#fff;
    --fill:#8E2647; --fill-h:#A02D53; --onfill:#fff;
    --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);
  }
}
[data-theme="dark"]{
  --ink:#F2EAEC; --grey:#AEA0A6; --paper:#15100F; --card:#211A1D;
  --line:#3A2C33; --soft:#2A2027; --tint:#2A1B21; --tint2:#272019;
  --gold:#D9B764; --maroon:#D98BA4; --maroon-d:#C7738F;
  --fill:#8E2647; --fill-h:#A02D53; --onfill:#fff;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);
}
html{-webkit-text-size-adjust:100%; scroll-behavior:smooth}
body{margin:0; background:var(--paper); color:var(--ink);
  font-family:"Noto Sans JP","Noto Sans Sinhala","Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,system-ui,sans-serif;
  font-size:16px; line-height:1.75; padding-bottom:var(--nav);
  line-break:strict; overscroll-behavior-y:none}
a{color:var(--maroon)}
.si{font-family:"Noto Sans Sinhala","Iskoola Pota",sans-serif}
.rom,.ro{font-family:"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:820px; margin:0 auto; padding:0 16px}
.wide{max-width:1040px}
h1,h2,h3{line-height:1.3; margin:0}
button{font:inherit; color:inherit; cursor:pointer}
img{max-width:100%}

/* ---------- top bar ---------- */
.top{position:sticky; top:0; z-index:40; background:color-mix(in srgb,var(--paper) 88%,transparent);
  backdrop-filter:blur(12px); border-bottom:1px solid var(--line)}
.top .inner{display:flex; align-items:center; gap:10px; height:56px}
.brand{display:flex; align-items:baseline; gap:8px; text-decoration:none; color:inherit; margin-right:auto; min-width:0}
.brand b{font:800 15px/1 "Helvetica Neue",Arial,sans-serif; letter-spacing:.04em; white-space:nowrap}
.brand span{font-size:11px; color:var(--grey); white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.iconbtn{width:38px; height:38px; border-radius:10px; border:1px solid var(--line);
  background:var(--card); display:grid; place-items:center; font-size:15px}
.iconbtn:hover{border-color:var(--maroon)}
.desknav{display:none; gap:4px}
.desknav a{padding:8px 14px; border-radius:999px; text-decoration:none; font-size:14px; font-weight:600; color:var(--grey)}
.desknav a.on{background:var(--fill); color:var(--onfill)}
@media(min-width:760px){ .desknav{display:flex} body{padding-bottom:24px} :root{--nav:0px} }

/* ---------- bottom nav (mobile) ---------- */
.tabs{position:fixed; left:0; right:0; bottom:0; z-index:50; display:flex;
  background:color-mix(in srgb,var(--paper) 94%,transparent); backdrop-filter:blur(12px);
  border-top:1px solid var(--line); padding-bottom:env(safe-area-inset-bottom)}
.tabs a{flex:1; text-align:center; padding:9px 4px 10px; text-decoration:none; color:var(--grey); font-size:11px; font-weight:600}
.tabs a i{display:block; font-size:19px; font-style:normal; line-height:1.2}
.tabs a.on{color:var(--maroon)}
@media(min-width:760px){ .tabs{display:none} }

/* ---------- hero ---------- */
.hero{background:linear-gradient(165deg,#7B1E3B,#4E1029); color:#fff; padding:34px 0 30px; text-align:center}
.hero .kick{font:700 10px/1 "Helvetica Neue",Arial,sans-serif; letter-spacing:.26em; color:var(--gold); text-transform:uppercase}
.hero h1{font:800 clamp(23px,6.6vw,38px)/1.1 "Helvetica Neue",Arial,sans-serif; letter-spacing:.02em; margin:12px 0 0}
.hero .rule{width:44px; height:3px; background:var(--gold); border-radius:2px; margin:14px auto}
.hero p{margin:3px 0; font-size:14px; color:#EFD9E1}
.stats{display:flex; justify-content:center; gap:8px; flex-wrap:wrap; margin-top:20px}
.stat{background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.2); border-radius:10px; padding:7px 13px; font-size:11.5px}
.stat b{display:block; font:800 17px/1.2 "Helvetica Neue",Arial,sans-serif}

/* ---------- generic ---------- */
section.blk{padding:26px 0 0}
h2.sec{font-size:18px; display:flex; align-items:baseline; gap:9px; margin-bottom:3px}
h2.sec em{font:700 10px/1 "Helvetica Neue",Arial,sans-serif; letter-spacing:.14em; color:var(--gold); font-style:normal; text-transform:uppercase}
.lead{color:var(--grey); font-size:13.5px; margin:0 0 16px}
.card{background:var(--card); border:1px solid var(--line); border-radius:14px; box-shadow:var(--shadow)}
.grid{display:grid; gap:12px}
@media(min-width:620px){ .grid.g2{grid-template-columns:1fr 1fr} .grid.g3{grid-template-columns:repeat(3,1fr)} }

/* big entry cards on home */
.entry{display:flex; gap:14px; align-items:center; padding:16px; text-decoration:none; color:inherit;
  background:var(--card); border:1px solid var(--line); border-radius:14px; box-shadow:var(--shadow);
  transition:transform .12s,border-color .12s}
.entry:hover{transform:translateY(-2px); border-color:var(--maroon)}
.entry .ic{width:44px; height:44px; flex:0 0 44px; border-radius:12px; background:var(--soft);
  display:grid; place-items:center; font-size:21px}
.entry b{display:block; font-size:15.5px}
.entry span{font-size:12.5px; color:var(--grey)}

/* ---------- filters ---------- */
.filters{position:sticky; top:56px; z-index:30; background:var(--paper); padding:12px 0 10px; border-bottom:1px solid var(--line)}
.frow{display:flex; gap:6px; flex-wrap:wrap; align-items:center}
.frow+.frow{margin-top:7px}
.flab{font:700 10px/1 "Helvetica Neue",Arial,sans-serif; letter-spacing:.1em; color:var(--grey); margin-right:2px}
.chip{border:1px solid var(--line); background:var(--card); border-radius:999px; padding:6px 12px; font-size:12.5px; line-height:1.4}
.chip[aria-pressed="true"]{background:var(--fill); color:var(--onfill); border-color:var(--fill)}
#q{flex:1; min-width:150px; border:1px solid var(--line); background:var(--card); color:var(--ink);
  border-radius:999px; padding:8px 14px; font-size:14px; font-family:inherit}
#count{font-size:12px; color:var(--grey)}

/* ---------- unit list ---------- */
.chap{margin:22px 0 8px; font:700 12.5px/1.4 inherit; color:var(--maroon);
  border-left:4px solid var(--gold); padding-left:9px}
.ulist{display:grid; gap:8px}
@media(min-width:620px){ .ulist{grid-template-columns:1fr 1fr} }
.u{display:flex; gap:11px; align-items:flex-start; background:var(--card); border:1px solid var(--line);
  border-radius:12px; padding:11px 12px; text-decoration:none; color:inherit;
  transition:border-color .12s,transform .12s}
.u:hover{border-color:var(--maroon); transform:translateY(-1px)}
.u .no{flex:0 0 32px; height:32px; border-radius:9px; background:var(--soft); color:var(--maroon);
  font:800 12.5px/32px "Helvetica Neue",Arial,sans-serif; text-align:center}
.u.done .no{background:var(--fill); color:var(--onfill)}
.u .t{min-width:0; flex:1}
.u .jp{display:block; font-weight:600; font-size:14.5px; word-break:break-word}
.u .rr{display:block; font:400 11px/1.5 "Helvetica Neue",Arial,sans-serif; color:var(--grey); overflow-wrap:anywhere}
.tagrow{margin-top:5px; display:flex; flex-wrap:wrap; gap:4px; align-items:center}
.lvl{font:800 9.5px/1 "Helvetica Neue",Arial,sans-serif; color:var(--maroon); border:1px solid var(--maroon); border-radius:4px; padding:3px 5px}
.jft{font:800 9.5px/1 "Helvetica Neue",Arial,sans-serif; color:#3A2A10; background:var(--gold); border-radius:4px; padding:3px 5px}
.tg{font-size:10px; color:var(--grey); background:var(--soft); border-radius:4px; padding:3px 6px}
.empty{color:var(--grey); font-size:14px; padding:26px 0; text-align:center}

/* ---------- unit reader ---------- */
.uhead{padding:18px 0 4px; display:flex; gap:13px; align-items:flex-start}
.uhead .no{flex:0 0 46px; height:46px; border-radius:12px; background:var(--fill); color:var(--onfill);
  font:800 17px/46px "Helvetica Neue",Arial,sans-serif; text-align:center}
.uhead h1{font-size:clamp(19px,5vw,26px)}
.uhead .rr{overflow-wrap:anywhere; font:600 12.5px/1.5 "Helvetica Neue",Arial,sans-serif; color:var(--maroon); margin-top:3px}
.toolbar{display:flex; gap:6px; flex-wrap:wrap; margin:14px 0 4px; padding:10px 0; border-top:1px solid var(--line); border-bottom:1px solid var(--line)}
.pagetag{display:inline-block; font:700 10.5px/1 "Helvetica Neue",Arial,sans-serif; color:#3A2A10;
  background:var(--gold); border-radius:5px; padding:5px 8px; margin:26px 0 0}
.plab{display:flex; align-items:center; gap:8px; margin:22px 0 8px}
.plab b{font-size:14px; color:var(--maroon); white-space:nowrap}
.plab em{font:600 9.5px/1 "Helvetica Neue",Arial,sans-serif; color:var(--grey); font-style:normal; letter-spacing:.06em}
.plab:after{content:""; flex:1; height:1px; background:var(--line)}
.basic{background:var(--tint); border:1px solid var(--line); border-radius:13px; padding:15px 16px}
.jp{font-size:17px; font-weight:600; line-height:1.9}
.basic .jp{font-size:21px; font-weight:700}
.ro{font-size:13px; font-weight:600; color:var(--maroon); margin-top:3px}
.en{font-size:13.5px; margin-top:5px}
.sn{font-size:14px; margin-top:2px}
.use{border-left:3px solid var(--gold); padding:2px 0 2px 13px; font-size:14px}
.use p{margin:0} .use p+p{margin-top:7px; color:var(--grey); font-size:13.5px}
.pat{background:var(--tint2); border:1px solid var(--line); border-radius:13px; padding:13px 14px}
.prow{display:flex; align-items:center; gap:8px; flex-wrap:wrap}
.prow+.prow{margin-top:9px}
.pc{background:var(--card); border:1.5px solid var(--maroon); border-radius:9px; padding:7px 11px; text-align:center}
.pc.hi{background:var(--fill); border-color:var(--fill)} .pc.hi .pj{color:var(--onfill)} .pc.hi .pr{color:#F3DDC6}
.pj{display:block; font-size:15px; font-weight:700; line-height:1.35}
.pr{display:block; font:600 10px/1.3 "Helvetica Neue",Arial,sans-serif; color:var(--maroon)}
.pblank{flex:1; min-width:60px; height:34px; border:1.5px dashed var(--gold); border-radius:9px}
.pplus{font:800 14px/1 Arial,sans-serif; color:var(--gold)}
.pto{font:800 16px/1 Arial,sans-serif; color:var(--maroon)}
.pnote{font-size:12.5px; font-weight:600; color:var(--maroon); margin-top:10px; line-height:1.7}
.ex{list-style:none; padding:0; margin:0}
.ex li{padding:13px 0; border-bottom:1px dotted var(--line); display:flex; gap:11px}
.ex li:last-child{border-bottom:none}
.dot{flex:0 0 24px; height:24px; border-radius:50%; background:var(--fill); color:var(--onfill);
  font:800 11px/24px "Helvetica Neue",Arial,sans-serif; text-align:center; margin-top:3px}
.dot.a{background:var(--gold); color:#3A2A10}
.ex .body{min-width:0; flex:1}
.ans{border:1px solid var(--line); border-radius:13px; padding:13px 14px; margin-top:14px; background:var(--card)}
.ans h3{font-size:13.5px; color:var(--maroon); margin-bottom:8px}
.ans .it+.it{margin-top:10px; border-top:1px dotted var(--line); padding-top:10px}
.unav{display:flex; gap:10px; margin:30px 0 10px}
.unav a{flex:1; text-decoration:none; color:inherit; background:var(--card); border:1px solid var(--line);
  border-radius:12px; padding:12px 13px; min-width:0}
.unav a:hover{border-color:var(--maroon)}
.unav span{display:block; font:700 10px/1 "Helvetica Neue",Arial,sans-serif; color:var(--grey); letter-spacing:.1em}
.unav b{display:block; font-size:13.5px; margin-top:5px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap}
.unav a.nx{text-align:right}

/* language toggles */
body.no-ruby rt{display:none}
body.no-ro .ro,body.no-ro .pr{display:none}
body.no-en .en{display:none}
body.no-si .sn,body.no-si .s.si{display:none}
rt{font-size:.52em; font-weight:400}

/* ---------- reference pages (kana charts, number tables …) ---------- */
.refpage{margin-top:6px}
.refpage .lab{display:flex; align-items:center; gap:8px; margin:22px 0 8px}
.refpage .lab span:first-child{font-size:14px; font-weight:700; color:var(--maroon); white-space:nowrap}
.refpage .lab .sub{font:600 9.5px/1 "Helvetica Neue",Arial,sans-serif; color:var(--grey); letter-spacing:.06em}
.refpage .lab:after{content:""; flex:1; height:1px; background:var(--line)}
.tscroll{overflow-x:auto; -webkit-overflow-scrolling:touch; margin:0 -16px; padding:0 16px}
.refpage table{border-collapse:collapse; min-width:100%}
.refpage th{background:var(--fill); color:var(--onfill); font-size:11px; font-weight:700; padding:7px 6px;
  text-align:center; border:1px solid var(--fill); white-space:nowrap}
.refpage td{border:1px solid var(--line); padding:7px 6px; text-align:center; font-size:14px;
  font-weight:600; vertical-align:middle; white-space:nowrap}
.refpage td.hd{background:var(--tint2); color:var(--maroon); font-size:12px}
.refpage td.l{text-align:left; white-space:normal}
.refpage td.hi{background:var(--tint)}
.refpage td small{display:block; font:600 9.5px/1.2 "Helvetica Neue",Arial,sans-serif; color:var(--maroon); margin-top:2px}
.refpage td em{font-style:normal; color:var(--grey)}
.refpage tr.grp td.hd{background:var(--fill); color:var(--onfill)}
.refpage .rnote{font-size:13px; line-height:1.7; margin-top:11px; border-left:3px solid var(--gold); padding-left:12px}
.refpage .rnote b{color:var(--maroon)}
.refpage table.ja,.refpage td.ja{white-space:normal}
.refpage .ex,.refpage table:not(.rt){min-width:0}
.refpage td.no{width:30px}
.refpage .dot{display:inline-block}
.refpage .j{font-size:15px; font-weight:600}
.refpage .r{font:600 11px/1.4 "Helvetica Neue",Arial,sans-serif; color:var(--maroon)}
.refpage .e{font-size:13px} .refpage .s{font-size:13.5px}
.refpage td.tr{text-align:left; white-space:normal}

/* ---------- downloads ---------- */
.dl{display:grid; gap:9px}
.dlrow{display:flex; align-items:center; gap:12px; background:var(--card); border:1px solid var(--line);
  border-radius:12px; padding:12px 13px}
.dlrow .t{flex:1; min-width:0}
.dlrow b{display:block; font-size:14.5px}
.dlrow span{font-size:11.5px; color:var(--grey)}
.dlbtn{flex:0 0 auto; background:var(--fill); color:var(--onfill); text-decoration:none; font-weight:700;
  font-size:13px; padding:9px 15px; border-radius:9px; white-space:nowrap}
.dlbtn:hover{background:var(--fill-h)}
.dlbig{display:block; background:linear-gradient(160deg,#7B1E3B,#5C1430); color:#fff; border-radius:16px;
  padding:20px; text-decoration:none; text-align:center; box-shadow:var(--shadow)}
.dlbig b{display:block; font-size:19px}
.dlbig span{font-size:12.5px; opacity:.85}
.note{font-size:12.5px; color:var(--grey); margin-top:12px; line-height:1.7}

footer{margin-top:44px; border-top:1px solid var(--line); padding:22px 0 34px; color:var(--grey); font-size:12.5px}
footer p{margin:4px 0}

@media print{
  .top,.tabs,.toolbar,.unav,.filters,footer,.hero{display:none!important}
  body{background:#fff; padding:0}
  .wrap{max-width:none; padding:0}
  .card,.basic,.pat,.ans{box-shadow:none}
}
"""

JS = r"""
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const plain=s=>String(s).replace(/<rt>.*?<\/rt>/g,'').replace(/<[^>]*>/g,'')
  .replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/\s+/g,' ').trim();
const byNo={}; BOOK.units.forEach(u=>byNo[u.no]=u);
const ORDER=BOOK.units.map(u=>u.no);

const store={
  get(k,d){try{const v=localStorage.getItem('gr:'+k);return v===null?d:JSON.parse(v)}catch(e){return d}},
  set(k,v){try{localStorage.setItem('gr:'+k,JSON.stringify(v))}catch(e){}}
};
let done=new Set(store.get('done',[]));
const saveDone=()=>store.set('done',[...done]);

/* ---- language + theme toggles ---- */
const FLAGS=['ruby','ro','en','si'];
function applyFlags(){
  FLAGS.forEach(f=>document.body.classList.toggle('no-'+f, store.get('show-'+f,true)===false));
}
function applyTheme(){
  const t=store.get('theme','auto');
  if(t==='auto') document.documentElement.removeAttribute('data-theme');
  else document.documentElement.setAttribute('data-theme',t);
  const I={auto:'<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 010 16z" fill="currentColor" stroke="none"/></svg>',
    light:'<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg>',
    dark:'<svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor"><path d="M20 14.5A8.5 8.5 0 019.5 4a8.5 8.5 0 1010.5 10.5z"/></svg>'};
  $('#themeBtn').innerHTML = I[t]||I.auto;
}

/* ---- rendering helpers ---- */
function badges(u){
  let h=`<span class="lvl">${u.level}</span>`;
  if(u.jft) h+=`<span class="jft">JFT</span>`;
  return h+u.scenes.map(s=>`<span class="tg">${esc(s)}</span>`).join('');
}
function quad(o,cls=''){
  return `<div class="${cls}"><div class="jp">${o.jp}</div>`+
   (o.ro?`<div class="ro">${esc(o.ro)}</div>`:'')+
   (o.en?`<div class="en">${esc(o.en)}</div>`:'')+
   (o.si?`<div class="sn si">${o.si}</div>`:'')+`</div>`;
}
function patRow(row){
  if(row.t==='arrow') return `<div class="prow" style="justify-content:center"><span class="pto">▼</span></div>`;
  if(row.t==='note') return `<div class="pnote">${row.html}</div>`;
  let out='',prev=null;
  row.cells.forEach(c=>{
    if(c.t==='to'){ out+='<span class="pto">→</span>'; prev='to'; return; }
    if(prev&&prev!=='to') out+='<span class="pplus">+</span>';
    out += c.t==='blank' ? '<span class="pblank"></span>'
      : `<span class="pc${c.hi?' hi':''}"><span class="pj">${c.jp}</span><span class="pr">${esc(c.ro)}</span></span>`;
    prev=c.t;
  });
  return `<div class="prow">${out}</div>`;
}
function renderPage(p){
  let h='';
  if(p.tag) h+=`<div class="pagetag">${esc(p.tag)}</div>`;
  if(p.kind==='ref'){
    if(p.intro) h+=`<div class="plab"><b>この ページは</b><em>ABOUT THIS PAGE</em></div>
      <div class="use"><p>${p.intro.jp}</p><p class="en">${p.intro.en}</p><p class="sn si">${p.intro.si}</p></div>`;
    h+=`<div class="refpage">${p.html}</div>`;
    return h;
  }
  if(p.basic) h+=`<div class="plab"><b>基本フレーズ</b><em>BASIC PHRASE</em></div>${quad(p.basic,'basic')}`;
  if(p.use) h+=`<div class="plab"><b>つかいかた</b><em>HOW TO USE</em></div>
    <div class="use"><p>${p.use.jp}</p><p class="en">${p.use.en}</p><p class="sn si">${p.use.si}</p></div>`;
  if(p.pattern&&p.pattern.length) h+=`<div class="plab"><b>基本パターン</b><em>PATTERN</em></div>
    <div class="pat">${p.pattern.map(patRow).join('')}</div>`;
  if(p.examples&&p.examples.length){
    h+=`<div class="plab"><b>言ってみよう！</b><em>LET'S SAY IT</em></div><ul class="ex">`;
    p.examples.forEach(e=>{
      if(e.q){
        h+=`<li><span class="dot">${e.n}</span><div class="body">${quad(e.q)}</div></li>`;
        h+=`<li><span class="dot a">A</span><div class="body">${quad(e.a)}</div></li>`;
      } else h+=`<li><span class="dot">${e.n}</span><div class="body">${quad(e)}</div></li>`;
    });
    h+='</ul>';
  }
  if(p.answers) h+=`<div class="ans"><h3>${esc(p.answers_label||'そのほかの 答え方')}</h3>`+
    p.answers.map(a=>`<div class="it">${quad(a)}</div>`).join('')+`</div>`;
  return h;
}

/* ---- views ---- */
function viewHome(){
  const last=store.get('last',null);
  const lu=last&&byNo[last]?byNo[last]:null;
  return `
  <div class="hero"><div class="wrap">
    <div class="kick">Japanese · English · Sinhala</div>
    <h1>TAKANE-SHIKI<br>GOLDEN RULES</h1>
    <div class="rule"></div>
    <p>スリランカで 日本語を まなぶ 人の ための 文型集</p>
    <p class="ro">A Japanese sentence-pattern book for learners in Sri Lanka</p>
    <p class="si">ශ්‍රී ලංකාවේ ජපන් භාෂාව ඉගෙන ගන්නා අයට</p>
    <div class="stats">
      <div class="stat"><b>${BOOK.total_units}</b>単元</div>
      <div class="stat"><b>${BOOK.total_pages}</b>ページ</div>
      <div class="stat"><b>N5·N4</b>JLPT</div>
      <div class="stat"><b>FREE</b>නොමිලේ</div>
    </div>
  </div></div>
  <div class="wrap">
    ${lu?`<section class="blk"><h2 class="sec">つづきから<em>continue</em></h2>
      <p class="lead">前に 見て いた ところです。</p>
      <a class="entry" href="#/u/${lu.no}"><span class="ic">▶</span>
        <span><b>${lu.no}　${esc(lu.title)}</b><span>${esc(lu.chapter)}</span></span></a></section>`:''}
    <section class="blk">
      <h2 class="sec">なにを しますか<em>start here</em></h2>
      <p class="lead">ブラウザで そのまま 読めます。紙が いる ときは PDFを おとして ください。</p>
      <div class="grid g3">
        <a class="entry" href="#/u/${ORDER[0]}"><span class="ic">📖</span>
          <span><b>01から はじめる</b><span>Start from unit 01</span></span></a>
        <a class="entry" href="#/units"><span class="ic">🔎</span>
          <span><b>単元を さがす</b><span>Browse all ${BOOK.total_units} units</span></span></a>
        <a class="entry" href="#/dl"><span class="ic">⤓</span>
          <span><b>PDFを ダウンロード</b><span>Whole book, or just one part</span></span></a>
      </div>
    </section>
    <section class="blk">
      <h2 class="sec">レベルで えらぶ<em>by level</em></h2>
      <div class="grid g2">
        <a class="entry" href="#/units?lv=N5"><span class="ic">N5</span>
          <span><b>N5 から はじめる</b><span>${N5}単元　はじめての 人</span></span></a>
        <a class="entry" href="#/units?lv=N4"><span class="ic">N4</span>
          <span><b>N4 に すすむ</b><span>${N4}単元　N5が おわった 人</span></span></a>
      </div>
    </section>
    <section class="blk">
      <h2 class="sec">場面で えらぶ<em>by situation</em></h2>
      <p class="lead">いる 場面の 単元だけを あつめて 見られます。</p>
      <div class="frow">${BOOK.scene_tags.map(t=>
        `<a class="chip" style="text-decoration:none" href="#/units?sc=${encodeURIComponent(t)}">${esc(t)}</a>`).join('')}</div>
    </section>
    ${footer()}
  </div>`;
}

function viewUnits(params){
  const lv=params.get('lv')||'all', sc=params.get('sc')||'all';
  return `<div class="wrap">
    <section class="blk" style="padding-top:18px">
      <h2 class="sec">単元の 一覧<em>all ${BOOK.total_units} units</em></h2>
      <p class="lead">上から 順番に すすむと、前の 単元の 上に つみ上がります。</p>
    </section>
    <div class="filters"><div class="wrap" style="padding:0">
      <div class="frow"><span class="flab">LEVEL</span>
        <button class="chip" data-lv="all" aria-pressed="${lv==='all'}">すべて</button>
        <button class="chip" data-lv="N5" aria-pressed="${lv==='N5'}">N5</button>
        <button class="chip" data-lv="N4" aria-pressed="${lv==='N4'}">N4</button>
        <input id="q" type="search" placeholder="さがす / search…">
      </div>
      <div class="frow"><span class="flab">場面</span>${BOOK.scene_tags.map(t=>
        `<button class="chip" data-sc="${esc(t)}" aria-pressed="${sc===t}">${esc(t)}</button>`).join('')}</div>
      <div class="frow"><span id="count"></span></div>
    </div></div>
    <div id="list"></div>
    <div class="empty" id="empty" style="display:none">見つかりませんでした。</div>
    ${footer()}
  </div>`;
}

function paintList(){
  const lv=state.lv, sc=state.sc, q=state.q.trim().toLowerCase();
  let n=0, chapter=null, h='';
  BOOK.units.forEach(u=>{
    if(lv!=='all'&&u.level!==lv) return;
    if(sc!=='all'&&!u.scenes.includes(sc)) return;
    const hay=u._hay||(u._hay=(u.no+' '+u.title+' '+u.chapter+' '+u.scenes.join(' ')+' '+
      u.pages.map(p=>p.title_jp+' '+plain(p.title_ro||'')).join(' ')).toLowerCase());
    if(q&&!hay.includes(q)) return;
    if(u.chapter!==chapter){ if(chapter!==null) h+='</div>'; chapter=u.chapter;
      h+=`<div class="chap">${esc(chapter)}</div><div class="ulist">`; }
    n++;
    h+=`<a class="u${done.has(u.no)?' done':''}" href="#/u/${u.no}">
      <span class="no">${u.no}</span><span class="t">
      <span class="jp">${esc(u.title)}</span>
      <span class="rr">${plain(u.pages[0].title_ro||'').split('|')[0].trim()}</span>
      <span class="tagrow">${badges(u)}</span></span></a>`;
  });
  if(chapter!==null) h+='</div>';
  $('#list').innerHTML=h;
  $('#count').textContent=`${n} / ${BOOK.total_units} 単元　（おぼえた ${done.size}）`;
  $('#empty').style.display=n?'none':'';
}

function viewUnit(no){
  const u=byNo[no]; if(!u) return `<div class="wrap"><p class="empty">その 単元は ありません。</p></div>`;
  store.set('last',no);
  const i=ORDER.indexOf(no), prev=ORDER[i-1], next=ORDER[i+1];
  const t0=plain(u.pages[0].title_ro||'').split('|').map(s=>s.trim()).filter(Boolean);
  return `<div class="wrap">
    <div class="uhead"><span class="no">${u.no}</span><div>
      <h1>${esc(u.title)}</h1>
      <div class="rr">${esc(t0.join('  |  '))}</div>
      <div class="tagrow" style="margin-top:7px">${badges(u)}</div>
    </div></div>
    <div class="toolbar">
      ${FLAGS.map(f=>`<button class="chip" data-flag="${f}" aria-pressed="${store.get('show-'+f,true)}">${
        {ruby:'ふりがな',ro:'ローマ字',en:'English',si:'සිංහල'}[f]}</button>`).join('')}
      <button class="chip" id="doneBtn" aria-pressed="${done.has(no)}">${done.has(no)?'✓ おぼえた':'おぼえた'}</button>
      <button class="chip" onclick="window.print()">印刷</button>
    </div>
    ${u.pages.map(renderPage).join('')}
    <div class="unav">
      ${prev?`<a href="#/u/${prev}"><span>← まえ</span><b>${prev}　${esc(byNo[prev].title)}</b></a>`:'<span style="flex:1"></span>'}
      ${next?`<a class="nx" href="#/u/${next}"><span>つぎ →</span><b>${next}　${esc(byNo[next].title)}</b></a>`:'<span style="flex:1"></span>'}
    </div>
    ${footer()}
  </div>`;
}

function dlRows(list){
  return list.map(d=>`<div class="dlrow"><div class="t"><b>${esc(d.label)}</b>
    <span>${esc(d.sub)}　·　${d.pages}ページ　·　${d.mb} MB</span></div>
    <a class="dlbtn" href="${d.file}" download>PDF</a></div>`).join('');
}
function viewDl(){
  if(!DL.full) return `<div class="wrap"><p class="empty">PDFが まだ ありません。</p></div>`;
  return `<div class="wrap">
    <section class="blk" style="padding-top:18px">
      <h2 class="sec">ダウンロード<em>download</em></h2>
      <p class="lead">ぜんぶでも、いる ところだけでも おとせます。A4で 印刷して つかえます。</p>
      <a class="dlbig" href="${DL.full.file}" download>
        <b>ぜんぶ ダウンロード</b>
        <span>${DL.full.pages}ページ · ${DL.full.mb} MB · 全${DL.full.units}単元</span></a>
      <p class="note">※ 通信が おそい ときは、下の <b>章べつ</b>や <b>レベルべつ</b>の ほうが 早いです。</p>
    </section>
    <section class="blk"><h2 class="sec">レベルべつ<em>by level</em></h2><div class="dl">${dlRows(DL.levels)}</div></section>
    <section class="blk"><h2 class="sec">章べつ<em>by chapter</em></h2>
      <p class="lead">今 やって いる ところだけ おとして、印刷して ください。</p>
      <div class="dl">${dlRows(DL.chapters)}</div></section>
    <section class="blk"><h2 class="sec">場面べつ<em>by situation</em></h2>
      <p class="lead">面接の 前、病院に 行く 前など、その 場面の 単元だけを あつめた PDFです。</p>
      <div class="dl">${dlRows(DL.scenes)}</div></section>
    ${footer()}
  </div>`;
}

function footer(){
  return `<footer>
    <p><b>ライセンス</b>　教材の内容 … CC BY-NC-ND 4.0（ダウンロード・印刷・配布・授業での使用は 自由。
      出典を 書いて ください。販売と 改変版の 配布は できません）／ ソースコード … MIT</p>
    <p><a id="ghlink" href="https://github.com/TAGIRI-JAPAN">GitHub</a> ·
       <a href="units.json">units.json</a> · <a href="CONTENTS.md">目次</a></p>
    <p>© 2026 TAGIRI JAPAN</p></footer>`;
}

/* ---- router ---- */
const state={lv:'all',sc:'all',q:''};
function route(){
  const raw=location.hash.replace(/^#/,'')||'/';
  const [path,qs]=raw.split('?');
  const params=new URLSearchParams(qs||'');
  const app=$('#app');
  let tab='/';
  if(path.startsWith('/u/')){ app.innerHTML=viewUnit(path.slice(3)); tab='/units'; }
  else if(path.startsWith('/units')){
    state.lv=params.get('lv')||'all'; state.sc=params.get('sc')||'all'; state.q='';
    app.innerHTML=viewUnits(params); paintList(); tab='/units';
  }
  else if(path.startsWith('/dl')){ app.innerHTML=viewDl(); tab='/dl'; }
  else { app.innerHTML=viewHome(); tab='/'; }
  $$('[data-tab]').forEach(a=>a.classList.toggle('on',a.dataset.tab===tab));
  $$('.refpage table').forEach(t=>{
    if(t.parentElement.classList.contains('tscroll')) return;
    const d=document.createElement('div'); d.className='tscroll';
    t.parentNode.insertBefore(d,t); d.appendChild(t);
  });
  window.scrollTo(0,0);
  wire();
}
function wire(){
  $$('[data-lv]').forEach(b=>b.onclick=()=>{state.lv=b.dataset.lv;
    $$('[data-lv]').forEach(x=>x.setAttribute('aria-pressed',x===b)); paintList();});
  $$('[data-sc]').forEach(b=>b.onclick=()=>{
    state.sc = state.sc===b.dataset.sc ? 'all' : b.dataset.sc;
    $$('[data-sc]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.sc===state.sc)); paintList();});
  const q=$('#q'); if(q) q.oninput=()=>{state.q=q.value; paintList();};
  $$('[data-flag]').forEach(b=>b.onclick=()=>{
    const f=b.dataset.flag, v=!(store.get('show-'+f,true));
    store.set('show-'+f,v); b.setAttribute('aria-pressed',v); applyFlags();});
  const d=$('#doneBtn');
  if(d) d.onclick=()=>{const no=location.hash.split('/')[2];
    if(done.has(no)){done.delete(no); d.textContent='おぼえた'; d.setAttribute('aria-pressed',false);}
    else{done.add(no); d.textContent='✓ おぼえた'; d.setAttribute('aria-pressed',true);}
    saveDone();};
}
(function(){
  const a=$('#ghlink'); if(!a) return;
  const m=location.hostname.match(/^([^.]+)\.github\.io$/);
  if(!m) return;
  const seg=location.pathname.split('/').filter(Boolean)[0];
  a.href='https://github.com/'+m[1]+(seg&&!/\.html?$/i.test(seg)?'/'+seg:'/'+m[1]+'.github.io');
})();
$('#themeBtn').onclick=()=>{const o=['auto','light','dark'];
  store.set('theme',o[(o.indexOf(store.get('theme','auto'))+1)%3]); applyTheme();};
window.addEventListener('hashchange',route);
applyTheme(); applyFlags(); route();
"""


def build():
    html = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>TAKANE-SHIKI GOLDEN RULES — 日本語 × English × සිංහල</title>
<meta name="description" content="スリランカの学習者のための日本語文型集。JLPT N5・N4、全{BOOK['total_units']}単元。ブラウザで学べて、PDFは章ごと・レベルごとに無料でダウンロードできます。">
<meta name="theme-color" content="#7B1E3B">
<meta property="og:title" content="TAKANE-SHIKI GOLDEN RULES">
<meta property="og:description" content="日本語 × English × සිංහල ・ N5/N4 全{BOOK['total_units']}単元 ・ 無料">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;800&family=Noto+Sans+Sinhala:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header class="top"><div class="wrap wide inner">
  <a class="brand" href="#/"><b>GOLDEN RULES</b><span>日本語 × English × සිංහල</span></a>
  <nav class="desknav">
    <a data-tab="/" href="#/">ホーム</a>
    <a data-tab="/units" href="#/units">単元</a>
    <a data-tab="/dl" href="#/dl">ダウンロード</a>
  </nav>
  <button class="iconbtn" id="themeBtn" title="light / dark" aria-label="theme"></button>
</div></header>

<main id="app"></main>

<nav class="tabs">
  <a data-tab="/" href="#/"><i>⌂</i>ホーム</a>
  <a data-tab="/units" href="#/units"><i>☰</i>単元</a>
  <a data-tab="/dl" href="#/dl"><i>⤓</i>DL</a>
</nav>

<script>
const BOOK={json.dumps(BOOK, ensure_ascii=False, separators=(',', ':'))};
const DL={json.dumps(DL, ensure_ascii=False, separators=(',', ':'))};
const N5={N5}, N4={N4};
{JS}
</script>
</body>
</html>"""
    path = os.path.join(ROOT, "index.html")
    open(path, "w", encoding="utf-8").write(html)
    print(f"index.html: {len(html)//1024} KB  "
          f"({BOOK['total_units']} units, {BOOK['total_pages']} pages, "
          f"{len(DL['chapters'])} chapter PDFs)")


if __name__ == "__main__":
    build()
