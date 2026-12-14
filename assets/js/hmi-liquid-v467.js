// Each pump is one directed transfer. Debit and credit share the same litres,
// even when parallel branches compete for the last liquid or free capacity.
window.HmiLiquid=(()=>{
  const capacity=t=>Number(t.capacityL)>0?Number(t.capacityL):1000;
  const clip=n=>Math.max(0,Math.min(1,n));
  function volume(t){
    return capacity(t)*clip((t.analogValue-t.analogMin)/(t.analogMax-t.analogMin||1));
  }
  function plan(elements,dt,read,direct){
    const tanks=new Map(),pumps=new Map(),edges=[],dry=new Set(),rates=new Map();
    for(const t of elements.filter(HmiProcesses.vertical)){
      const active=t.processEnabled!==false&&t.analogMode==='process'&&!(t.type==='tank'&&t.tankMode==='manual');
      const level=volume(t),cap=capacity(t);
      const entry={t,active,level,cap,incoming:0,outgoing:0,delta:0,fill:0,drain:0,spill:0};
      tanks.set(t,entry);
      const links=t.liquidPorts||{};
      for(const side of ['fill','drain']){
        const fill=side==='fill';
        const keys=fill?['supply','supply2']:['discharge','discharge2'];
        const gate=links[fill?'inlet':'outlet'];
        const valve=elements.find(e=>e.id===gate&&['valve','analog-valve'].includes(e.type));
        const opening=!active?0:!gate?1:valve&&!(t.type==='tank'&&valve.type==='analog-valve')?read(valve):0;
        const legacy=cap*(fill?t.fillSpeed:t.drainSpeed)/Math.abs(t.analogMax-t.analogMin||1);
        const ids=[...new Set(keys.map(k=>links[k]).filter(Boolean))];
        if(!ids.length){
          const fraction=gate?opening:active?direct(t,side):0;
          if(fraction>0)edges.push({[fill?'to':'from']:entry,rate:fraction,nominal:legacy});
          continue;
        }
        for(const id of ids){
          const pump=elements.find(e=>e.id===id&&['pump','analog-pump'].includes(e.type));
          if(!pump)continue;
          if(!pumps.has(pump))pumps.set(pump,{pump,rate:read(pump)});
          const edge=pumps.get(pump),end=fill?'to':'from';
          if(edge[end]||(t.type==='tank'&&pump.type==='analog-pump'))edge.rate=0;
          edge[end]=entry;
          edge.rate*=opening;
          if(!fill||edge.nominal==null)edge.nominal=legacy;
          if(!fill&&active&&level<=1e-8&&read(pump)>0){dry.add(pump);entry.dry=true;}
        }
      }
    }
    for(const edge of pumps.values()){
      if(edge.pump.flowLpm>0)edge.nominal=edge.pump.flowLpm/60;
      if(edge.to===edge.from||dry.has(edge.pump))edge.rate=0;
      edges.push(edge);
    }
    for(const e of edges){
      e.request=Math.max(0,e.nominal*e.rate*dt)||0;
      if(e.from)e.from.outgoing+=e.request;
      if(e.to)e.to.incoming+=e.request;
    }
    for(const e of edges){
      const {from,to}=e;
      const supply=from&&from.outgoing?clip(from.level/from.outgoing):1;
      const room=to&&to.incoming&&!to.t.overflow?clip((to.cap-to.level)/to.incoming):1;
      const amount=e.request*Math.min(supply,room);
      const rate=e.request?e.rate*amount/e.request:0;
      if(e.pump)rates.set(e.pump,rate);
      if(from){from.delta-=amount;from.drain+=rate;}
      if(to){to.delta+=amount;to.fill+=rate;}
    }
    for(const q of tanks.values())q.spill=Math.max(0,q.level+q.delta-q.cap);
    return {tanks,rates,dry};
  }
  function apply(result){
    for(const q of result.tanks.values()){
      if(!q.active)continue;
      const t=q.t,f=clip((q.level+q.delta)/q.cap);
      t.analogValue=t.analogMin+f*(t.analogMax-t.analogMin);
      t.level=f*100;
    }
  }
  return {capacity,volume,plan,apply};
})();
