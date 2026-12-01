/** Time and weights for a single 10-clip character, independent of drawing. */
const action = (id, title, label, file, frames, options = {}) => Object.freeze({
  id, title, label, clip: 'Suzu V8 | '+file, frames, duration: frames/30,
  loop: false, moving: false, group: 'gesture', ...options,
});
export const ACTIONS = Object.freeze([
  action('dance','偶像舞蹈','Idol Dance (20s)','Dance_20s',600,{group:'showcase'}),
  action('idle','待机','01_Idle','01_Idle',120,{loop:true,group:'base'}),
  action('cheer','挥手喝彩','02_Cheer','02_EasterEgg_Cheer',146),
  action('bow','优雅鞠躬','03_Bow','03_EasterEgg_Bow',204),
  action('walk','行走','04_Walk','04_Walk',120,{loop:true,moving:true,group:'travel'}),
  action('walk-stop','行走停止','05_Walk_Stop','05_Walk_Stop',75,{moving:true,group:'travel'}),
  action('walk-to-run','由走加速','06_Walk→Run','06_Walk_to_Run',60,{moving:true,group:'travel'}),
  action('run','奔跑','07_Run','07_Run',72,{loop:true,moving:true,group:'travel'}),
  action('run-to-walk','由跑减速','08_Run→Walk','08_Run_to_Walk',60,{moving:true,group:'travel'}),
  action('run-stop','奔跑急停','09_Run_Stop','09_Run_Stop',75,{moving:true,group:'travel'}),
]);
export const BY_ID = Object.freeze(Object.fromEntries(ACTIONS.map(item=>[item.id,item])));
export const DEMO_CHAIN = Object.freeze(['idle','walk','walk-to-run','run','run-stop','cheer','bow','idle']);
export const FADE_SECONDS = .22;
export const SPEEDS = Object.freeze([.5,1,1.5,2]);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

export class ClipDeck {
  constructor() {
    this.id='dance';
    this.layers=new Map([['dance',{clock:0,weight:1,terminal:false}]]);
    this.playing=false; this.speed=1;this.fade=null; this.demoIndex=-1;
  }
  get active() { return this.layers.get(this.id); }
  get demo() { return this.demoIndex>=0; }
  select(id, {keepDemo=false,play=true,restart=false}={}) {
    if (!BY_ID[id]) return false;
    if (!keepDemo) this.demoIndex=-1;
    if (id===this.id && !restart) {
      this.setPlaying(play);
      return true;
    }
    const weights=new Map([...this.layers].filter(([,v])=>v.weight>1e-5).map(([k,v])=>[k,v.weight]));
    for(const [key,val] of this.layers) if (!weights.has(key)&&key!==id) this.layers.delete(key);
    if (!this.layers.has(id)) this.layers.set(id,{clock:0,weight:0,terminal:false});
    if (restart) Object.assign(this.layers.get(id),{clock:0,terminal:false});
    this.id=id; this.playing=play;
    if (weights.size===1&&weights.has(id)) {
      this.layers=new Map([[id,this.layers.get(id)]]);this.active.weight=1;this.fade=null;
    } else {
      this.fade={elapsed:0,weights};
    }
    return true;
  }
  area(layer, id) {
    const d=BY_ID[id].duration;
    if (layer.terminal) return {time:d,cycles:0};
    if (BY_ID[id].loop) return {time:Math.min(d,layer.clock-Math.floor(layer.clock/d)*d),cycles:Math.floor(layer.clock/d)};
    return {time:Math.min(d,layer.clock),cycles:0};
  }
  seek(seconds) {
    const target=Number(seconds);
    if (!Number.isFinite(target)) return false;
    const end=BY_ID[this.id].duration;
    const time=clamp(target,0,end);
    this.fade=null; this.layers=new Map([[this.id,{clock:time,weight:1,terminal:time===end}]]);
    return true;
  }
  setPlaying(value) {
    const next=Boolean(value);
    if (next===this.playing) return;
    if (next && !this.demo && !BY_ID[this.id].loop && this.active.clock>=BY_ID[this.id].duration) this.seek(0);
    this.playing=next;
  }
  setSpeed(value) {
    const n=Number(value);if (!SPEEDS.includes(n)) return false;this.speed=n;return true;
  }
  toggleDemo(on=!this.demo) {
    if (!on) {this.demoIndex=-1;return;}
    this.demoIndex=0;
    this.select(DEMO_CHAIN[0],{keepDemo:true,play:true,restart:true});
  }
  tick(delta) {
    if (!this.playing || !Number.isFinite(delta) || delta<=0) return;
    const elapsed=delta*this.speed;
    for (const [id,l] of this.layers) {
      l.clock+=elapsed;l.terminal=false;
      if (!BY_ID[id].loop || (this.demo && id===this.id)) {
        const bound=BY_ID[id].duration;
        if (l.clock>=bound) {l.clock=bound;l.terminal=true;}
      }
    }
    const f=this.fade;
    if (f) {
      f.elapsed+=delta;
      const p=clamp(f.elapsed/FADE_SECONDS,0,1);
      const weight=p*p*(3-2*p);
      for (const [id,l] of this.layers) {
        l.weight=(f.weights.get(id)??0)*(1-weight)+(id===this.id?weight:0);
      }
      if (p>=1) {
        this.layers=new Map([[this.id,this.active]]);
        this.fade=null;
      }
    }
    if (!this.fade&&this.active.terminal) {
      if (this.demo && this.demoIndex<DEMO_CHAIN.length-1) {
        this.demoIndex++;
        this.select(DEMO_CHAIN[this.demoIndex],{keepDemo:true,play:true,restart:true});
      } else if (this.demo) {this.demoIndex=-1;this.seek(0);}
      else if (!BY_ID[this.id].loop) this.playing=false;
    }
  }
  snapshot() {
    return {id:this.id,playing:this.playing,speed:this.speed,time:this.area(this.active,this.id).time,
      duration:BY_ID[this.id].duration, clipName:BY_ID[this.id].clip,
      blendLeft:this.fade?Math.max(0,FADE_SECONDS-this.fade.elapsed):0,
      demo:this.demo,demoIndex:this.demoIndex,
      layers:Object.fromEntries([...this.layers].map(([id,l])=>[id,{...this.area(l,id),weight:l.weight}]))};
  }
}
