import test from 'node:test';
import assert from 'node:assert/strict';
import { signedVelocity } from '../root-motion.mjs';

test('slope of real signed segment, not centered sampling across key boundary',()=>{
 const times=[0,.4,.433333333,.466666666,.5];
 const p=[0,1,0,0,1,.61,0,1,.651,0,1,.708333333,0,1,.725];
 const out=signedVelocity(times,p,.44);
 assert.equal(out[0],0);
 assert.ok(Math.abs(out[2]-1.72)<1e-7);
 assert.ok(Math.abs(signedVelocity(times,p,.5)[2]-.5)<1e-7);
});
test('an exactly held brake endpoint has zero instantaneous world velocity',()=>{
 assert.deepEqual(signedVelocity([0,.9,1],[.02,1,0,.1,1,2,.1,1,2],1),[0,0,0]);
});
