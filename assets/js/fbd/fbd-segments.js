// Visual routes only. The wiring service owns the electrical endpoints.
window.FBDRoutes = (function(){
  'use strict';
  const svg = document.getElementById('wires');
  const routes = new WeakMap();
  const same = (a,b) => Math.abs(a-b)<.05;
  function compact(points){
    const out=[];
    for(const p of points){
      const b=out.at(-1), a=out.at(-2);
      if(b && same(b.x,p.x) && same(b.y,p.y)) continue;
      if(a && ['x','y'].some(k=>same(a[k],b[k]) && same(b[k],p[k]))) out.pop();
      out.push(p);
    }
    return out;
  }
  function route(start,end,bends){
    if(!bends.length){
      const x=(start.x+end.x)/2;
      return compact([start,{x,y:start.y},{x,y:end.y},end]);
    }
    const points=[start];
    for(const p of [...bends,end]) points.push({x:p.x,y:points.at(-1).y},p);
    return compact(points);
  }
  function bind(conn,start,end){
    routes.set(conn.path,route(start,end,conn.bends));
  }
  function segmentAt(pts,p){
    let best=Infinity,index=-1;
    for(let i=0;i<pts.length-1;i++){
      const a=pts[i],b=pts[i+1];
      const d=k=>Math.max(Math.min(a[k],b[k])-p[k],p[k]-Math.max(a[k],b[k]),0);
      const dist=Math.hypot(d('x'),d('y'));
      if(dist<best || (dist===best && same(a.y,b.y))){best=dist;index=i;}
    }
    return index;
  }
  function connectInput(conn,input,event){
    let pts=routes.get(conn.path);
    if(!pts || pts.length<2 || connections.some(c=>c.to===input)) return;
    const analog=window.SimuPLCFBDAnalog;
    const source=nodes.find(n=>n.output===conn.from||n.outputs?.includes(conn.from));
    const target=nodes.find(n=>n.inputs?.includes(input));
    if(!source || !target || (analog && analog.isAnalogSource(source)!==analog.isAnalogType(target.type))) return;
    const p=clientToWorkspace(event.clientX,event.clientY);
    let i=segmentAt(pts,p);
    if(i+2<pts.length && same(pts[i].x,pts[i+1].x) && Math.abs(pts[i+1].y-p.y)*scale<2) i++;
    // A shared trunk may intercept the tap on a T. Prefer the horizontal
    // arm at that point, but only among conductors of this exact output.
    if(BranchRoutes.axis(pts[i],pts[i+1])==='x'){
      const x=pts[i].x;
      outer: for(const other of connections){
        if(other.from!==conn.from || other.mode==='label') continue;
        const points=routes.get(other.path);
        if(!points) continue;
        for(let j=0;j<points.length-1;j++){
          const a=points[j],b=points[j+1];
          if(same(a.y,b.y) && Math.abs(a.y-p.y)*scale<3 &&
             x>=Math.min(a.x,b.x)-.1 && x<=Math.max(a.x,b.x)+.1){
            pts=points;i=j;p.x=x;break outer;
          }
        }
      }
    }
    const path=BranchRoutes.branch(pts,i,p,terminalEdge(input),-1,24);
    const added=SimuPLCFBDWiring.create(conn.from,input);
    if(!added) return;
    added.bends=compact(path).slice(1,-1);
    SimuPLCFBDWiring.cancelPending();
    renderConnection(added);
    if(typeof pushHistory==="function") pushHistory("crear derivación");
  }
  function startDrag(conn,ev){
    const pts=routes.get(conn.path);
    if(!pts || pts.length<2) return;
    // Selection rebuilds the SVG path. Capture on its stable parent instead.
    svg.setPointerCapture(ev.pointerId);
    const first=ev;
    const i=segmentAt(pts,clientToWorkspace(first.clientX,first.clientY));
    const axis=same(pts[i].x,pts[i+1].x)?'x':'y', key=axis==='x'?'clientX':'clientY';
    const listeners=new AbortController(), moving=[], guides=[];
    for(const wire of connections){
      if(wire.mode==='label'||wire.from!==conn.from) continue;
      const points=routes.get(wire.path);
      if(!points) continue;
      for(let j=0;j<points.length-1;j++){
        if(BranchRoutes.axis(points[j],points[j+1])!==axis) continue;
        if(BranchRoutes.overlap(pts[i],pts[i+1],points[j],points[j+1])){
          moving.push({wire,points,j,original:wire.bends});
          for(const neighbor of [points[j-1],points[j+2]]) if(neighbor) guides.push(neighbor[axis]);
          break;
        }
        guides.push(points[j][axis]);
      }
    }
    let moved=false, frame=0, delta=0;
    function valid(){return !simulation && connections.includes(conn) && conn.selected && conn.mode!=='label';}
    function paint(){
      frame=0;
      if(!valid()) return;
      const raw=pts[i][axis]+delta;
      let value=raw,tolerance=6/scale;
      for(const coordinate of guides){
        const distance=Math.abs(raw-coordinate);
        if(distance<tolerance){value=coordinate;tolerance=distance;}
      }
      for(const {wire,points,j,original} of moving){
        if(!connections.includes(wire)) continue;
        wire.bends=Math.abs(delta)<.5?original:compact(BranchRoutes.shift(points,j,value,24)).slice(1,-1);
        renderConnection(wire);
      }
    }
    function move(e){
      if(e.pointerId!==ev.pointerId) return;
      if(!valid()) return cancel();
      const diff=e[key]-first[key];
      if(!moved && Math.abs(diff)<4) return;
      moved=true;
      delta=diff/scale;
      if(e.cancelable) e.preventDefault();
      e.stopPropagation();
      if(!frame) frame=requestAnimationFrame(paint);
    }
    function stop(){
      listeners.abort();
      cancelAnimationFrame(frame);
    }
    function cancel(){
      stop();
      if(moved) for(const {wire,original} of moving){
        if(!connections.includes(wire)) continue;
        wire.bends=original;
        renderConnection(wire);
      }
    }
    function finish(){
      if(!valid()) return cancel();
      stop();
      if(moved) paint();
    }
    const listen=(event,fn)=>window.addEventListener(event,fn,{capture:true,passive:false,signal:listeners.signal});
    listen('pointermove',move);
    listen('pointerup',e=>{if(e.pointerId===ev.pointerId) finish();});
    listen('pointercancel',cancel);
    listen('pointerdown',cancel);
    listen('blur',cancel);
    listen('keydown',e=>{if(e.key==='Escape') cancel();});
  }

  // One pass per redraw, independent of signal updates and SVG insertion order.
  // Follow only the shared prefix. A later crossing is not a branch.
  function branchPoint(a,b){
    const near=(u,v)=>Math.abs(u-v)<=2.5;
    for(let i=1;i<Math.min(a.length,b.length);i++){
      const p=a[i-1], q=a[i], r=b[i];
      if(near(q.x,r.x) && near(q.y,r.y)) continue;
      const axis=same(p.x,q.x)?'y':'x', fixed=axis==='x'?'y':'x';
      if(!near(p[fixed],r[fixed]) || (q[axis]-p[axis])*(r[axis]-p[axis])<=0)
        return i>1?p:null;
      return Math.abs(q[axis]-p[axis])<Math.abs(r[axis]-p[axis])?q:r;
    }
    return null;
  }
  const dots=document.createElementNS(svg.namespaceURI,'g');
  dots.dataset.layer='junctions';
  dots.style.pointerEvents='none';
  let branches=[];
  function paintDots(){
    const colors=new Map();
    for(const {dot,paths} of branches){
      const path=paths.find(p=>p.classList.contains('selected')) || paths[0];
      if(!colors.has(path)) colors.set(path,getComputedStyle(path).stroke);
      dot.style.setProperty('fill',colors.get(path),'important');
    }
  }
  function drawDots(wires){
    const groups=new Map();
    branches=[];
    dots.replaceChildren();
    for(const {from,path} of wires){
      if(!groups.has(from)) groups.set(from,[]);
      groups.get(from).push(path);
    }
    for(const paths of groups.values()){
      if(paths.length<2) continue;
      const points=[];
      for(const [i,path] of paths.entries()){
        signals.observe(path,{attributes:true,attributeFilter:['class']});
        for(let j=0;j<i;j++){
          const p=branchPoint(routes.get(path),routes.get(paths[j]));
          if(!p) continue;
          let entry=points.find(e=>Math.hypot(e.x-p.x,e.y-p.y)<=2.5);
          if(!entry){
            const dot=document.createElementNS(svg.namespaceURI,'circle');
            dot.setAttribute('class','junction-dot');
            dot.setAttribute('r',11);
            dot.setAttribute('cx',p.x);
            dot.setAttribute('cy',p.y);
            dot.style.setProperty('stroke','none','important');
            dots.append(dot);
            entry={...p,dot,paths:[]};
            points.push(entry);
            branches.push(entry);
          }
          for(const wire of [path,paths[j]]) if(!entry.paths.includes(wire)) entry.paths.push(wire);
        }
      }
    }
    svg.append(dots);
    paintDots();
  }
  window.addEventListener('editor-theme',()=>requestAnimationFrame(paintDots));
  const crests=new WeakMap();
  const signals=new MutationObserver(records=>{for(const r of records) sync(r.target); paintDots();});
  function sync(path){
    const crest=crests.get(path);
    if(!crest) return;
    const cls=path.getAttribute("class")+" fbd-crest";
    if(crest.getAttribute("class")!==cls) crest.setAttribute("class",cls);
  }
  const prefsKey='simuplc_control_editor_preferences_v1';
  function readBridges(){
    try{return JSON.parse(localStorage.getItem(prefsKey))?.wireBridges!==false;}
    catch{return true;}
  }
  let bridges=readBridges();
  window.addEventListener('lsfull:storage',event=>{
    if(event.detail.key!==prefsKey)return;
    const next=readBridges();
    if(next===bridges)return;
    bridges=next;
    if(!pending)pending=requestAnimationFrame(()=>{pending=0;decorate();});
  });
  function decorate(){
    signals.disconnect();
    svg.querySelectorAll('.fbd-crest,.fbd-outline').forEach(el=>el.remove());
    const wires=connections.filter(c=>c.mode!=='label' && c.path?.isConnected && routes.has(c.path));
    const vertical=[];
    if(bridges) for(const c of wires){
      const pts=routes.get(c.path);
      for(let i=1;i<pts.length;i++){
        const a=pts[i-1],b=pts[i];
        if(same(a.x,b.x)) vertical.push({x:a.x,top:Math.min(a.y,b.y),bottom:Math.max(a.y,b.y),c});
      }
    }
    vertical.sort((a,b)=>a.x-b.x);
    for(const c of wires){
      const pts=routes.get(c.path);
      if(!pts.length) continue;
      let d='M'+pts[0].x+','+pts[0].y, arcs='';
      for(let i=1;i<pts.length;i++){
        const a=pts[i-1],b=pts[i], y=a.y;
        if(bridges && same(y,b.y)){
          const dir=Math.sign(b.x-a.x), r=Math.max(14,Math.min(26,10/scale));
          // Only interior crossings bridge. Shared prefixes and T endpoints
          // are handled by drawDots, even on branches of the same output.
          const hits=vertical.filter(v=>v.c!==c &&
            y>v.top+r && y<v.bottom-r && v.x>Math.min(a.x,b.x)+r && v.x<Math.max(a.x,b.x)-r);
          if(dir<0) hits.reverse();
          let last=a.x-dir*r;
          for(const {x} of hits){
            if(Math.abs(x-last)<2*r) continue;
            const arc=(x-dir*r)+','+y+' a'+r+','+r+' 0 0 '+(dir>0?1:0)+' '+(2*r*dir)+',0';
            arcs+='M'+arc;
            d+=' L'+arc;
            last=x;
          }
        }
        d+=' L'+b.x+','+b.y;
      }
      c.path.setAttribute('d',d);
      c.hit.setAttribute('d',d);
      if(c.selected){
        const outline=document.createElementNS(svg.namespaceURI,'path');
        outline.setAttribute('class','fbd-outline');
        outline.setAttribute('d',d);
        c.path.before(outline);
      }
      crests.delete(c.path);
      if(arcs){
        const crest=document.createElementNS(svg.namespaceURI,'path');
        crest.setAttribute('d',arcs);
        crests.set(c.path,crest);
        signals.observe(c.path,{attributes:true,attributeFilter:['class']});
        sync(c.path);
        svg.append(crest);
      }
    }
    const labels=connections.filter(c=>c.mode==='label'&&c.srcBranch?.path.isConnected && routes.has(c.srcBranch.path))
      .map(c=>({from:c.from,path:c.srcBranch.path}));
    drawDots(wires.concat(labels));
  }
  let pending=0;
  new MutationObserver(records=>{
    if(pending || !records.some(r=>[...r.addedNodes,...r.removedNodes].some(n=>n.classList?.contains('wire-hit')))) return;
    pending=requestAnimationFrame(()=>{pending=0;decorate();});
  }).observe(svg,{childList:true});
  function label(path,points){
    routes.set(path,compact(points));
    if(!pending) pending=requestAnimationFrame(()=>{pending=0;decorate();});
  }
  return {bind,startDrag,connectInput,label};
})();
