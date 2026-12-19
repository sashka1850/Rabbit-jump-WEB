import {createGame,startCharge,releaseCharge,step} from '../src/mechanics.mjs';
import assert from 'node:assert/strict';
const advance=(g,t)=>{for(let i=0;i<Math.round(t/.02);i++)step(g);};
let game=createGame();game.status='playing';
const plan=[];
for(const target of [{id:1,x:6},{id:2,x:12.15},{id:2,x:13.773,boost:true},{id:3,x:20},{id:4,x:26.3}]){
 const choices=[];
 for(let wait=0;wait<=2.4;wait+=.2){
  for(let hold=.02;hold<=2.4;hold+=.04){
   const g=structuredClone(game);
   advance(g,wait);if(!startCharge(g))continue;advance(g,hold);releaseCharge(g);step(g);
   for(let j=0;j<125&&g.support===null&&g.status==='playing';j++)step(g);
   if(g.support===target.id&&(!target.boost||g.boost)){
     const ideal=target.id===1||target.id===3?g.platforms[target.id].x:target.x;
     choices.push({g,wait,hold,score:Math.abs(g.x-ideal)+wait*.04});
   }
  }
 }
 assert(choices.length,'unreachable '+JSON.stringify(target));
 choices.sort((a,b)=>a.score-b.score);
 const {g,wait,hold}=choices[0];
 plan.push({wait:+wait.toFixed(2),hold:+hold.toFixed(2),land:g.support,x:g.x,boost:g.boost});
 game=g;
}
assert.equal(game.status,'won');
console.log(JSON.stringify(plan,null,2));
export {plan};
