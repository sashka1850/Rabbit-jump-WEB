import test from 'node:test';
import assert from 'node:assert/strict';
import {CONFIG,createGame,step,startCharge,releaseCharge,launchVelocity} from '../src/mechanics.mjs';
function live(){const g=createGame();g.status='playing';return g;}
function advance(g,t){for(let i=0;i<Math.round(t/.02);i++)step(g);}
test('charge reaches 7 after 2.4s, reverses and returns to 1',()=>{
  const g=live();assert(startCharge(g));advance(g,2.4);assert.equal(g.charge,7);assert.equal(g.increasing,false);
  advance(g,2.4);assert.equal(g.charge,1);assert.equal(g.increasing,true);
});
test('launch formula matches scene mass, normalized direction and impulse scale',()=>{
  const v=launchVelocity(7);assert(Math.abs(v.x-6.481482134974825)<.00001);
  assert.equal(v.x,v.y);assert.equal(launchVelocity(1).x,launchVelocity(2.5).x);
});
test('no airborne extra jumps and movement follows semi-implicit gravity',()=>{
  const g=live();startCharge(g);advance(g,1.5);const v=launchVelocity(g.charge);releaseCharge(g);step(g);
  assert.equal(g.support,null);assert(!startCharge(g));
  assert(Math.abs(g.vy-(v.y-9.81*.02))<1e-10);
  assert(Math.abs(g.x-(.65+v.x*.02))<1e-10);
});
test('rider follows carriage, launch speed independent of carriage direction',()=>{
  for(const phase of [.2,3]){
    const g=live();g.support=1;g.x=6;g.y=.25;g.phase[0]=phase;
    const relative=g.x-g.platforms[1].x;step(g);
    assert(Math.abs(g.x-g.platforms[1].x-relative)<1e-10);
    g.charge=5;g.queued=true;step(g);assert.equal(g.vx,launchVelocity(5).x);
  }
});
test('pause freezes player, clocks, platforms and queued input',()=>{
  const g=live();startCharge(g);advance(g,.5);g.status='paused';
  const before=JSON.stringify({...g,events:[]});advance(g,5);assert.equal(JSON.stringify(g),before);
});
test('button leaves first trolley unaffected and doubles only second phase',()=>{
  const a=live(),b=live();b.boost=true;advance(a,1);advance(b,1);
  assert.equal(a.platforms[1].x,b.platforms[1].x);
  assert(Math.abs(b.phase[1]-a.phase[1]*2)<1e-10);
  const g=live();g.support=2;g.x=12.2;g.y=.45;step(g);assert(!g.boost);
  g.x=12.2+2.42*.65;step(g);assert(g.boost);
});
test('high-speed downward crossing lands; ascending player passes through underside',()=>{
  const g=live();g.support=null;g.x=12;g.y=.55;g.vx=2;g.vy=-20;step(g);assert.equal(g.support,2);assert.equal(g.y,.45);
  const h=live();h.support=null;h.x=12;h.y=.4;h.vy=8;step(h);assert.equal(h.support,null);
});
test('fall ends run and final island completes it',()=>{
  const g=live();g.support=null;g.y=-8;g.vy=-1;step(g);assert.equal(g.status,'failed');
  const h=live();h.support=4;h.x=26.3;step(h);assert.equal(h.status,'won');
});
