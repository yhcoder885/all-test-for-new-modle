import assert from 'node:assert/strict';
import test from 'node:test';
import { framePlan, stageSize, clipTimeIsValid, cameraSequence, viewRect } from './capture_dance.mjs';

test('final uses all and only 450 native samples, one frame apart from t0', () => {
  const p=framePlan({count:450});
  assert.equal(p.length,450); assert.deepEqual(p.slice(0,2),[0,1]); assert.equal(p.at(-1),449);
  assert.ok(clipTimeIsValid(0,14.966666221618652,450,false));
  assert.ok(!clipTimeIsValid(1/30,15,450,false));
  assert.ok(!clipTimeIsValid(0,14,450,false));
  assert.throws(()=>framePlan({count:419}),/420/);
  assert.throws(()=>framePlan({count:481}),/480/);
});
test('fixture requires real strictly increasing in-clip sample positions', () => {
  assert.deepEqual(framePlan({count:342, fixture:true, samples:[0,60,341]}),[0,60,341]);
  assert.throws(()=>framePlan({count:342, fixture:true, samples:[0,60,60]}),/increasing/);
  assert.throws(()=>framePlan({count:342, fixture:true, samples:[0,342]}),/range/);
  assert.throws(()=>framePlan({count:450, samples:[0,2]}),/fixture/);
  assert.ok(clipTimeIsValid(1/30,11.4,342,true));
});
test('four viewports cover genuine 1920×1080 without changing aspect/handedness', () => {
  assert.deepEqual(stageSize,[1920,1080]);
  assert.deepEqual(cameraSequence,['front','left45','left90','back']);
  assert.deepEqual(cameraSequence.map(viewRect),[[0,540,960,540],[960,540,960,540],[0,0,960,540],[960,0,960,540]]);
});

test('a merely relabeled old body layer with new eye cues cannot pass export motion gate', async () => {
  const {isStarlightBody}=await import('./capture_dance.mjs');
  const good={turn_phrase_heading_delta_abs:363,hip_span_xz_m:[.28,.071],
    left_step_range_xz_m:.38,right_step_range_xz_m:.35,wrist_y_span_m:[.57,.65],ankle_y_span_m:[.06,.055]};
  assert.equal(isStarlightBody(good),true);
  assert.equal(isStarlightBody({...good,turn_phrase_heading_delta_abs:0,hip_span_xz_m:[0,0]}),false);
  assert.equal(isStarlightBody({...good,turn_phrase_heading_delta_abs:714}),false);
});

test('Round 26.5 WIP has eight unique poses and two distinct synchronized checks only',async()=>{
  const {makeWipPlan}=await import('./capture_dance.mjs');
  const hero=Array.from({length:8},(_,frame)=>({frame,view:'front',title:'real sample'}));
  const result=makeWipPlan({hero,checks:[{frame:2,title:'turn'},{frame:20,title:'step'}]},450);
  assert.deepEqual(result.frames,[0,1,2,3,4,5,6,7,20]);
  assert.throws(()=>makeWipPlan({hero,checks:[{frame:2,title:'a'},{frame:2,title:'b'}]},450),/distinct synchronized/);
  assert.throws(()=>makeWipPlan({hero:hero.slice(1),checks:[{frame:2,title:'a'},{frame:3,title:'b'}]},450),/8 unique/);
});

test('preview priority cannot skip/repeat frames or alter official chronology',async()=>{
  const {prioritizedPhaseOrder}=await import('./capture_dance.mjs');
  assert.deepEqual(prioritizedPhaseOrder([0,1,2,3,4,5], '4-5,1'),[4,5,1,0,2,3]);
  assert.throws(()=>prioritizedPhaseOrder([0,1,2,3,4], '1-3,2-4'),/overlap/);
  assert.throws(()=>prioritizedPhaseOrder([0,1,2,3,4], '3-7'),/outside/);
  assert.throws(()=>prioritizedPhaseOrder([0,1,2,3,4], '4-3'),/invalid/);
});
