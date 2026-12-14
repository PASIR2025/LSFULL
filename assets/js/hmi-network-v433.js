// Connections reference equipment IDs. PLC tags stay on the actuator.
window.HmiNetwork = (() => {
  const ports = [
    ['supply','Bomba de entrada',['pump','analog-pump']],
    ['inlet','Válvula de entrada',['valve','analog-valve']],
    ['outlet','Válvula de salida',['valve','analog-valve']]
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
        if (types.includes(el.type)) select.add(new Option((el.type.startsWith('analog-')?'Proporcional · ':'')+el.label+' · '+(el.tag||'sin señal')+' · #'+(i+1),el.id));
      }
      if (links[key]) {
        select.value = links[key];
        if (!select.value) select.add(new Option('Equipo eliminado · sin flujo',links[key],true,true));
      }
    }
    dom.propTag3Wrap.hidden = tank.analogMode!=='process' || !!(links.supply || links.inlet);
    dom.propTag4Wrap.hidden = tank.analogMode!=='process' || !!links.outlet;
  }
  function save(tank) {
    if (field('supply')) tank.liquidPorts = Object.fromEntries(ports.map(([k])=>[k,field(k).value]));
  }

  // A missing device closes its path. Unconnected ports keep direct control.
  function routes(tank,elements) {
    const links = tank.liquidPorts || {};
    const paths = [];
    const device = k => elements.find(e=>e.id===links[k] && !(tank.type==='tank' && e.type.startsWith('analog-')) && ports.find(p=>p[0]===k)[2].includes(e.type));
    if (links.supply || links.inlet) {
      const chain = [];
      if (links.supply) chain.push(device('supply'));
      if (links.inlet) chain.push(device('inlet'));
      paths.push({side:'fill',chain});
    }
    if (links.outlet) paths.push({side:'drain',chain:[device('outlet')]});
    return paths;
  }
  function flow(path,read) {
    return path.chain.reduce((rate,el)=>el ? rate*read(el) : 0,1);
  }

  const svg = tag => document.createElementNS('http://www.w3.org/2000/svg',tag);
  let lines = [];
  function draw(canvas,elements) {
    lines = [];
    const layer = svg('svg');
    layer.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible';
    for (const tank of elements) {
      if (!HmiProcesses.vertical(tank) || tank.analogMode!=='process' || tank.hidden) continue;
      for (const path of routes(tank,elements)) {
        if (path.chain.some(el=>!el||el.hidden)) continue;
        const fill = path.side==='fill';
        const chain = fill ? [...path.chain,tank] : [tank,...path.chain];
        for (let i=1;i<chain.length;i++) {
          const pipe = svg('g');
          pipe.setAttribute('fill','none');
          pipe.setAttribute('stroke-linejoin','round');
          const strokes = ['#102232','#8396a6','#d9e6ef',tank.liquid].map((color,j)=>{
            const line = svg('path');
            line.setAttribute('stroke',color);
            line.setAttribute('stroke-width',[13,10,7,5][j]);
            pipe.append(line);
            return line;
          });
          strokes[3].setAttribute('stroke-dasharray','14 10');
          strokes[3].style.opacity=0;
          layer.append(pipe);
          lines.push({a:chain[i-1],b:chain[i],tank,path,strokes});
        }
      }
    }
    if (lines.length) {canvas.prepend(layer);position();}
  }
  function position() {
    for (const {a,b,tank,strokes} of lines) {
      const sign = a.x+a.w/2 < b.x+b.w/2 ? 1 : -1;
      const x = a.x+a.w*(a===tank ? 0.5:.5+.35*sign), y=a.y+a.h*(a===tank ? 0.81:.39);
      const u = b.x+b.w*(b===tank ? 0.5:.5-.35*sign), v=b.y+b.h*(b===tank ? 0.03:.39);
      const mid=(x+u)/2;
      const d='M'+x+' '+y+(a===tank?' V'+(y+24):'')+' H'+mid+' V'+(b===tank?v-24:v)+' H'+u+' V'+v;
      for (const line of strokes) line.setAttribute('d',d);
    }
  }
  function animate(read) {
    for (const {path,strokes} of lines) {
      const line=strokes[3], rate=read?flow(path,read):0;
      line.style.opacity=rate>0?1:0;
      if (rate>0 && !line.motion && line.animate)
        line.motion=line.animate([{strokeDashoffset:'0'},{strokeDashoffset:'-24'}],{duration:450,iterations:Infinity});
      if (line.motion) line.motion.playbackRate=rate;
    }
  }
  return {migrate,edit,save,routes,flow,draw,position,animate};
})();
