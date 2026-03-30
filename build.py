#!/usr/bin/env python3
"""
Build index.html — bilingual CSA side-by-side viewer.
Reads csa-fr.json + csa-fr_EN.json and produces a self-contained index.html.
"""

import json

with open('csa-fr.json',    encoding='utf-8') as f: FR = json.load(f)
with open('csa-fr_EN.json', encoding='utf-8') as f: EN = json.load(f)

fr_json = json.dumps(FR, ensure_ascii=False, separators=(',', ':'))
en_json = json.dumps(EN, ensure_ascii=False, separators=(',', ':'))
print(f"FR: {len(fr_json)//1024} KB   EN: {len(en_json)//1024} KB")

# ── HTML ─────────────────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Code des sociétés et des associations</title>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --nav-w:270px;
  --top-h:48px;
  --accent:#1a56a0;
  --accent-lt:#e8f0fb;
  --bg:#fafaf8;
  --bg-nav:#f4f3f0;
  --border:#ddd8d0;
  --text:#1a1a18;
  --dim:#5c5c54;
  --fr-bg:#f0f4fb;
  --en-bg:#f8f8f5;
  --serif:Georgia,'Times New Roman',serif;
  --sans:system-ui,-apple-system,sans-serif;
}
html,body{height:100%;overflow:hidden;background:var(--bg);color:var(--text)}
body{display:flex;flex-direction:column;font-family:var(--serif);font-size:15px;line-height:1.7}

/* ── Topbar ── */
#topbar{
  position:sticky;top:0;z-index:100;
  height:var(--top-h);min-height:var(--top-h);
  display:flex;align-items:center;gap:10px;padding:0 14px;
  background:var(--accent);color:#fff;
  box-shadow:0 2px 6px rgba(0,0,0,.25);
}
#menu-btn{
  display:none;background:none;border:none;color:#fff;
  font-size:1.3rem;cursor:pointer;padding:4px 8px;border-radius:4px;line-height:1;
}
#menu-btn:hover{background:rgba(255,255,255,.18)}
#topbar-title{
  font-family:var(--sans);font-size:.82rem;font-weight:600;
  letter-spacing:.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1;
}
#breadcrumb{
  font-family:var(--sans);font-size:.75rem;opacity:.75;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex-shrink:0;max-width:40%;
}

/* ── Shell ── */
#app{display:flex;flex:1;overflow:hidden}

/* ── Sidebar ── */
#sidebar{
  width:var(--nav-w);min-width:var(--nav-w);
  background:var(--bg-nav);border-right:1px solid var(--border);
  overflow-y:auto;overflow-x:hidden;display:flex;flex-direction:column;
}
.nav-section-label{
  padding:10px 14px 6px;
  font-family:var(--sans);font-size:.68rem;font-weight:700;
  letter-spacing:.09em;text-transform:uppercase;color:var(--dim);
  border-bottom:1px solid var(--border);
}

/* Part toggle button */
.nav-part-btn{
  width:100%;text-align:left;border:none;background:none;
  display:flex;align-items:flex-start;gap:6px;
  padding:8px 14px 7px;cursor:pointer;font-family:var(--sans);
  border-bottom:1px solid var(--border);
}
.nav-part-btn:hover{background:rgba(0,0,0,.04)}
.nav-arrow{margin-top:3px;font-size:.65rem;color:var(--dim);transition:transform .2s;flex-shrink:0}
.nav-part-btn.open .nav-arrow{transform:rotate(90deg)}
.nav-bilabel{flex:1;min-width:0}
.nav-bilabel .l1{font-size:.8rem;font-weight:600;color:var(--text);line-height:1.3}
.nav-bilabel .l2{font-size:.71rem;color:var(--dim);line-height:1.3}

/* Book buttons */
.nav-books{display:none;padding:3px 0}
.nav-books.open{display:block}
.nav-book-btn{
  width:100%;text-align:left;border:none;background:none;
  padding:5px 12px 5px 26px;cursor:pointer;font-family:var(--sans);
  border-left:3px solid transparent;
}
.nav-book-btn:hover{background:var(--accent-lt)}
.nav-book-btn.active{border-left-color:var(--accent);background:var(--accent-lt)}
.nav-book-btn .l1{font-size:.78rem;font-weight:500;color:var(--text);line-height:1.3}
.nav-book-btn .l2{font-size:.7rem;color:var(--dim);line-height:1.3}

/* Sub-nav (titres / chapitres / sections inside active book) */
.book-sub-nav{border-top:1px solid var(--border)}
.book-sub-nav:not(:empty){background:#eaeff8}
.sn-item{
  width:100%;text-align:left;border:none;background:none;
  display:flex;align-items:flex-start;gap:4px;
  cursor:pointer;font-family:var(--sans);line-height:1.35;
  border-left:3px solid transparent;
}
.sn-item:hover{background:var(--accent-lt);border-left-color:var(--accent)}
.sn-item .sn-arrow{flex-shrink:0;font-size:.6rem;color:var(--dim);transition:transform .18s;margin-top:4px}
.sn-item.open .sn-arrow{transform:rotate(90deg)}
.sn-item .sn-lbl{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

.sn-titre    {padding:5px 10px 5px 26px;font-size:.77rem;font-weight:600;color:var(--text)}
.sn-chapitre,.sn-chapter{padding:4px 10px 4px 38px;font-size:.73rem;color:var(--text)}
.sn-section  {padding:3px 10px 3px 50px;font-size:.7rem;color:var(--dim);font-style:italic}
.sn-sous_section,.sn-_subsection{padding:3px 10px 3px 60px;font-size:.68rem;color:var(--dim);font-style:italic}

.sn-children{display:none}
.sn-children.open{display:block}

/* ── Content area ── */
#content{flex:1;display:flex;flex-direction:column;overflow:hidden;min-width:0}

/* Sticky column headers */
.col-headers{
  display:flex;flex-shrink:0;
  position:sticky;top:0;z-index:40;
  background:var(--bg);border-bottom:2px solid var(--accent);
}
.ch-fr,.ch-en{
  flex:1;padding:7px 20px;
  font-family:var(--sans);font-size:.72rem;font-weight:700;
  letter-spacing:.08em;text-transform:uppercase;
}
.ch-fr{color:var(--accent);border-right:1px solid var(--border);background:var(--fr-bg)}
.ch-en{color:var(--dim)}

/* Single scrolling content frame */
#content-scroll{flex:1;overflow-y:auto;overflow-x:hidden}
#content-inner{min-height:100%}

/* Welcome / empty state */
.welcome{
  padding:48px 32px;font-family:var(--sans);color:var(--dim);
  font-size:.95rem;line-height:1.65;
}
.welcome strong{display:block;font-size:1.05rem;margin-bottom:6px;color:var(--text)}

/* Book header (top of content when book is loaded) */
.book-header{
  display:flex;border-bottom:2px solid var(--accent);
  background:var(--bg);
}
.bh-fr,.bh-en{
  flex:1;padding:16px 20px;
  font-family:var(--sans);
}
.bh-fr{background:var(--fr-bg);border-right:1px solid var(--border)}
.bh-num{
  display:block;font-size:.69rem;font-weight:700;letter-spacing:.09em;
  text-transform:uppercase;color:var(--accent);margin-bottom:3px;
}
.bh-title{font-size:1.1rem;font-weight:700;color:var(--text);line-height:1.3}

/* Section heading rows (titre/chapitre/section) */
.row-heading{
  display:flex;border-bottom:1px solid var(--border);
  scroll-margin-top:4px;
}
.rh-fr,.rh-en{
  flex:1;padding:10px 20px;
  font-family:var(--sans);line-height:1.35;
}
.rh-fr{border-right:1px solid var(--border);background:var(--fr-bg)}
.rh-en{background:var(--en-bg)}
.rh-num{color:var(--dim);margin-right:.25em;font-size:.85em}

.level-titre    .rh-fr,.level-titre    .rh-en{
  font-size:.88rem;font-weight:700;text-transform:uppercase;
  letter-spacing:.04em;padding:12px 20px;
  background:rgba(26,86,160,.07);
}
.level-titre .rh-fr{background:rgba(26,86,160,.1)}
.level-chapitre .rh-fr,.level-chapitre .rh-en,
.level-chapter  .rh-fr,.level-chapter  .rh-en{
  font-size:.84rem;font-weight:600;padding:9px 20px;
}
.level-section .rh-fr,.level-section .rh-en{
  font-size:.81rem;font-style:italic;padding:8px 20px;
}
.level-sous_section .rh-fr,.level-sous_section .rh-en,
.level-_subsection  .rh-fr,.level-_subsection  .rh-en{
  font-size:.79rem;font-style:italic;color:var(--dim);padding:7px 20px;
}

/* Article rows */
.row-article{
  display:flex;border-bottom:1px solid #e5e1d8;
  scroll-margin-top:4px;
}
.col-fr,.col-en{flex:1;padding:14px 20px}
.col-fr{border-right:1px solid var(--border);background:var(--fr-bg)}
.col-en{background:var(--en-bg)}

.art-label{
  font-family:var(--sans);font-size:.69rem;font-weight:700;
  letter-spacing:.06em;text-transform:uppercase;
  color:var(--accent);margin-bottom:6px;
  display:flex;align-items:baseline;gap:6px;
}
.art-link{
  opacity:0;color:var(--accent);text-decoration:none;
  font-size:.9em;font-weight:400;letter-spacing:0;
  transition:opacity .15s;
}
.art-label:hover .art-link{opacity:.45}
.art-link:hover{opacity:1!important}

/* Article body text with § indentation */
.art-body{
  padding-left:1.6em;  /* indent all text */
}
.art-body p{margin:0 0 .3em}
.art-body p:last-child{margin-bottom:0}

/* § paragraph: first line pops out to the left */
.art-body p.p-sec{
  text-indent:-1.6em;
  margin-top:.55em;
}
.art-body p.p-sec:first-child{margin-top:0}
.art-body p.p-sec strong{font-weight:700}

/* List items: hanging indent within the indented block */
.art-body p.p-list{
  padding-left:1.2em;
  text-indent:-1.2em;
  margin:.1em 0;
}

/* ── Overlay (mobile sidebar backdrop) ── */
#nav-overlay{
  display:none;position:fixed;inset:0;z-index:150;background:rgba(0,0,0,.35)
}

/* ── Responsive ── */
@media(max-width:849px){
  #menu-btn{display:block}
  #sidebar{
    position:fixed;top:var(--top-h);left:calc(-1 * var(--nav-w));
    height:calc(100vh - var(--top-h));z-index:200;
    transition:left .25s ease;
  }
  #sidebar.open{left:0;box-shadow:4px 0 20px rgba(0,0,0,.2)}
  #nav-overlay.open{display:block}
  .col-headers{display:none}  /* hidden on mobile, each col has its own label */
  .row-heading,.row-article,.book-header{flex-direction:column}
  .bh-en{border-top:1px solid var(--border)}
  .rh-fr,.rh-en,.col-fr,.col-en{border-right:none}
  .col-fr{border-bottom:2px solid var(--border)}
  /* Language label injected on mobile cols */
  .col-fr::before{
    content:'FR';display:block;
    font-family:var(--sans);font-size:.65rem;font-weight:700;
    letter-spacing:.1em;color:var(--accent);margin-bottom:4px;
  }
  .col-en::before{
    content:'EN';display:block;
    font-family:var(--sans);font-size:.65rem;font-weight:700;
    letter-spacing:.1em;color:var(--dim);margin-bottom:4px;
  }
}
</style>
</head>
<body>

<header id="topbar">
  <button id="menu-btn" aria-label="Menu">&#9776;</button>
  <span id="topbar-title">Code des soci&#233;t&#233;s et des associations</span>
  <span id="breadcrumb"></span>
</header>

<div id="app">
  <nav id="sidebar" aria-label="Navigation">
    <div class="nav-section-label">Navigation</div>
    <div id="nav-tree"></div>
  </nav>

  <div id="content">
    <div class="col-headers" id="col-headers">
      <div class="ch-fr">Fran&#231;ais</div>
      <div class="ch-en">English</div>
    </div>
    <div id="content-scroll">
      <div id="content-inner">
        <div class="welcome">
          <strong>Code des soci&#233;t&#233;s et des associations</strong>
          S&#233;lectionnez un livre dans la navigation pour commencer.
        </div>
      </div>
    </div>
  </div>
</div>

<div id="nav-overlay"></div>

<script>
const CSA_FR = """ + fr_json + r""";
const CSA_EN = """ + en_json + r""";

// ── Utilities ──────────────────────────────────────────────────────────────

function esc(s){ return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;') }

function nodeType(n){ return (n.type||'').toLowerCase().replace(/\s+/g,'_').replace(/^_+/,'_') }

function levelClass(n){ return 'level-'+nodeType(n) }

/** Parse article text into HTML, grouping continuation lines into § paragraphs */
function renderText(text){
  if(!text) return '';
  const lines = text.split('\n').map(l=>l.trim()).filter(Boolean);
  let html='', buf=null, bufCls='';

  function flush(){
    if(buf===null) return;
    html+=`<p class="${bufCls}">${buf}</p>`;
    buf=null; bufCls='';
  }

  for(const line of lines){
    if(/^§/.test(line)){
      flush();
      // Bold the "§ N." marker
      const marked = esc(line).replace(/^(§\s*\d+\w*\.?)(\s*)/, '<strong>$1</strong>$2');
      buf=marked; bufCls='p-sec';
    } else if(/^[-–—]/.test(line) || /^\d+[°)]/.test(line) || /^[a-z]\)/.test(line)){
      // List item — own paragraph, not merged
      flush();
      html+=`<p class="p-list">${esc(line)}</p>`;
    } else {
      // Continuation: merge into current paragraph
      if(buf!==null){
        buf += '<br>'+esc(line);
      } else {
        buf=esc(line); bufCls='';
      }
    }
  }
  flush();
  return html;
}

// ── Paired tree ────────────────────────────────────────────────────────────

function buildPairedTree(frCh, enCh){
  const out=[];
  const len=Math.min(frCh.length, enCh.length);
  for(let i=0;i<len;i++){
    const fr=frCh[i], en=enCh[i];
    const books=[];
    const fb=fr.children||[], eb=en.children||[];
    const blen=Math.min(fb.length,eb.length);
    for(let j=0;j<blen;j++) books.push({fr:fb[j],en:eb[j]});
    out.push({fr,en,books});
  }
  return out;
}

const TREE = buildPairedTree(CSA_FR.children, CSA_EN.children);

// ── Render navigation ──────────────────────────────────────────────────────

let activeBook=null; // [partIdx, bookIdx]

function renderNav(){
  const tree=document.getElementById('nav-tree');
  let html='';
  TREE.forEach((part,pi)=>{
    html+=`<div class="nav-part" id="part-${pi}">
      <button class="nav-part-btn open" onclick="togglePart(${pi})" aria-expanded="true">
        <span class="nav-arrow">&#9654;</span>
        <span class="nav-bilabel">
          <span class="l1">${part.fr.number ? esc(part.fr.number)+'. ' : ''}${esc(part.fr.title)}</span>
          <span class="l2">${esc(part.en.title)}</span>
        </span>
      </button>
      <div class="nav-books open" id="books-${pi}">`;
    part.books.forEach((book,bi)=>{
      // Each book gets a wrapper so sub-nav slots in directly below it
      html+=`<div class="nav-book-item">
        <button class="nav-book-btn" id="nav-book-${pi}-${bi}" onclick="selectBook(${pi},${bi})">
          <div class="l1">${book.fr.number ? esc(book.fr.number)+'. ' : ''}${esc(book.fr.title)}</div>
          <div class="l2">${esc(book.en.title)}</div>
        </button>
        <div class="book-sub-nav" id="sub-nav-${pi}-${bi}"></div>
      </div>`;
    });
    html+=`</div></div>`;
  });
  tree.innerHTML=html;
}

function togglePart(pi){
  const btn=document.querySelector(`#part-${pi} .nav-part-btn`);
  const books=document.getElementById(`books-${pi}`);
  const open=books.classList.toggle('open');
  btn.classList.toggle('open',open);
  btn.setAttribute('aria-expanded',open);
}

// ── Sub-nav (book-level headings) ──────────────────────────────────────────

/** Collect heading nodes (non-article) from a book into a flat tree for nav */
function collectHeadings(frNode, enNode){
  const items=[];
  const fc=frNode.children||[], ec=enNode.children||[];
  const len=Math.min(fc.length,ec.length);
  for(let i=0;i<len;i++){
    const fr=fc[i], en=ec[i];
    if(nodeType(fr)==='article') continue;
    const children=collectHeadings(fr,en);
    items.push({fr,en,children});
  }
  return items;
}

function buildSubNavHTML(items, depth){
  if(!items.length) return '';
  let html='';
  items.forEach((item,idx)=>{
    const nt=nodeType(item.fr);
    const hasChildren=item.children.length>0;
    const nodeId=`sn-${item.fr.id||nt+'-'+idx}`;
    const secId=`sec-${esc(item.fr.id||'')}`;
    const arrow=hasChildren ? `<span class="sn-arrow">&#9654;</span>` : `<span class="sn-arrow" style="visibility:hidden">&#9654;</span>`;
    const label=`${item.fr.number ? esc(item.fr.number)+'. ' : ''}${esc(item.fr.title)}`;
    const clickHandler=hasChildren
      ? `toggleSubNav('${nodeId}',this)`
      : `scrollToSec('${secId}')`;
    html+=`<div>
      <button class="sn-item sn-${nt}" onclick="${clickHandler}" id="btn-${nodeId}">
        ${arrow}<span class="sn-lbl" title="${esc(item.fr.title)}">${label}</span>
      </button>`;
    if(hasChildren){
      html+=`<div class="sn-children" id="${nodeId}">${buildSubNavHTML(item.children,depth+1)}</div>`;
    }
    html+=`</div>`;
  });
  return html;
}

function toggleSubNav(nodeId, btn){
  const el=document.getElementById(nodeId);
  if(!el) return;
  const open=el.classList.toggle('open');
  btn.classList.toggle('open',open);
}

function scrollToSec(secId){
  const el=document.getElementById(secId);
  if(el) el.scrollIntoView({behavior:'smooth',block:'start'});
  if(window.innerWidth<850) closeSidebar();
}

function renderSubNav(frBook, enBook, pi, bi){
  // Clear every book's sub-nav (activeBook is already updated to new book by this point)
  document.querySelectorAll('.book-sub-nav').forEach(el=>{ el.innerHTML=''; });
  const container=document.getElementById(`sub-nav-${pi}-${bi}`);
  if(!container) return;
  const items=collectHeadings(frBook,enBook);
  container.innerHTML=items.length ? buildSubNavHTML(items,0) : '';
}

// ── Content rendering ──────────────────────────────────────────────────────

/** Walk paired FR/EN tree and emit content rows */
function renderBookContent(frBook, enBook){
  const inner=document.getElementById('content-inner');

  // Book header
  const frNum=esc(frBook.number||''), enNum=esc(enBook.number||'');
  let html=`<div class="book-header">
    <div class="bh-fr">
      <span class="bh-num">Livre ${frNum}</span>
      <span class="bh-title">${esc(frBook.title)}</span>
    </div>
    <div class="bh-en">
      <span class="bh-num">Book ${enNum}</span>
      <span class="bh-title">${esc(enBook.title)}</span>
    </div>
  </div>`;

  // Collect all items in reading order
  const items=[];
  collectItems(frBook, enBook, items);

  for(const item of items){
    if(item.type==='heading'){
      const fr=item.fr, en=item.en;
      const lc=levelClass(fr);
      const secId=`sec-${esc(fr.id||'')}`;
      html+=`<div class="row-heading ${lc}" id="${secId}">
        <div class="rh-fr"><span class="rh-num">${esc(fr.number)}.</span>${esc(fr.title)}</div>
        <div class="rh-en"><span class="rh-num">${esc(en.number)}.</span>${esc(en.title)}</div>
      </div>`;
    } else {
      const fr=item.fr, en=item.en;
      const artId=esc(fr.id||'');
      const htmlId='art-'+(fr.id||'').replace(':','-').replace(/\//g,'-');
      const permalink=`<a class="art-link" href="#${htmlId}" title="Link to Art. ${artId}">¶</a>`;
      html+=`<div class="row-article" id="${htmlId}">
        <div class="col-fr">
          <div class="art-label">Art.&nbsp;${artId}${permalink}</div>
          <div class="art-body">${renderText(fr.text)}</div>
        </div>
        <div class="col-en">
          <div class="art-label">Art.&nbsp;${artId}${permalink}</div>
          <div class="art-body">${renderText(en.text)}</div>
        </div>
      </div>`;
    }
  }

  inner.innerHTML=html;
  document.getElementById('content-scroll').scrollTop=0;
}

function collectItems(frNode, enNode, out){
  const fc=frNode.children||[], ec=enNode.children||[];
  const len=Math.min(fc.length,ec.length);
  for(let i=0;i<len;i++){
    const fr=fc[i], en=ec[i];
    if(nodeType(fr)==='article'){
      out.push({type:'article',fr,en});
    } else {
      out.push({type:'heading',fr,en});
      collectItems(fr,en,out);
    }
  }
}

// ── Select a book ──────────────────────────────────────────────────────────

function selectBook(pi,bi){
  const book=TREE[pi].books[bi];
  if(!book) return;

  // Update active highlight
  if(activeBook){
    const [op,ob]=activeBook;
    document.getElementById(`nav-book-${op}-${ob}`)?.classList.remove('active');
  }
  activeBook=[pi,bi];
  document.getElementById(`nav-book-${pi}-${bi}`)?.classList.add('active');

  // Breadcrumb
  const frNum=book.fr.number?book.fr.number+'. ':'';
  document.getElementById('breadcrumb').textContent='— '+frNum+(book.fr.title||'');

  // Render
  renderBookContent(book.fr, book.en);
  renderSubNav(book.fr, book.en, pi, bi);

  if(window.innerWidth<850) closeSidebar();
}

// ── Sidebar open/close (mobile) ────────────────────────────────────────────

function openSidebar(){
  document.getElementById('sidebar').classList.add('open');
  document.getElementById('nav-overlay').classList.add('open');
}
function closeSidebar(){
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('nav-overlay').classList.remove('open');
}
document.getElementById('menu-btn').addEventListener('click',()=>{
  document.getElementById('sidebar').classList.contains('open')?closeSidebar():openSidebar();
});
document.getElementById('nav-overlay').addEventListener('click',closeSidebar);

// ── Deep-link: article → book map + hash navigation ───────────────────────

const ART_BOOK_MAP = {}; // htmlId → [partIdx, bookIdx]

function indexArticles(node, pi, bi){
  if(nodeType(node)==='article'){
    const htmlId='art-'+(node.id||'').replace(':','-').replace(/\//g,'-');
    ART_BOOK_MAP[htmlId]=[pi,bi];
    return;
  }
  for(const c of (node.children||[])) indexArticles(c,pi,bi);
}

TREE.forEach((part,pi)=>{ part.books.forEach((book,bi)=>{ indexArticles(book.fr,pi,bi); }); });

function loadFromHash(){
  const hash=window.location.hash.slice(1); // strip leading #
  if(!hash.startsWith('art-')) return;
  const loc=ART_BOOK_MAP[hash];
  if(!loc) return;
  selectBook(loc[0],loc[1]);
  // Scroll after render (content-inner is built synchronously)
  requestAnimationFrame(()=>{
    const el=document.getElementById(hash);
    if(el) el.scrollIntoView({block:'start'});
  });
}

window.addEventListener('hashchange', loadFromHash);

// ── Init ───────────────────────────────────────────────────────────────────

renderNav();
loadFromHash(); // honour any hash present on load
</script>
</body>
</html>
"""

with open('built/index.html', 'w', encoding='utf-8') as f:
    f.write(HTML)

print(f"Written: index.html  ({len(HTML.encode())//1024} KB)")
