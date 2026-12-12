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
      if(dist<best){best=dist;index=i;}
    }
    return index;
  }
  function shifted(pts,i,axis,delta){
    const a=pts[i],b=pts[i+1];
    let value=a[axis]+delta;
    // Snap back to either adjoining run, eliminating redundant elbows.
    let tolerance=6/scale;
    for(const neighbor of [pts[i-1],pts[i+2]]){
      if(!neighbor) continue;
      const distance=Math.abs(neighbor[axis]-value);
      if(distance<tolerance){
        value=neighbor[axis];
        tolerance=distance;
      }
    }
    const before=pts.slice(0,i), after=pts.slice(i+2);
    // Short leads keep horizontal pin exits clear of the block.
    const lead=Math.sign(b.x-a.x)*Math.min(24,Math.abs(b.x-a.x)/4);
    const u={...a,[axis]:value}, v={...b,[axis]:value};
    if(!before.length){
      before.push(a);
      if(axis==='y'){u.x+=lead;before.push({x:u.x,y:a.y});}
    }
    if(!after.length){
      after.push(b);
      if(axis==='y'){v.x-=lead;after.unshift({x:v.x,y:b.y});}
    }
    return compact([...before,u,v,...after]).slice(1,-1);
  }
  function startDrag(conn,ev){
    const pts=routes.get(conn.path);
    if(!pts || pts.length<2) return;
    // Selection rebuilds the SVG path. Capture on its stable parent instead.
    svg.setPointerCapture(ev.pointerId);
    const first=ev;
    const i=segmentAt(pts,clientToWorkspace(first.clientX,first.clientY));
    const axis=same(pts[i].x,pts[i+1].x)?'x':'y', key=axis==='x'?'clientX':'clientY';
    const original=conn.bends, listeners=new AbortController();
    let moved=false, frame=0, delta=0;
    function valid(){return !simulation && connections.includes(conn) && conn.selected && conn.mode!=='label';}
    function paint(){
      frame=0;
      if(!valid()) return;
      conn.bends=Math.abs(delta)<.5?original:shifted(pts,i,axis,delta);
      renderConnection(conn);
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
      if(moved && connections.includes(conn)){
        conn.bends=original;
        renderConnection(conn);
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
  const crests=new WeakMap();
  const signals=new MutationObserver(records=>{for(const r of records) sync(r.target);});
  function sync(path){
    const crest=crests.get(path);
    if(!crest) return;
    const cls=path.getAttribute("class")+" fbd-crest";
    if(crest.getAttribute("class")!==cls) crest.setAttribute("class",cls);
  }
  function decorate(){
    signals.disconnect();
    svg.querySelectorAll('.fbd-crest,.fbd-outline').forEach(el=>el.remove());
    const wires=connections.filter(c=>c.mode!=='label' && c.path?.isConnected && routes.has(c.path));
    const vertical=[];
    for(const c of wires){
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
        if(same(y,b.y)){
          const dir=Math.sign(b.x-a.x), r=Math.max(14,Math.min(26,10/scale));
          const hits=vertical.filter(v=>v.c!==c && v.c.from!==c.from && v.c.to!==c.to &&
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
  }
  let pending=0;
  new MutationObserver(records=>{
    if(pending || !records.some(r=>[...r.addedNodes,...r.removedNodes].some(n=>n.classList?.contains('wire-hit')))) return;
    pending=requestAnimationFrame(()=>{pending=0;decorate();});
  }).observe(svg,{childList:true});
  return {bind,startDrag};
})();
