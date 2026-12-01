import test from 'node:test';
import assert from 'node:assert/strict';
import { ClipDeck, ACTIONS, DEMO_CHAIN, FADE_SECONDS } from '../motion-state.mjs';

const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,a+' != '+b);

test('all ten canonical clips and original terminal times',()=>{
  assert.deepEqual(ACTIONS.map(x=>x.frames),[600,120,146,204,120,75,60,72,60,75]);
  assert.equal(new Set(ACTIONS.map(x=>x.clip)).size,10);
  const d=new ClipDeck();assert.equal(d.snapshot().id,'dance');assert.equal(d.snapshot().duration,20);
  d.seek(20);assert.equal(d.snapshot().time,20);d.setPlaying(true);assert.equal(d.snapshot().time,0);
});

test('mid-0.22s blend and interruption preserve normalized live weights',()=>{
  const d=new ClipDeck();
  d.select('walk');
  d.tick(FADE_SECONDS/2); near(d.snapshot().time,FADE_SECONDS/2);
  const h=d.snapshot().layers;near(h.dance.weight,.5);near(h.walk.weight,.5);
  d.select('run');near(d.snapshot().layers.dance.weight,.5);near(d.snapshot().layers.walk.weight,.5);
  d.tick(FADE_SECONDS/2);near(Object.values(d.snapshot().layers).reduce((q,r)=>q+r.weight,0),1);
  d.tick(FADE_SECONDS/2+.001);
  assert.deepEqual(Object.keys(d.snapshot().layers),['run']);near(d.snapshot().layers.run.weight,1);
});

test('pause freezes fade and motion; speed controls actual timeline and no phantom end frame',()=>{
  const d=new ClipDeck(); d.select('walk-stop');d.tick(.10);
  const p=d.snapshot().blendLeft;d.setPlaying(false);d.tick(.25);
  near(d.snapshot().blendLeft,p);near(d.snapshot().time,.1);
  d.setSpeed(2);d.setPlaying(true);d.tick(.05);
  near(d.snapshot().time,.20);near(d.snapshot().blendLeft,p-.05);
  d.seek(2.5);near(d.snapshot().time,2.5);d.tick(.10);
  near(d.snapshot().time,2.5); assert.equal(d.snapshot().playing,false);
});

test('repeat keeps unwrapped physical cycle counter and exposes distinct right endpoint',()=>{
  const d=new ClipDeck();d.select('run');d.tick(.24);d.seek(2.4);
  near(d.snapshot().time,2.4);d.tick(.10);
  near(d.snapshot().time,.1);assert.equal(d.snapshot().layers.run.cycles,1);
});

test('demo follows the prescribed real order, returns to Idle and stops chain on manual selection',()=>{
  const d=new ClipDeck();d.toggleDemo(true);
  for (const id of DEMO_CHAIN) {
    const q=d.snapshot();assert.equal(q.id,id);d.seek(q.duration-.03);d.tick(.04);d.tick(.23);
  }
  assert.equal(d.snapshot().id,'idle');assert.equal(d.snapshot().demo,false);d.toggleDemo(true);
  d.select('bow');assert.equal(d.snapshot().demo,false);
});
