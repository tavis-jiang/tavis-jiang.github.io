// Shared by the static exporter and the browser: every diagram has a useful first frame.
import {BOOK_SCENES} from './visual-book/index.mjs';
import {frame} from './visual-book/shared.mjs';
export const SCENES = {
  sum: {title:'交、并、和：同两条线，三种规则',section:'12.1',prompt:'拖动 a、b，再切换集合。看紫色的和向量是否仍在所选集合里。',defaults:{a:2,b:1,view:'union'},animate:'b',controls:[['a','水平分量 a',-3,3,.1],['b','竖直分量 b',-3,3,.1]],select:['view','观察的集合',[['intersection','交 U ∩ W'],['union','并 U ∪ W'],['sum','和 U + W']]],note:'图中只画出无限直线、平面的一个窗口。拖动能探索例子；下面的封闭性论证才说明一般结论。'},
  dimension: {title:'两条线靠近时，维数会慢慢减少吗？',section:'12.2',prompt:'把夹角拖到 0°，再改为 5°。注意“几乎重合”和“真正重合”的区别。',defaults:{angle:45},animate:'angle',controls:[['angle','两条直线的夹角 θ（度）',0,90,5]],note:'这里比较的是精确的数学子空间，不是带测量误差的数值秩。θ > 0° 时，无论多小，都有两个独立方向。'},
  decomposition: {title:'总向量不动，分配还能改变吗？',section:'12.4',prompt:'把 t 从 0 移开：总和始终不变，但两部分是否仍各在自己的空间里？然后换成重合的两条线。',defaults:{t:0,mode:'independent'},animate:'t',controls:[['t','从 w 转给 u 的水平分量 t',-2,2,.1]],select:['mode','两部分的来源',[['independent','U 水平，W 斜向（零交）'],['overlap','U、W 都水平（有重叠）']]],note:'蓝色箭头是 u，橙色箭头从 u 的终点接出 w；虚线箭头把 w 平移回原点方便检查方向。箭头变红表示 w 已离开 W。'},
  affine: {title:'右端变了，整条解集怎样移动？',section:'12.7',prompt:'先改变 c，看直线平移；再改变 t，看解在同一直线上移动。只有 c = 0 时直线经过原点。',defaults:{c:1,t:1},animate:'t',controls:[['c','方程右端 c',-2,2,.1],['t','自由参数 t',-2,2,.1]],note:'每条直线都具有相同方向 (−1, 1)。改变 c 是换解集；改变 t 是在固定解集里换一个解。'},
  quotient: {title:'把一整条线，视为一个新对象',section:'12.10',prompt:'先拖动代表元的水平位置 x，再改变高度 h。播放归类，看同一条线上的点进入同一个类。',defaults:{x:2,h:1,progress:0,rule:'height'},animate:'progress',controls:[['x','代表元的水平位置 x',-3,3,.1],['h','所属类的高度 h',-2,2,.1],['progress','归类示意进度（%）',0,100,1]],select:['rule','试着给这个类一个读数',[['height','读高度：T(x, h) = h'],['horizontal','读横坐标：S(x, h) = x']]],note:'右侧用高度给“整条水平线”编号。移动的小点表示归类关系；不是把原空间物理压扁，也不是指定某条轴就是商空间。'},
  offset: {title:'一起升高，为什么读数完全没变？',section:'12.15',prompt:'拖动共同偏移 a。三个实际水平都在变，但装置只知道两份差值。',defaults:{a:0},animate:'a',controls:[['a','三个对象的共同偏移 a',-2,2,.1]],note:'图中是同一组观测 (2, −1) 的不同原像。规定 a = 0 只是选一个代表；没有新增绝对水平的测量。'}
};
Object.assign(SCENES,BOOK_SCENES);
const chapter12Stills={
 sum:[{label:'并集只选一边',state:{a:2,b:1,view:'union'},caption:'两条轴各自包含输入，但(2,1)不在并集中。'},{label:'和空间允许两边共同贡献',state:{a:2,b:1,view:'sum'},caption:'同一个(2,1)属于和空间；改变a、b能生成整个平面。'}],
 dimension:[{label:'真正重合',state:{angle:0},caption:'交维数1，和维数1。'},{label:'只有5°，仍是两个方向',state:{angle:5},caption:'交维数0，和维数2；精确维数不会随夹角连续改变。'}],
 decomposition:[{label:'没有交集方向可转移',state:{t:1,mode:'independent'},caption:'总和不变，但第二份离开W，因此不是另一份合法分解。'},{label:'有公共方向可以转移',state:{t:1,mode:'overlap'},caption:'贡献在两份之间移动，仍各属于自己的空间，分解不唯一。'}],
 affine:[{label:'齐次解集',state:{c:0,t:1},caption:'经过原点，是一个线性子空间。'},{label:'非齐次解集',state:{c:1,t:1},caption:'整体平移，方向不变；两解之差仍在同一方向子空间里。'}],
 quotient:[{label:'同一类中的一个代表',state:{x:2,h:1,progress:0,rule:'height'},caption:'输入(2,1)属于高度1这整条水平线。'},{label:'换代表，不换类',state:{x:-2,h:1,progress:100,rule:'height'},caption:'输入(−2,1)仍属于同一类，读高度的规则不受代表选择影响。'}],
 offset:[{label:'一种实际水平',state:{a:0},caption:'(0,2,−1)的两份差值为(2,−1)。'},{label:'整体偏移后的另一种水平',state:{a:2},caption:'(2,4,1)仍给出相同差值；装置没有新增绝对水平信息。'}]
};
for(const [id,stills] of Object.entries(chapter12Stills))SCENES[id].stills=stills;
export const initialState=id=>({...SCENES[id].defaults});
export const fmt=n=>Math.abs(n)<1e-8?'0':Number(n.toFixed(2)).toString();
const pair=v=>`(${v.map(fmt).join(', ')})`;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function sceneModel(id,s){
  if(SCENES[id]?.model)return SCENES[id].model(s);
  if(id==='sum'){
    const v=[s.a,s.b],inUnion=Math.abs(s.a*s.b)<1e-9,inIntersection=Math.abs(s.a)+Math.abs(s.b)<1e-9;
    const inside=s.view==='sum'||(s.view==='union'?inUnion:inIntersection);
    return {u:[s.a,0],w:[0,s.b],v,inside,readouts:[['u + w',pair(v)],['是否属于当前集合',inside?'属于':'不属于']],conclusion:s.view==='sum'?'a、b 分别遍历实数，就能产生平面中的任意点。和空间填满整个平面。':s.view==='union'?(inUnion?'此时和恰好落在一条轴上。把 a、b 都移到非零位置，再观察。':'两个输入各来自一条轴，和却不在并集中。这一次反例就足以说明并集不闭合。'):(inIntersection?'两条轴的唯一公共点：零向量。':'同时属于两条轴的只有零向量。紫色和向量不是交集的成员。')};
  }
  if(id==='dimension'){
    const overlap=s.angle===0,intersection=overlap?1:0,sum=2-intersection;
    return {overlap,intersection,sum,readouts:[['两边分别的维数','1 与 1'],['交的维数',String(intersection)],['和的维数',String(sum)]],conclusion:overlap?'两条线真正重合：1 + 1 − 1 = 1。第二条线没有贡献新方向。':'两条线方向不同：1 + 1 − 0 = 2。角度虽小，新增方向仍是一个完整的独立方向。'};
  }
  if(id==='decomposition'){
    const overlap=s.mode==='overlap',v=[2,overlap?0:1],u=[1+s.t,0],w=[1-s.t,overlap?0:1],valid=overlap||Math.abs(s.t)<1e-9;
    return {v,u,w,valid,readouts:[['u',pair(u)],['w',pair(w)],['相加',pair(v)],['来源检查',valid?'u ∈ U，w ∈ W':'u ∈ U，但 w ∉ W']],conclusion:overlap?'所有 t 都合法：沿交集方向把一份贡献挪给另一边，总和不变。分解不唯一。':valid?'t = 0 时唯一合法：蓝色水平、橙色斜向。两条线不用垂直，也能组成直和。':'总和正确还不够。橙色分量已经不在斜线 W 上，所以这不是另一份合法分解。'};
  }
  if(id==='affine'){
    const p=[s.c,0],v=[s.c-s.t,s.t],linear=Math.abs(s.c)<1e-9;
    return {p,v,difference:[-s.t,s.t],linear,readouts:[['方程',`x + y = ${fmt(s.c)}`],['当前解',pair(v)],['解 − 起点',pair([-s.t,s.t])]],conclusion:linear?'c = 0：起点可选原点，解集就是方向子空间 U。':'c ≠ 0：解集是 p + U，是平移后的直线。两个解的差仍在 U，但解集本身不含零。'};
  }
  if(id==='quotient'){
    const wellDefined=s.rule==='height',output=wellDefined?s.h:s.x;
    return {representative:[s.x,s.h],output,wellDefined,zeroClass:Math.abs(s.h)<1e-9,readouts:[['代表元',pair([s.x,s.h])],['整个类',`{(r, ${fmt(s.h)}) : r ∈ ℝ}`],['当前规则的读数',fmt(output)]],conclusion:wellDefined?'沿水平线换代表，T 的读数不变。因此 T 可以先接收一个类，再给出唯一的高度。':'同一类中 x 可以任意改变，S 的读数随代表改变。因此 S 不能作为“类的函数”。'};
  }
  if(id==='offset'){
    const values=[s.a,s.a+2,s.a-1];
    return {values,differences:[values[1]-values[0],values[2]-values[0]],readouts:[['真实水平 x',pair(values)],['读数 x₂ − x₁','2'],['读数 x₃ − x₁','−1']],conclusion:'共同偏移属于核：a(1, 1, 1)。一个输出确定一整条输入直线，不能区分线上的不同点。'};
  }
  throw new Error(`Unknown visual: ${id}`);
}
const C={u:'var(--vis-blue)',w:'var(--vis-orange)',v:'var(--vis-purple)',muted:'var(--muted)',bad:'var(--vis-red)'};
const X=x=>300+x*38,Y=y=>182-y*38;
const line=(a,b,color,width=2,extra='')=>`<line x1="${X(a[0])}" y1="${Y(a[1])}" x2="${X(b[0])}" y2="${Y(b[1])}" stroke="${color}" stroke-width="${width}" ${extra}/>`;
const dot=(p,color,r=5)=>`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${r}" fill="${color}"/>`;
const text=(x,y,value,color=C.muted,extra='')=>`<text x="${x}" y="${y}" fill="${color}" ${extra}>${esc(value)}</text>`;
function arrow(a,b,color,dash=false){
  const x1=X(a[0]),y1=Y(a[1]),x2=X(b[0]),y2=Y(b[1]),dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy);
  if(l<1)return dot(a,color,4);
  const ux=dx/l,uy=dy/l,px=-uy,py=ux;
  return line(a,b,color,dash?1.5:3,dash?'stroke-dasharray="5 5"':'')+`<polygon points="${x2},${y2} ${x2-ux*10+px*4},${y2-uy*10+py*4} ${x2-ux*10-px*4},${y2-uy*10-py*4}" fill="${color}"/>`;
}
function grid(){let g='';for(let n=-4;n<=4;n++){g+=line([n,-4],[n,4],'var(--line)',.8)+line([-4,n],[4,n],'var(--line)',.8);if(n&&n%2===0)g+=text(X(n),Y(0)+18,n)+text(X(0)+8,Y(n)-5,n);}return g+line([-4.5,0],[4.5,0],C.muted,1)+line([0,-4.2],[0,4.2],C.muted,1)+text(X(0)+8,Y(0)+18,'0')+text(X(4.5)-8,Y(0)-8,'x')+text(X(0)+10,Y(4.2)+10,'y');}
export function renderScene(id,s){
  if(SCENES[id]?.draw){const m=sceneModel(id,s);return frame(SCENES[id].draw(s,m),m,SCENES[id].title);}
  const m=sceneModel(id,s);let g=grid();
  if(id==='sum'){
    if(s.view==='sum')g=`<rect x="57" y="22" width="486" height="320" fill="${C.v}" opacity=".065"/>`+g;
    g+=line([-4.4,0],[4.4,0],C.u,6,'opacity=".28"')+line([0,-4],[0,4],C.w,6,'opacity=".28"');
    if(s.view==='intersection')g+=dot([0,0],C.v,10);
    g+=arrow([0,0],m.u,C.u)+arrow([0,0],m.w,C.w)+line(m.u,m.v,C.w,1.5,'stroke-dasharray="5 5"')+line(m.w,m.v,C.u,1.5,'stroke-dasharray="5 5"')+arrow([0,0],m.v,C.v);
    g+=text(65,30,'U：水平轴',C.u)+text(65,51,'W：竖直轴',C.w)+text(X(m.v[0])+10,Y(m.v[1])-10,'u + w',C.v);
  } else if(id==='dimension'){
    const a=s.angle*Math.PI/180,d=[4.2*Math.cos(a),4.2*Math.sin(a)];
    if(!m.overlap)g=`<rect x="57" y="22" width="486" height="320" fill="${C.v}" opacity=".06"/>`+g;
    g+=line([-4.3,0],[4.3,0],C.u,5)+line([-d[0],-d[1]],d,C.w,3,m.overlap?'stroke-dasharray="10 5"':'')+dot([0,0],C.v,7);
    g+=text(65,30,`θ = ${fmt(s.angle)}°`,C.v)+text(65,52,m.overlap?'U = W':'U ≠ W',C.v);
  } else if(id==='decomposition'){
    const overlap=s.mode==='overlap';g+=line([-4.3,0],[4.3,0],C.u,6,'opacity=".3"')+line([-4,overlap?0:-4],[4,overlap?0:4],C.w,3,'stroke-dasharray="6 4"');
    g+=arrow([0,0],m.w,m.valid?C.w:C.bad,true)+arrow([0,0],m.u,C.u)+arrow(m.u,m.v,m.valid?C.w:C.bad)+dot(m.v,C.v,7);
    g+=text(65,75,`固定 v = ${pair(m.v)}`,C.v)+text(65,30,m.valid?'合法分解':'w 离开 W',m.valid?C.u:C.bad);
  } else if(id==='affine'){
    g+=line([-4,4],[4,-4],C.u,2,'stroke-dasharray="6 5"')+line([-5,s.c+5],[5,s.c-5],C.w,3)+dot(m.p,C.w,6)+dot(m.v,C.v,7)+arrow(m.p,m.v,C.v);
    g+=text(65,30,'蓝虚线：方向空间 x + y = 0',C.u)+text(65,51,`橙实线：解集 x + y = ${fmt(s.c)}`,C.w)+text(X(m.p[0])+10,Y(m.p[1])+25,'p')+text(X(m.v[0])+10,Y(m.v[1])-12,'当前解',C.v);
  } else if(id==='quotient'){
    // Two panels deliberately use different coordinate maps: original points and class labels.
    const ox=x=>175+x*34,oy=y=>177-y*49;
    g='';for(let i=-3;i<=3;i++){g+=`<line x1="55" y1="${oy(i)}" x2="295" y2="${oy(i)}" stroke="var(--line)"/>`;}
    g+=`<line x1="175" y1="35" x2="175" y2="322" stroke="var(--line)"/><line x1="55" y1="177" x2="295" y2="177" stroke="${C.u}" stroke-width="2"/><line x1="480" y1="35" x2="480" y2="322" stroke="${C.muted}"/>`;
    g+=text(62,22,'原空间 ℝ²')+text(385,22,'商空间：用高度标记类');
    const yy=oy(s.h),p=s.progress/100;
    g+=`<line x1="55" y1="${yy}" x2="295" y2="${yy}" stroke="${C.v}" stroke-width="4" opacity=".5"/>`;
    for(const x of [-3,-2,-1,0,1,2,3])g+=`<circle cx="${ox(x)+(480-ox(x))*p}" cy="${yy}" r="4" fill="${C.v}" opacity=".7"/>`;
    g+=`<circle cx="${ox(s.x)}" cy="${yy}" r="7" fill="${C.w}"/><line x1="303" y1="${yy}" x2="466" y2="${yy}" stroke="${C.v}" stroke-dasharray="4 5"/><circle cx="480" cy="${yy}" r="7" fill="${C.v}"/>`;
    g+=text(ox(s.x)+8,yy-15,'代表元',C.w)+text(493,yy-12,`类 [h=${fmt(s.h)}]`,C.v)+text(490,195,'零类 U',C.u)+text(60,337,'橙点可沿整条紫线移动')+text(385,337,'一个点记一整类');
  } else if(id==='offset'){
    g='';for(let n=-3;n<=4;n++)g+=`<line x1="90" y1="${Y(n)}" x2="540" y2="${Y(n)}" stroke="var(--line)"/>`+text(65,Y(n)+5,n);
    const colors=[C.u,C.w,C.v];m.values.forEach((v,i)=>{const x=170+i*150;g+=`<line x1="${x}" y1="${Y(0)}" x2="${x}" y2="${Y(v)}" stroke="${colors[i]}" stroke-width="12" opacity=".5"/><circle cx="${x}" cy="${Y(v)}" r="7" fill="${colors[i]}"/>`+text(x-28,Y(v)-14,fmt(v),colors[i])+text(x-22,335,['x₁ = a','x₂ = a + 2','x₃ = a − 1'][i],colors[i]);});
    g+=text(95,22,'三个实际水平一起变化；两份差值保持不变');
  }
  const svg=`<svg viewBox="0 0 600 360" role="img" aria-label="${esc(SCENES[id].title+'。'+m.conclusion)}"><defs><clipPath id="clip-${id}"><rect x="24" y="8" width="552" height="344"/></clipPath></defs><g clip-path="url(#clip-${id})">${g}</g></svg>`;
  return {svg,readouts:m.readouts.map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join(''),conclusion:m.conclusion};
}
export function renderVisual(id){
  const cfg=SCENES[id];if(!cfg)throw Error('Unknown visual marker: '+id);
  const state=initialState(id),frame=renderScene(id,state);
  const controls=cfg.controls.map(([key,label,min,max,step])=>`<label for="${id}-${key}"><span>${esc(label)} <output for="${id}-${key}" data-value="${key}">${fmt(state[key])}</output></span><input type="range" id="${id}-${key}" data-key="${key}" min="${min}" max="${max}" step="${step}" value="${state[key]}" disabled></label>`).join('');
  const select=cfg.select?`<label class="visual-select" for="${id}-${cfg.select[0]}">${esc(cfg.select[1])}<select id="${id}-${cfg.select[0]}" data-key="${cfg.select[0]}" disabled>${cfg.select[2].map(([v,t])=>`<option value="${v}" ${v===state[cfg.select[0]]?'selected':''}>${esc(t)}</option>`).join('')}</select></label>`:'';
  return `<section class="visual-demo" id="visual-${id}" data-visual="${id}" aria-labelledby="visual-title-${id}"><header><span class="visual-number">图解 · ${cfg.section}</span><h3 id="visual-title-${id}">${cfg.title}</h3><p>${cfg.prompt}</p></header><div class="visual-stage">${frame.svg}</div><div class="visual-readouts">${frame.readouts}</div><div class="visual-controls">${select}${controls}</div><div class="visual-actions"><button type="button" data-play disabled aria-pressed="false">${id==='quotient'?'播放归类':'播放变化'}</button><button type="button" data-reset disabled>恢复初值</button><span class="visual-status" role="status">静态图已显示；交互正在加载。</span></div><p class="visual-conclusion">${frame.conclusion}</p><p class="visual-note">${cfg.note}</p><noscript><p>当前为静态图。启用 JavaScript 后可拖动和播放；下方正文仍完整可读。</p></noscript></section>`;
}
export function renderStill(id){
  const cfg=SCENES[id];if(!cfg?.stills?.length)throw Error('Missing still frames: '+id);
  return `<section class="concept-plate" id="still-${id}" aria-label="${esc(cfg.title)}的静态对照"><header><span class="visual-number">概念对照 · ${cfg.section}</span><h3>${esc(cfg.title)}</h3></header><div class="concept-frames">${cfg.stills.map((item,i)=>{const state={...initialState(id),...item.state},f=renderScene(id,state);return `<figure><figcaption><strong>${esc(item.label)}</strong></figcaption><div class="visual-stage">${f.svg.replaceAll('clip-'+id,'still-clip-'+id+'-'+i)}</div><p>${esc(item.caption)}</p></figure>`;}).join('')}</div><p class="visual-note">${esc(cfg.note)}</p></section>`;
}
