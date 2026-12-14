// Connections reference equipment IDs. PLC tags stay on the actuator.
window.HmiNetwork = (() => {
  const ports = [
    ['supply','Bomba de entrada',['pump','analog-pump']],
    ['inlet','Válvula de entrada',['valve','analog-valve']],
    ['outlet','Válvula de salida',['valve','analog-valve']],
    ['discharge','Bomba de vaciado',['pump','analog-pump']],
    ['supply2','Entrada en paralelo',['pump','analog-pump']],
    ['discharge2','Vaciado en paralelo',['pump','analog-pump']]
  ];
  // Only infer links on first import. A deliberate disconnection must survive reload.
  function migrate(tank,elements){
    if(tank.liquidPorts)return;
    const links={};
    for(const [tag,keys] of [[tank.tag3,['supply','inlet']],[tank.tag4,['outlet']]]){
      if(!tag || /[,;|]/.test(tag))continue;
      const candidates=elements.filter(e=>e.tag===tag && e.id &&
        !(tank.type==='tank' && e.type.startsWith('analog-')) &&
        ports.some(([key,,types])=>keys.includes(key)&&types.includes(e.type)));
      if(candidates.length!==1)continue;
      const device=candidates[0];
      const [key]=ports.find(([k,,types])=>keys.includes(k)&&types.includes(device.type));
      links[key]=device.id;
    }
    tank.liquidPorts=links;
  }
  const field = key => document.getElementById('flow-'+key);
  function edit(tank, elements, dom) {
    const panel = document.getElementById('flowPorts');
    const links = tank.liquidPorts || {};
    for (const [key,title,types] of ports) {
      if (!field(key)) {
        const label = document.createElement('label');
        label.textContent = title;
        const select = document.createElement('select');
        select.id = 'flow-'+key;
        label.append(select);
        panel.append(label);
      }
      const select = field(key);
      select.replaceChildren(new Option('Sin conectar',''));
      for (const [i,el] of elements.entries()) {
        if (tank.type==='tank' && el.type.startsWith('analog-'))continue;
        if(types.includes('pump')){
          const side=key.replace('2','');
          if(Object.entries(links).some(([k,id])=>k!==key&&id===el.id))continue;
          if(elements.some(t=>t!==tank&&[t.liquidPorts?.[side],t.liquidPorts?.[side+'2']].includes(el.id)))continue;
        }
        if (types.includes(el.type)) select.add(new Option((el.type.startsWith('analog-')?'Proporcional · ':'')+el.label+' · '+(el.tag||'sin señal')+' · #'+(i+1),el.id));
      }
      if (links[key]) {
        select.value = links[key];
        if (!select.value) select.add(new Option('Equipo eliminado · sin flujo',links[key],true,true));
      }
    }
    dom.propTag3Wrap.hidden = tank.analogMode!=='process' || !!(links.supply || links.supply2 || links.inlet);
    dom.propTag4Wrap.hidden = tank.analogMode!=='process' || !!(links.outlet||links.discharge||links.discharge2);
  }
  function save(tank,elements) {
    if(!field('supply'))return;
    const links=Object.fromEntries(ports.map(([k])=>[k,field(k).value]));
    for(const k of ['discharge','supply2','discharge2'])if(!links[k])delete links[k];
    const inlet=elements.find(e=>e.id===links.inlet);
    if(inlet?.feedPumpId){
      const source=elements.find(e=>e.id===inlet.feedPumpId);
      if(source && (tank.type!=='tank'||source.type==='pump'))links.supply ||= source.id;
      delete inlet.feedPumpId;
    }
    const outlet=elements.find(e=>e.id===links.outlet);
    if(outlet)delete outlet.feedPumpId;
    tank.liquidPorts=links;
  }

  // A missing device closes its path. Unconnected ports keep direct control.
  function routes(tank,elements) {
    const links = tank.liquidPorts || {};
    const paths = [];
    const device = k => elements.find(e=>e.id===links[k] && !(tank.type==='tank' && e.type.startsWith('analog-')) && ports.find(p=>p[0]===k)[2].includes(e.type));
    for(const [side,key,gate] of [['fill','supply','inlet'],['drain','discharge','outlet']]){
      const keys=[key,key+'2'].filter(k=>links[k]);
      if(!keys.length&&links[gate])keys.push(null);
      for(const k of keys){
        const chain=k?[device(k)]:[];
        if(links[gate])chain[side==='fill'?'push':'unshift'](device(gate));
        paths.push({side,key:k,chain});
      }
    }
    return paths;
  }
  function flow(path,read) {
    return path.chain.reduce((rate,el)=>el ? rate*read(el) : 0,1);
  }

  const svg = tag => document.createElementNS('http://www.w3.org/2000/svg',tag);
  let lines=[],points=[],editing=false,pending,selected,ui,allowed,commit,tools,toggle;
  const pump=e=>ports[0][2].includes(e.type);
  const valve=e=>ports[1][2].includes(e.type);
  const vessel=e=>HmiProcesses.vertical(e)&&e.analogMode==='process';
  const hint='Elige una salida naranja y una entrada azul, o toca un tubo.';
  function status(message,line){
    selected=line;
    tools.firstChild.textContent=message;
    for(const button of tools.querySelectorAll('button:not(:last-child)'))button.hidden=!line;
    for(const item of lines)item.strokes[0].setAttribute('stroke',item===line?'#15ebdc':'#102232');
  }
  function bind(dom,canEdit,change){
    ui=dom;allowed=canEdit;commit=change;
    toggle=document.getElementById('hmiPipes');
    tools=document.createElement('div');
    tools.id='pipeTools';
    tools.hidden=true;
    tools.innerHTML='<span role="status"></span><button>Auto</button><button>Desconectar</button><button>Listo</button>';
    dom.shell.append(tools);
    const [auto,remove,done]=tools.querySelectorAll('button');
    toggle.onclick=()=>{
      if(!editing&&!allowed())return;
      editing=!editing;
      pending=null;
      status(hint);
      commit();
    };
    done.onclick=()=>toggle.click();
    auto.onclick=()=>finish(false);
    remove.onclick=()=>finish(true);
  }
  function finish(remove){
    if(!selected||!allowed())return;
    const {a,b,tank,path}=selected;
    if(a.pipeBend?.to===b.id)delete a.pipeBend;
    if(remove){
      if(!tank)delete b.feedPumpId;
      else{
        const links=tank.liquidPorts;
        if(path.side==='drain'){
          if(pump(b))delete links[path.key];
          else {delete links.outlet;delete links.discharge;delete links.discharge2;}
        }
        else{
          if(valve(a)){
            if(links.supply)a.feedPumpId=links.supply;
            delete links.inlet;delete links.supply2;
          }
          delete links[valve(a)?'supply':path.key];
        }
      }
    }
    pending=null;
    commit();
    if(remove&&tank){
      const fill=path.side==='fill', links=tank.liquidPorts;
      if(fill&&links.inlet&&!links.supply)status('Válvula sin bomba. Se supone alimentación con presión.');
      else if(fill?tank.tag3:tank.tag4)status('Tubo retirado. Se recuperó el mando directo del tanque.');
    }
  }
  function connect(point,elements){
    if(!allowed())return;
    if(!pending||pending.out===point.out){
      pending=point;
      status(point.out?'Ahora toca una entrada azul.':'Ahora toca una salida naranja.');
      position();
      return;
    }
    const a=point.out?point.el:pending.el,b=point.out?pending.el:point.el;
    pending=null;
    position();
    const tanks=elements.filter(vessel);
    if(pump(b)){
      const source=vessel(a)?a:tanks.find(t=>t.liquidPorts?.outlet===a.id);
      if(!source)return status('Conecta primero el tanque a la válvula de salida.');
      if(source.type==='tank'&&b.type==='analog-pump')return status('Selecciona tanque analógico para una bomba con variador.');
      const links=source.liquidPorts ||= {};
      if((links.discharge&&links.discharge2)||Object.values(links).includes(b.id)||tanks.some(t=>t.liquidPorts?.discharge===b.id||t.liquidPorts?.discharge2===b.id))
        return status('Boca ocupada. Desconecta la bomba primero.');
      links[links.discharge?'discharge2':'discharge']=b.id;
      commit();
      return;
    }
    const feeds=tanks.find(t=>t.liquidPorts?.inlet===b.id);
    const tank=vessel(b)?b:vessel(a)?a:feeds;
    const error=()=>status('Conexión incompatible. Usa bomba → válvula → tanque → válvula.');
    if(a===b||(!valve(b)&&!vessel(b))||(!pump(a)&&!vessel(a)&&!valve(a))||
       (vessel(a)&&!valve(b))||(valve(a)&&!vessel(b)))return error();
    const upstream=elements.find(e=>pump(e)&&e.id===a.feedPumpId);
    if(tank?.type==='tank'&&[a,b,upstream].some(e=>e?.type.startsWith('analog-')))
      return status('Para equipos proporcionales, cambia el tanque a analógico en Pro.');
    const occupied=()=>status('Boca ocupada. Toca la tubería y elige Desconectar.');
    if(valve(b)&&(b.feedPumpId||tanks.some(t=>t.liquidPorts?.outlet===b.id)))return occupied();
    if(valve(a)&&tanks.some(t=>[t.liquidPorts?.inlet,t.liquidPorts?.outlet].includes(a.id)))return occupied();
    if(pump(a)&&elements.some(e=>e.feedPumpId===a.id||e.liquidPorts?.supply===a.id||e.liquidPorts?.supply2===a.id))return occupied();
    if(!tank)b.feedPumpId=a.id;
    else{
      const links=tank.liquidPorts ||= {};
      const key=pump(a)?(links.supply?'supply2':'supply'):valve(a)?'inlet':'outlet';
      if((pump(a)&&Object.values(links).includes(a.id))||links[key]||(key==='inlet'&&links.supply&&upstream)||
        (key==='outlet'&&tanks.some(t=>t.liquidPorts?.inlet===b.id)))return occupied();
      links[key]=key==='outlet'?b.id:a.id;
      if(key==='inlet'&&upstream){links.supply=upstream.id;delete a.feedPumpId;}
    }
    status('Conectado. '+hint);
    commit();
  }
  function draw(canvas,elements){
    lines=[];points=[];
    if(!allowed())editing=false;
    tools.hidden=!editing;
    toggle.disabled=!allowed();
    toggle.setAttribute('aria-pressed',String(editing));
    pending=null;
    status(hint);
    const layer=svg('svg'),overlay=svg('svg');
    for(const el of [layer,overlay])el.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible';
    overlay.style.zIndex=200;
    const nodes=new Map([...canvas.children].map(n=>[n.dataset.id,n]));
    const lookup=new Map();
    for(const el of elements){
      const node=nodes.get(el.id);
      if(!node||!(pump(el)||valve(el)||vessel(el)))continue;
      const target=node.querySelector('[data-vessel],.valve-section,[data-pump-port]');
      if(!target)continue;
      // Face the suction flange toward a discharge line on the left.
      const source=pump(el)?elements.find(t=>vessel(t)&&[t.liquidPorts?.discharge,t.liquidPorts?.discharge2].includes(el.id)):null;
      const upstream=source&&(elements.find(e=>e.id===source.liquidPorts.outlet)||source);
      const mirror=!!(pump(el)&&upstream&&!el.rotation&&upstream.x+upstream.w/2<el.x+el.w/2);
      if(mirror){
        target.parentNode.setAttribute('transform','translate(270 0) scale(-1 1)');
        node.querySelector('[data-hz]')?.setAttribute('transform','translate(130 0) scale(-1 1)');
      }
      const ends=[];
      lookup.set(el,ends);
      for(const out of pump(el)?[true,false]:[false,true]){
        const point={el,out,mirror,target:pump(el)&&!out?node.querySelector('[data-pump-inlet]'):target};
        ends[+out]=point;
        points.push(point);
        if(!editing)continue;
        const dot=point.dot=svg('circle');
        dot.dataset.pipeEdit=out?'out':'in';
        dot.dataset.equipment=el.id;
        dot.setAttribute('fill',out?'#ff952c':'#0088df');
        dot.setAttribute('stroke','white');
        dot.style.cssText='pointer-events:all;touch-action:none;cursor:pointer';
        dot.onpointerdown=ev=>{ev.stopPropagation();connect(point,elements);};
        overlay.append(dot);
      }
    }
    function add(a,b,tank,path){
      if(lines.some(l=>l.a===a&&l.b===b))return;
      const start=lookup.get(a)?.[1],end=lookup.get(b)?.[0];
      if(!start||!end)return;
      const group=svg('g');
      group.setAttribute('fill','none');
      group.setAttribute('stroke-linejoin','round');
      const strokes=['#102232','#8396a6','#d9e6ef',tank?.liquid||'#08b9df'].map((color,i)=>{
        const stroke=svg('path');
        stroke.setAttribute('stroke',color);
        stroke.setAttribute('stroke-width',[14,11,7,5][i]);
        group.append(stroke);
        return stroke;
      });
      strokes[3].setAttribute('stroke-dasharray','14 10');
      strokes[3].style.opacity=0;
      layer.append(group);
      const item={a,b,tank,path,start,end,strokes};
      lines.push(item);
      if(!editing)return;
      const hit=svg('path');
      hit.dataset.pipeEdit='route';
      hit.style.cssText='stroke:transparent;pointer-events:stroke;touch-action:none;cursor:grab';
      group.append(hit);
      strokes.push(hit);
      let drag;
      hit.onpointerdown=ev=>{
        ev.stopPropagation();
        pending=null;
        status('Arrastra el tubo para mover el codo.',item);
        drag={x:ev.clientX,y:ev.clientY,id:ev.pointerId};
        hit.setPointerCapture(ev.pointerId);
      };
      hit.onpointermove=ev=>{
        if(drag?.id!==ev.pointerId||!allowed()||Math.hypot(ev.clientX-drag.x,ev.clientY-drag.y)<4)return;
        const r=canvas.getBoundingClientRect();
        const axis=(offset,size,max)=>Math.max(0,Math.min(max,5*Math.round(offset*max/size/5)));
        a.pipeBend={to:b.id,x:axis(ev.clientX-r.left,r.width,canvas.offsetWidth),y:axis(ev.clientY-r.top,r.height,canvas.offsetHeight)};
        drag.changed=true;
        position();
      };
      hit.onpointerup=hit.onpointercancel=ev=>{
        if(drag?.id!==ev.pointerId)return;
        if(drag.changed)commit();
        drag=null;
      };
    }
    for(const tank of elements.filter(vessel)){
      for(const path of routes(tank,elements)){
        const chain=path.side==='fill'?[...path.chain,tank]:[tank,...path.chain];
        for(let i=1;i<chain.length;i++)add(chain[i-1],chain[i],tank,path);
      }
    }
    for(const b of elements.filter(valve)){
      if(b.feedPumpId)add(elements.find(a=>pump(a)&&a.id===b.feedPumpId),b,null,null);
    }
    // Split a shared suction or delivery port into two independently animated branches.
    for(const port of points){
      const branches=lines.filter(l=>l.path&&(port.out?l.start:l.end)===port);
      if(branches.length!==2)continue;
      const [one,two]=branches;
      const group=svg('g');
      group.setAttribute('fill','none');
      const strokes=one.strokes.slice(0,4).map(stroke=>stroke.cloneNode(false));
      const dot=svg('circle');
      dot.setAttribute('r','8');dot.setAttribute('fill','#bed4df');dot.setAttribute('stroke','#385368');
      dot.setAttribute('stroke-width','3');
      group.append(...strokes,dot);
      layer.append(group);
      const tee={port,branches,strokes,dot};
      one.tee=two.tee=tee;
    }
    if(lines.length)canvas.prepend(layer);
    if(editing){
      for(const p of points)if(pump(p.el)&&!p.out)overlay.append(p.dot);
      canvas.append(overlay);
    }
  }
  function locate(p,rect,scale){
    const {el,out,target,dot}=p;
    const sign=out?1:-1;
    let dx=valve(el)?sign:0,dy=valve(el)?0:pump(el)?-1:sign;
    if(pump(el)&&!out){dx=p.mirror?-1:1;dy=0;}
    for(let angle=((el.rotation||0)%360+360)%360;angle>=90;angle-=90)[dx,dy]=[-dy,dx];
    let x,y;
    if(pump(el)){
      const r=target.getBoundingClientRect();
      x=r.left+r.width/2;
      y=r.top+r.height/2;
    }else{
      const matrix=target.getScreenCTM();
      if(!matrix)return;
      const local=valve(el)?new DOMPoint(out?234:6,108):new DOMPoint(120,out?306:8);
      ({x,y}=local.matrixTransform(matrix));
    }
    Object.assign(p,{x:(x-rect.left)/scale-dx*2,y:(y-rect.top)/scale-dy*2,dx,dy});
    if(dot){
      dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);
      dot.setAttribute('r',Math.max(10,11/scale));
      dot.setAttribute('stroke-width',(pending===p?5:2)/scale);
    }
  }
  function route(a,b,bend){
    const stub=p=>({x:p.x+24*p.dx,y:p.y+24*p.dy});
    const u=stub(a),v=stub(b);
    const pts=[a,u];
    if(bend){
      pts.push(a.dx?{x:bend.x,y:u.y}:{x:u.x,y:bend.y},bend,
        b.dx?{x:bend.x,y:v.y}:{x:v.x,y:bend.y});
    }else if(!!a.dx!==!!b.dx){
      const c=a.dx?{x:v.x,y:u.y}:{x:u.x,y:v.y};
      if((c.x-u.x)*a.dx+(c.y-u.y)*a.dy>=0&&(c.x-v.x)*b.dx+(c.y-v.y)*b.dy>=0)pts.push(c);
      else pts.push(a.dx?{x:u.x,y:v.y}:{x:v.x,y:u.y});
    }else{
      const axis=a.dx?'x':'y',d=a.dx||a.dy;
      const mid=d===(b.dx||b.dy)?(d>0?Math.max:Math.min)(u[axis],v[axis]):(u[axis]+v[axis])/2;
      pts.push({...u,[axis]:mid},{...v,[axis]:mid});
    }
    pts.push(v,b);
    const dist=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y);
    const path=pts.filter((p,i)=>!i||dist(p,pts[i-1])>.01);
    let result='M'+a.x+' '+a.y;
    for(let i=1;i<path.length-1;i++){
      const p=path[i],prev=path[i-1],next=path[i+1];
      const radius=Math.min(10,dist(p,prev)/2,dist(p,next)/2);
      const toward=q=>{
        const t=radius/dist(p,q);
        return (p.x+(q.x-p.x)*t)+' '+(p.y+(q.y-p.y)*t);
      };
      result+=' L'+toward(prev)+' Q'+p.x+' '+p.y+' '+toward(next);
    }
    return result+' L'+b.x+' '+b.y;
  }
  function position(){
    if(!points.length)return;
    const layer=lines[0]?.strokes[0].ownerSVGElement||points[0].dot?.ownerSVGElement;
    if(!layer)return;
    const rect=layer.getBoundingClientRect(),scale=rect.width/ui.canvas.clientWidth;
    if(!scale)return;
    for(const p of points)locate(p,rect,scale);
    for(const item of lines){
      const {a,b,start,end,strokes,tee}=item;
      const bend=a.pipeBend;
      let first=start,last=end;
      if(tee){
        const {port,branches,dot}=tee;
        const [u,v]=branches.map(l=>port.out?l.end:l.start);
        const xAxis=port.out?'x':'y',yAxis=port.out?'y':'x';
        const mid=(u[yAxis]+v[yAxis])/2;
        const sign=port[xAxis]<(u[xAxis]+v[xAxis])/2?1:-1;
        const near=sign>0?Math.min(u[xAxis],v[xAxis]):Math.max(u[xAxis],v[xAxis]);
        const junction={[xAxis]:port[xAxis]+(near-port[xAxis])*.6,[yAxis]:mid};
        const vector=(axis,d)=>axis==='x'?{dx:d,dy:0}:{dx:0,dy:d};
        const hub={...junction,...vector(xAxis,-sign)};
        const leg={...junction,...vector(yAxis,((port.out?end:start)[yAxis]<mid?-1:1))};
        if(port.out)first=leg;else last=leg;
        if(branches[0]===item){
          const trunk=port.out?route(port,hub):route(hub,port);
          for(const stroke of tee.strokes)stroke.setAttribute('d',trunk);
          dot.setAttribute('cx',junction.x);dot.setAttribute('cy',junction.y);
        }
      }
      const d=route(first,last,bend?.to===b.id&&Number.isFinite(bend.x)&&Number.isFinite(bend.y)?bend:null);
      for(const line of strokes)line.setAttribute('d',d);
      if(strokes[4])strokes[4].setAttribute('stroke-width',Math.max(18,22/scale));
    }
  }
  function colorFlow(strokes,rate,dry){
    const line=strokes[3];
    strokes[2].setAttribute('stroke',dry?'#ff8534':'#d9e6ef');
    line.style.opacity=rate>0?1:0;
    if(rate>0&&!line.motion&&line.animate)
      line.motion=line.animate([{strokeDashoffset:'0'},{strokeDashoffset:'-24'}],{duration:450,iterations:Infinity});
    if(line.motion)line.motion.playbackRate=rate;
  }
  function animate(read,plan){
    for(const item of lines){
      const {path,strokes,tank,a,b,tee}=item;
      const machine=pump(a)?a:pump(b)?b:null;
      const summary=plan?.tanks.get(tank);
      const rate=!read||!path?0:machine?plan.rates.get(machine)||0:summary?.[path.side]||0;
      const dry=path?.side==='drain'&&(machine?plan?.dry.has(machine):summary?.dry);
      colorFlow(strokes,rate,dry);
      if(tee&&tee.branches[0]===item)colorFlow(tee.strokes,read?summary?.[path.side]||0:0,path.side==='drain'&&summary?.dry);
    }
  }
  return {migrate,edit,save,routes,flow,draw,position,animate,bind};
})();
