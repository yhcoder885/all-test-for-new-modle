import { createViewer, STARLIGHT_SECONDS } from './viewer-engine.js';
import { ACTIONS, BY_ID, DEMO_CHAIN } from './motion-state.mjs';

const $ = (selector) => document.querySelector(selector);
const timeline = $('#timeline'), play = $('#play'), retry = $('#retry'), demo = $('#demo'), grid = $('#grid');
const labels = {view:{full:'正面全身',half:'半身',face:'星眸特写',back:'纯背面',side:'左侧 90°'},mode:{shaded:'二次元着色',clay:'哑光灰模',wire:'线框叠加'}};
const handlers = {view:'setView',mode:'setMode',light:'setLight',expression:'setExpression'};
let viewer, following = true;
let state = {view:'full',mode:'shaded',light:'front',expression:'neutral',id:'dance',time:0,duration:STARLIGHT_SECONDS,playing:false,grid:true,speed:1};
for (const [i,a] of ACTIONS.entries()) {
  const bt=document.createElement('button');
  bt.type='button';bt.dataset.action=a.id;bt.dataset.group=a.group;
  bt.setAttribute('aria-label',a.title+' '+a.label);
  bt.setAttribute('aria-pressed',String(a.id===state.id));
  const num=document.createElement('span');num.className='clip-num';num.textContent=i===0?'★':String(i).padStart(2,'0');num.setAttribute('aria-hidden','true');
  const names=document.createElement('span');names.className='clip-names';
  const txt=document.createElement('strong');txt.textContent=a.title;
  const eng=document.createElement('small');eng.textContent=a.id==='dance'?'Idol Dance · 20s':a.label.replace(/^\d\d_/,'').replaceAll('_',' ');
  names.append(txt,eng);bt.append(num,names);
  bt.addEventListener('click',()=>viewer.selectAction(a.id));
  $('#clip-deck').append(bt);
}
const controls=[...document.querySelectorAll('.controls button,.controls input,#grid')];
for (const el of controls) el.disabled=true;
for (const [axis,method] of Object.entries(handlers)) {
  for (const btn of document.querySelectorAll('[data-'+axis+']')) {
    btn.addEventListener('click',()=>viewer[method](btn.dataset[axis]));
  }
}
for (const bt of document.querySelectorAll('[data-speed]')) bt.addEventListener('click',()=>viewer.setSpeed(Number(bt.dataset.speed)));
play.addEventListener('click',()=>viewer.setPlaying(!state.playing));
demo.addEventListener('click',()=>viewer.toggleDemo());
grid.addEventListener('click',()=>viewer.setGrid(!state.grid));
$('#scene').addEventListener('keydown',(e)=>{
  if (e.code==='Space' && viewer) {e.preventDefault();viewer.setPlaying(!state.playing);}
});
timeline.addEventListener('pointerdown',()=>{following=false;});
timeline.addEventListener('keydown',(e)=>{if(e.code==='Space')e.stopPropagation();});
for (const event of ['pointerup','pointercancel','change','blur']) timeline.addEventListener(event,()=>{following=true;});
timeline.addEventListener('input',()=>viewer.seek(Number(timeline.value)));
retry.addEventListener('click',()=>location.reload());
const set=(el,value)=>{ if(el.textContent!==value) el.textContent=value; };
const pressed=(el,value)=>{const label=String(Boolean(value));if(el.getAttribute('aria-pressed')!==label)el.setAttribute('aria-pressed',label);};
function synchronize(patch={}) {
  const old=state;state={...state,...patch};
  for (const axis of Object.keys(handlers)) {
    if (old[axis]===state[axis] && old.initialized) continue;
    for (const btn of document.querySelectorAll('[data-'+axis+']')) pressed(btn,btn.dataset[axis]===state[axis]);
  }
  state.initialized=true;
  for(const btn of document.querySelectorAll('[data-action]')) pressed(btn,btn.dataset.action===state.id);
  for(const btn of document.querySelectorAll('[data-speed]')) pressed(btn,Number(btn.dataset.speed)===state.speed);
  pressed(demo,state.demo);pressed(grid,state.grid);
  set($('#demo-counter'),state.demo?(state.demoIndex+1)+' / '+DEMO_CHAIN.length:'▶');
  const v=labels.view[state.view]??labels.view.full,m=labels.mode[state.mode]??labels.mode.shaded;
  set($('#view-label'),v+' / '+m);
  const a=BY_ID[state.id];
  set($('#current-action'),a?.label.toUpperCase()??'IDOL DANCE');
  set($('#slate-name'),a?.title??'偶像舞蹈');
  set($('#slate-index'),String(ACTIONS.findIndex(x=>x.id===state.id)+1).padStart(2,'0')+' / 10');
  set($('#root-speed'),Number(state.speedMps??0).toFixed(2));
  const badge=$('#fade-state');badge.dataset.fade=state.blendLeft>0?'moving':'idle';
  set(badge,state.blendLeft>0?'过渡中':state.playing?'播放中':'暂停');
  play.setAttribute('aria-label',state.playing?'暂停':'播放');pressed(play,state.playing);
  $('#play-icon').setAttribute('d',state.playing?'M7 5h4v14H7zm7 0h4v14h-4z':'M8 5v14l11-7Z');
  const seconds=Number(state.duration), t=Number(state.time);
  if(Number.isFinite(seconds)&&seconds>0){ timeline.max=String(seconds);$('#duration').value=seconds.toFixed(2); }
  if(Number.isFinite(t)) {
    if(following) timeline.value=String(t);
    $('#now').value=t.toFixed(2);timeline.setAttribute('aria-valuetext',t.toFixed(2)+' 秒，共 '+seconds.toFixed(2)+' 秒');
  }
}
try {
  if(location.protocol==='file:') throw new Error('请用本地服务打开。');
  viewer=await createViewer($('#scene'),{
    modelUrl:'../assets/suzu_final.glb',
    onProgress(progress) {
      const v=typeof progress==='number'?progress:(progress?.total?progress.loaded/progress.total:progress?.fraction);
      if(Number.isFinite(v)&&v>=0) {
        const p=Math.min(100,Math.round(v*100));
        set($('#load-detail'),p>=97?'正在初始化实时画布':'正在读取星野铃 · '+p+'%');
      }
    },
    onState:synchronize,
  });
  for(const el of controls)el.disabled=false;
  synchronize(viewer.getState());
  $('#loading').hidden=true;
  $('.ready').dataset.state='ready';
  set($('#status'),'V8 已就绪 · 10 条动作');
  if(new URLSearchParams(location.search).has('check')) window.suzuViewer=viewer;
} catch(err) {
  set($('#load-detail'),'无法打开实时检视器。确认本地模型齐全，并已启用 WebGL 2。');
  set($('#status'),'未能加载');
  $('.ready').dataset.state='err';
  retry.hidden=false;console.error(err);
}
