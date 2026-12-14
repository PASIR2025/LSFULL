import assert from 'node:assert/strict';
globalThis.window=globalThis;
globalThis.HmiProcesses={vertical:t=>t.type==='tank'};
await import('../../assets/js/hmi-liquid-v467.js');
function tank(capacityL,level,liquidPorts){
  return {type:'tank',capacityL,level,liquidPorts,analogMode:'process',analogMin:0,analogMax:100,analogValue:level,fillSpeed:10,drainSpeed:10};
}
const a=tank(1000,100,{discharge:'p',discharge2:'q'});
const b=tank(2000,0,{supply:'p',supply2:'q'});
const p={id:'p',type:'pump',flowLpm:3000,rate:1},q={...p,id:'q'};
const v={id:'v',type:'valve',rate:0};
const step=(dt=1,items=[b,p,a,q,v])=>{
  const result=HmiLiquid.plan(items,dt,e=>e.rate,()=>0);
  HmiLiquid.apply(result);
  return result;
};
const near=(x,y)=>assert(Math.abs(x-y)<1e-6,x+' != '+y);
a.liquidPorts.outlet='v';
step();near(a.level,100);near(b.level,0);
v.rate=.5;
step();near(a.level,95);near(b.level,2.5);
v.rate=1;
q.rate=0;
step();near(a.level,90);near(b.level,5);
q.rate=1;
for(let i=0;i<12;i++){
  step(1.21);
  near(HmiLiquid.volume(a)+HmiLiquid.volume(b),1000);
}
near(a.level,0);near(b.level,50);
assert.equal(step().dry.size,2);
near(b.level,50);
a.analogValue=100;b.analogValue=99;
step();near(a.level,98);near(b.level,100);
step();near(a.level,98);
b.overflow=true;
near(step().tanks.get(b).spill,100);
near(a.level,88);
b.analogValue=0;
step(1,[p,b,q]);near(b.level,5);
const c=tank(100,0,{supply:'p'});
const d=tank(1000,1,{discharge:'p'});
step(1,[c,d,p]);near(c.level,10);near(d.level,0);
step(1,[p,d,c]);near(c.level,10);
console.log('OK: conservation, two pumps, valve, empty suction, full tank, overflow and unconnected intake');
