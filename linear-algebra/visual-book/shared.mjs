export const color={blue:'var(--vis-blue)',orange:'var(--vis-orange)',purple:'var(--vis-purple)',red:'var(--vis-red)',muted:'var(--muted)',line:'var(--line)'};
export const fmt=x=>Math.abs(x)<1e-9?'0':Number(x.toFixed(3)).toString();
export const pair=x=>'('+x.map(fmt).join(', ')+')';
export const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const add=(a,b)=>a.map((v,i)=>v+b[i]);
export const sub=(a,b)=>a.map((v,i)=>v-b[i]);
export const scale=(a,t)=>a.map(v=>v*t);
export const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
export const norm=a=>Math.hypot(...a);
export const mv=(a,v)=>a.map(row=>dot(row,v));
export const transpose=a=>a[0].map((_,i)=>a.map(row=>row[i]));
export const mm=(a,b)=>a.map(row=>transpose(b).map(col=>dot(row,col)));
export const det=a=>a[0][0]*a[1][1]-a[0][1]*a[1][0];
export const inv=a=>Math.abs(det(a))<1e-12?null:scale([a[1][1],-a[0][1],-a[1][0],a[0][0]],1/det(a)).reduce((rows,v,i)=>(i%2?rows.at(-1).push(v):rows.push([v]),rows),[]);
export const rot=t=>[[Math.cos(t),-Math.sin(t)],[Math.sin(t),Math.cos(t)]];
export const text=(x,y,t,c=color.muted,extra='')=>`<text x="${x}" y="${y}" fill="${c}" ${extra}>${esc(t)}</text>`;
export const segment=(a,b,c=color.muted,w=2,extra='')=>`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${c}" stroke-width="${w}" ${extra}/>`;
export function arrow(a,b,c=color.blue,w=3){const d=sub(b,a),l=norm(d);if(l<.1)return '';const u=scale(d,1/l),p=[-u[1],u[0]],q=sub(b,scale(u,9));return segment(a,b,c,w)+`<polygon points="${b} ${add(q,scale(p,3.5))} ${sub(q,scale(p,3.5))}" fill="${c}"/>`;}
export function plot(range=4){
  const unit=120/range,p=v=>[240+v[0]*unit,158-v[1]*unit];
  const line=(a,b,c,w=2,extra='')=>segment(p(a),p(b),c,w,extra);
  const point=(v,c=color.purple,r=5)=>`<circle cx="${p(v)[0]}" cy="${p(v)[1]}" r="${r}" fill="${c}"/>`;
  const vector=(v,c=color.blue,from=[0,0])=>arrow(p(from),p(add(from,v)),c);
  const label=(v,t,c=color.muted,dx=9,dy=-9)=>text(p(v)[0]+dx,p(v)[1]+dy,t,c);
  const poly=(vs,c=color.purple,opacity=.12)=>`<polygon points="${vs.map(v=>p(v).join(',')).join(' ')}" fill="${c}" fill-opacity="${opacity}" stroke="${c}" stroke-width="2"/>`;
  const path=(vs,c=color.blue,w=2,dash=false)=>`<polyline points="${vs.map(v=>p(v).join(',')).join(' ')}" fill="none" stroke="${c}" stroke-width="${w}" ${dash?'stroke-dasharray="5 4"':''}/>`;
  let grid='';for(let k=-2;k<=2;k++){const v=range*k/2;grid+=line([v,-range],[v,range],color.line,.8)+line([-range,v],[range,v],color.line,.8);if(k)grid+=label([v,0],fmt(v),color.muted,0,18)+label([0,v],fmt(v),color.muted,7,0);}
  grid+=line([-range*1.15,0],[range*1.15,0],color.muted,1)+line([0,-range*1.1],[0,range*1.1],color.muted,1)+label([0,0],'0',color.muted,7,18);
  const circle=(r=1,c=color.muted)=>path(Array.from({length:81},(_,i)=>[r*Math.cos(i*Math.PI/40),r*Math.sin(i*Math.PI/40)]),c,1.5);
  return {p,line,point,vector,label,poly,path,grid,circle,unit};
}
export const svg=(g,title)=>`<svg viewBox="0 0 480 320" role="img" aria-label="${esc(title)}"><title>${esc(title)}</title>${g}</svg>`;
export function frame(g,m,title){return {svg:svg(g,title+'. '+m.conclusion),readouts:m.readouts.map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join(''),conclusion:m.conclusion};}
export function flow(nodes){return nodes.map(([heading,detail],i)=>{const y=18+i*95;return `<rect x="66" y="${y}" width="348" height="66" rx="6" fill="var(--accent-soft)" stroke="var(--line)"/>`+text(240,y+25,heading,color.blue,'text-anchor="middle"')+text(240,y+49,detail,color.muted,'text-anchor="middle"')+(i<nodes.length-1?arrow([240,y+69],[240,y+89],color.orange,2):'');}).join('');}
export function scene(section,title,prompt,defaults,controls,model,draw,stills,note,select){return {section,ch:Number(section.split('.')[0]),title,prompt,defaults,controls,animate:controls[0][0],model,draw,stills,note,select};}
