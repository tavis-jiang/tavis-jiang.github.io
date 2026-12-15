
// Return to the same Study Board from the catalog, chapter, or exercise reader.
(() => {
  const href = 'https://tavisj.top/finals-study/';
  const skin = document.querySelector('link[rel="stylesheet"][href="/linear-algebra/styles.css"]');
  if(skin) skin.href = '/linear-algebra/styles.css?v=tavis-article-20261215';
  const labSkin = document.querySelector('link[rel="stylesheet"][href="/engram/styles.css"]');
  if(labSkin) labSkin.href='/engram/styles.css?v=tavis-article-20261215';
  const tools = document.querySelector('.topbar .header-tools');
  if(tools && !tools.querySelector('.study-return')) {
    const link = document.createElement('a');
    link.className = 'study-return';
    link.href = href;
    link.setAttribute('aria-label','返回学习资料看板');
    link.title = '返回学习资料看板';
    const icon = document.createElement('span');
    icon.className='study-return-arrow';
    icon.setAttribute('aria-hidden','true');
    icon.textContent='←';
    const text = document.createElement('span');
    text.textContent='看板';
    link.append(icon,text);
    tools.prepend(link);
  }
  document.querySelectorAll('.sidebar .side-categories a[href="/learning/"]').forEach((a) => { a.href = href; });
})();
const $=s=>document.querySelector(s);
const base='/engram/';
const read=(key,fallback=null)=>{try{return JSON.parse(localStorage.getItem(key))??fallback;}catch{return fallback;}};
const save=(key,value)=>{try{localStorage.setItem(key,JSON.stringify(value));}catch{}};
const announce=message=>{const toast=$('.toast');toast.textContent=message;toast.classList.add('show');clearTimeout(announce.timer);announce.timer=setTimeout(()=>toast.classList.remove('show'),1800);};
function syncThemeLabel(){
  const label=document.documentElement.dataset.theme==='dark'?'切换浅色模式':'切换深色模式';
  $('#theme-toggle').setAttribute('aria-label',label);$('#theme-toggle').title=label;
}
syncThemeLabel();
$('#theme-toggle').addEventListener('click',()=>{
  const dark=document.documentElement.dataset.theme!=='dark';
  document.documentElement.dataset.theme=dark?'dark':'light';
  try{localStorage.setItem('engram-theme',dark?'dark':'light');}catch{}
  syncThemeLabel();
});
$('#font-size').addEventListener('click',()=>{
  const current=parseInt(getComputedStyle(document.documentElement).getPropertyValue('--reading-size'))||16;
  const next=current>=22?16:current+2;
  document.documentElement.style.setProperty('--reading-size',next+'px');
  try{localStorage.setItem('engram-font',next);}catch{}
  announce(`正文字号：${next}px`);
});
const menu=$('#menu-toggle');
const mobile=matchMedia('(max-width:700px)');
function syncMenu(){
  const open=mobile.matches&&document.body.classList.contains('menu-open');
  $('#sidebar').inert=mobile.matches&&!open;
  $('#main').inert=open;
  menu.setAttribute('aria-expanded',String(open));
  menu.setAttribute('aria-label',open?'收起章节目录':'展开章节目录');
}
function closeMenu(){document.body.classList.remove('menu-open');syncMenu();}
menu.addEventListener('click',()=>{document.body.classList.toggle('menu-open');syncMenu();});
mobile.addEventListener('change',closeMenu);syncMenu();
$('.sidebar-shade').addEventListener('click',closeMenu);
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu();});
$('.sidebar .current')?.scrollIntoView({block:'center'});
$('.back-top')?.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}));

// Reading history records position only, never a mastery or completion score.
const page=document.body.dataset.page;
if(page==='index.html') {
  const last=read('engram-last');
  if(last&&typeof last.url==='string'&&last.url.startsWith(base)&&!last.url.startsWith('//')){
    const link=$('#resume-reading');link.href=last.url;link.textContent=`继续阅读 · ${last.title}`;link.hidden=false;
  }
} else if(document.body.dataset.kind!=='catalog') {
  const title=$('h1').textContent;
  save('engram-last',{url:base+page+location.hash,title});
  const saved=read('engram-position:'+page);
  if(!location.hash&&typeof saved==='number')requestAnimationFrame(()=>window.scrollTo(0,saved));
  let timer;
  addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(()=>save('engram-position:'+page,scrollY),200);},{passive:true});
  const links=[...document.querySelectorAll('.toc a')];
  const observer=new IntersectionObserver(entries=>{
    const active=entries.filter(e=>e.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top)[0];
    if(!active)return;
    for(const link of links)link.classList.toggle('active',decodeURIComponent(link.hash.slice(1))===active.target.id);
  },{rootMargin:'-100px 0px -65% 0px'});
  document.querySelectorAll('.prose h2[id],.prose h3[id]').forEach(el=>observer.observe(el));
}

const dialog=$('#search-dialog'),input=$('#search-input'),results=$('#search-results'),status=$('#search-status');
let index=null,selected=-1;
async function openSearch(){
  closeMenu();dialog.showModal();input.focus();
  if(index)return;
  status.textContent='正在加载目录…';
  try {const response=await fetch(base+'search.json');if(!response.ok)throw Error();index=await response.json();runSearch();}
  catch {status.textContent='目录暂时无法加载，请关闭后重试。';}
}
$('.search-open').addEventListener('click',openSearch);
$('.search-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();dialog.open?dialog.close():openSearch();}});
function runSearch(){
  if(!index)return;
  results.replaceChildren();selected=-1;
  const query=input.value.trim().toLowerCase();
  if(!query){status.textContent='输入知识点、题号或章节名称';return;}
  const chapter=query.match(/^(?:第\s*)?(\d+)\s*章$/)?.[1];
  const words=query.split(/\s+/);
  const hits=index.filter(item=>chapter?item.ch===Number(chapter):words.every(w=>(item.title+' '+item.bookTitle+' '+item.type).toLowerCase().includes(w))).sort((a,b)=>Number(b.page)-Number(a.page)).slice(0,40);
  status.textContent=hits.length?`找到 ${hits.length===40?'至少 40':hits.length} 个结果`:'没有找到，试试更短的关键词。';
  for(const item of hits){
    const a=document.createElement('a');a.href=item.url;
    const context=document.createElement('small');context.textContent=`${item.ch?'第 '+item.ch+' 章 · ':''}${item.type}`;
    const title=document.createElement('strong');title.textContent=item.title;
    a.append(context,title);results.append(a);
  }
  if(hits.length){selected=0;results.firstElementChild.classList.add('selected');}
}
input.addEventListener('input',runSearch);
results.addEventListener('click',e=>{if(e.target.closest('a'))dialog.close();});
dialog.addEventListener('keydown',e=>{
  const links=[...results.querySelectorAll('a')];
  if(['ArrowDown','ArrowUp'].includes(e.key)&&links.length){
    e.preventDefault();selected=(selected+(e.key==='ArrowDown'?1:-1)+links.length)%links.length;
    links.forEach((el,i)=>el.classList.toggle('selected',i===selected));links[selected].scrollIntoView({block:'nearest'});
  }
  if(e.key==='Enter'&&selected>=0){e.preventDefault();links[selected].click();}
});
