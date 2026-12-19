import {strict as assert} from 'node:assert';
import {test} from 'node:test';
import {beginVisualJump,sampleFlight,inPlaceTracks} from '../src/rabbit-motion.mjs';
import {launchVelocity} from '../src/mechanics.mjs';
test('launch force selects the corresponding authored jump',()=>{
  for(const [force,name] of [[2.5,'JumpShort'],[4.4,'JumpMedium'],[6.1,'JumpPower']]){
    assert.equal(beginVisualJump(launchVelocity(force).x).key,name);
  }
});
test('animation reaches contact only when the simulation lands',()=>{
  const j={v:5},meta={takeoff:.17,contact:1.17};
  assert.equal(sampleFlight(j,5,meta),.17);
  assert(Math.abs(sampleFlight(j,0,meta)-.67)<1e-8);
  assert(sampleFlight(j,-12,meta)<meta.contact);
});
test('removes root translation, not animated skeleton or facial poses',()=>{
  assert.deepEqual(inPlaceTracks(['Root.position','Root.quaternion','Hips.position','Rabbit.morphTargetInfluences'].map(name=>({name}))).map(t=>t.name),['Root.quaternion','Hips.position','Rabbit.morphTargetInfluences']);
});
