export const CONFIG=Object.freeze({
  minimum:1, maximum:7, increase:2.5, decrease:2.5, minimumJump:2.5,
  mass:.53999996, gravity:9.81, impulseScale:.7071068, fixedStep:.02,
  radius:.19, modelScale:.65
});
export const ROUTE=[
  {id:0,kind:'island',center:0,y:0,width:6.6*.65},
  {id:1,kind:'cart',center:6,y:.25,width:4.4*.65,travel:.95,period:6},
  {id:2,kind:'switch',center:12.2,y:.45,width:8.4*.65},
  {id:3,kind:'cart',center:20,y:.65,width:4.4*.65,travel:1.05,period:6},
  {id:4,kind:'island',center:26.3,y:.85,width:6.6*.65}
];
export function launchVelocity(charge){
  const force=Math.max(CONFIG.minimumJump,Math.min(CONFIG.maximum,charge));
  const component=force*CONFIG.impulseScale/CONFIG.mass/Math.sqrt(2);
  return {x:component,y:component};
}
export function createGame(){
  return {
    x:.65,y:0,vx:0,vy:0,previousX:.65,previousY:0,support:0,
    charge:1,increasing:true,charging:false,queued:false,status:'ready',
    clock:0,boost:false,phase:[0,0],furthest:0,jumps:0,landedAt:-10,
    platforms:ROUTE.map(p=>({...p,x:p.center,oldX:p.center})),
    events:[]
  };
}
export function resetCharge(g){
  g.charge=1;g.charging=false;g.increasing=true;g.queued=false;
}
export function startCharge(g){
  if(g.status==='playing'&&g.support!==null&&!g.charging){g.charging=true;return true;}
  return false;
}
export function releaseCharge(g){
  if(g.status==='playing'&&g.charging){g.charging=false;g.queued=true;return true;}
  return false;
}
export function step(g,dt=CONFIG.fixedStep){
  g.events=[];
  if(g.status!=='playing')return;
  g.previousX=g.x;g.previousY=g.y;g.clock+=dt;
  g.phase[0]+=dt;g.phase[1]+=dt*(g.boost?2:1);
  for(const p of g.platforms){
    p.oldX=p.x;
    if(p.travel)p.x=p.center+p.travel*Math.sin(g.phase[p.id===1?0:1]*Math.PI*2/p.period);
  }
  if(g.support!==null){
    const p=g.platforms[g.support];
    g.x+=p.x-p.oldX;g.y=p.y;
    if(g.charging){
      const target=g.increasing?CONFIG.maximum:CONFIG.minimum;
      const speed=g.increasing?CONFIG.increase:CONFIG.decrease;
      g.charge=g.increasing?Math.min(target,g.charge+dt*speed):Math.max(target,g.charge-dt*speed);
      if(Math.abs(g.charge-target)<1e-8){g.charge=target;g.increasing=!g.increasing;}
    }
    if(g.queued){
      const v=launchVelocity(g.charge);
      g.vx=v.x;g.vy=v.y;g.support=null;g.jumps++;
      g.events.push('jump');resetCharge(g);
    }
  }
  if(g.support===null){
    const ox=g.x,oy=g.y;
    // Semi-implicit Euler matches the Unity fixed update/Box2D gravity ordering.
    g.vy-=CONFIG.gravity*dt;
    g.x+=g.vx*dt;g.y+=g.vy*dt;
    if(g.vy<=0){
      const surfaces=[];
      for(const p of g.platforms){
        if(oy>=p.y-1e-7&&g.y<=p.y){
          const alpha=(oy-p.y)/(oy-g.y||1);
          const px=p.oldX+(p.x-p.oldX)*alpha;
          const x=ox+(g.x-ox)*alpha;
          if(x+CONFIG.radius>px-p.width/2&&x-CONFIG.radius<px+p.width/2)
            surfaces.push({p,alpha,x});
        }
      }
      surfaces.sort((a,b)=>a.alpha-b.alpha);
      if(surfaces.length){
        const {p,alpha,x}=surfaces[0];
        g.x=x+(p.x-p.oldX)*(1-alpha);
        g.y=p.y;g.vx=g.vy=0;g.support=p.id;g.landedAt=g.clock;
        g.furthest=Math.max(g.furthest,p.id);
        resetCharge(g);g.events.push('land');
      }
    }
    if(g.y<-8){
      g.status='failed';resetCharge(g);g.events.push('fall');
    }
  }
  // The press is reached only by landing on it, leaving the adjacent ground safe.
  const buttonX=ROUTE[2].center+2.42*CONFIG.modelScale;
  if(g.support===2&&Math.abs(g.x-buttonX)<.7*CONFIG.modelScale+CONFIG.radius&&!g.boost){
    g.boost=true;g.events.push('boost');
  }
  if(g.support===4){
    g.status='won';resetCharge(g);g.events.push('win');
  }
}
