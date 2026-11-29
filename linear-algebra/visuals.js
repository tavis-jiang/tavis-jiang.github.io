import {SCENES,initialState,renderScene,fmt} from './visuals.mjs';
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
for(const box of document.querySelectorAll('[data-visual]')){
  const id=box.dataset.visual,cfg=SCENES[id];let state=initialState(id),raf=0,playing=false,started=0;
  const play=box.querySelector('[data-play]'),status=box.querySelector('.visual-status');
  const playLabel=id==='quotient'?'播放归类':'播放变化';
  function draw(){
    const frame=renderScene(id,state);
    box.querySelector('.visual-stage').innerHTML=frame.svg;
    box.querySelector('.visual-readouts').innerHTML=frame.readouts;
    box.querySelector('.visual-conclusion').textContent=frame.conclusion;
    for(const input of box.querySelectorAll('[data-key]')){
      input.value=state[input.dataset.key];
      const out=box.querySelector(`[data-value="${input.dataset.key}"]`);if(out)out.value=fmt(state[input.dataset.key]);
    }
  }
  function stop(message='已暂停，可继续拖动。'){
    cancelAnimationFrame(raf);playing=false;play.textContent=playLabel;play.setAttribute('aria-pressed','false');status.textContent=message;
  }
  function tick(time){
    if(!playing)return;
    if(!started)started=time;
    const elapsed=Math.min((time-started)/5000,1),[, ,min,max,step]=cfg.controls.find(c=>c[0]===cfg.animate);
    state[cfg.animate]=Math.min(max,Math.max(min,min+Math.round(((max-min)*elapsed)/step)*step));draw();
    if(elapsed===1)stop('播放完成。可以恢复初值再观察。');else raf=requestAnimationFrame(tick);
  }
  box.querySelectorAll('[data-key]').forEach(input=>{
    input.disabled=false;input.addEventListener('input',()=>{stop('正在手动观察。');state[input.dataset.key]=input.tagName==='SELECT'?input.value:Number(input.value);draw();});
  });
  box.querySelector('[data-reset]').disabled=false;
  box.querySelector('[data-reset]').addEventListener('click',()=>{stop('已恢复初值。');state=initialState(id);draw();});
  function motionPreference(){
    if(reduced.matches){stop('已启用减少动态效果；请拖动滑块逐步观察。');play.disabled=true;}
    else{play.disabled=false;status.textContent='拖动滑块，或播放一次变化。';}
  }
  motionPreference();reduced.addEventListener('change',motionPreference);
  play.addEventListener('click',()=>{if(playing){stop();return;}playing=true;started=0;play.textContent='暂停';play.setAttribute('aria-pressed','true');status.textContent='播放中…';raf=requestAnimationFrame(tick);});
  new IntersectionObserver(entries=>{if(!entries[0].isIntersecting&&playing)stop('图解离开视野，已暂停。');},{threshold:0}).observe(box);
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)stop('页面已切到后台，已暂停。');});
}
