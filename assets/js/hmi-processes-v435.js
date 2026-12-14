// HMI 4.3 — industrial variants retain the editor's native element types.
window.HmiProcesses = (() => {
  let sequence = 0;
  const vertical = el => ['tank','analog-tank'].includes(el.type) && el.vessel === 'vertical';
  const color = el => /^#[0-9a-f]{6}$/i.test(el.liquid) ? el.liquid : '#0399dc';
  function changeKind(el,next) {
    const analog = next === 'analog-tank';
    if(!analog) el.analogSettings={tag:el.tag,min:el.analogMin,max:el.analogMax,mode:el.analogMode};
    const settings=el.analogSettings || {};
    el.type=next;
    el.tag=analog ? settings.tag||'AI1' : '';
    el.analogMin=analog ? settings.min??0 : 0;
    el.analogMax=analog ? settings.max??100 : 100;
    el.analogMode=analog ? settings.mode||'process' : 'process';
    el.analogValue=el.analogMin+(el.analogMax-el.analogMin)*el.level/100;
    configure(el);
  }
  // These are also used as map keys and rendered as SVG text.
  function contactTag(value){
    const tag=String(value??'').trim().toUpperCase();
    return /^[\p{L}_][\p{L}\p{N}_. -]{0,31}$/u.test(tag)?tag:'';
  }
  function configure(el) {
    if(el.type==='tank'){
      el.tag=el.tag2='';
      el.analogMin=0;el.analogMax=100;el.analogMode='process';
      el.analogValue=el.level;
    }
    el.liquid = color(el);
    if(!['read','physical','manual','process'].includes(el.analogMode))el.analogMode='process';
    if (el.analogMax <= el.analogMin) el.analogMax = el.analogMin + 1;
    el.analogValue = Math.max(el.analogMin, Math.min(el.analogMax, el.analogValue));
    for (const key of ['lowInput','highInput']) {
      el[key] = contactTag(el[key]);
    }
    if (el.highInput === el.lowInput) el.highInput = '';
  }

  function properties(el, dom) {
    const active = vertical(el), simulated = active && el.analogMode === 'process';
    const panel = document.getElementById('vesselPanel');
    panel.hidden = !active;
    dom.tankOptions.hidden = el.type !== 'tank' && !active;
    for(const control of [dom.propFillSpeed,dom.propDrainSpeed])control.parentElement.hidden=active&&!simulated;
    for (const field of [dom.propTankMode.parentElement, dom.propTankLevel.parentElement,
                         ...dom.tankOptions.querySelectorAll('.hmi-property-help')]) field.hidden = active;
    for (const opt of dom.propAnalogMode.options) {
      if (!opt.dataset.original) opt.dataset.original = opt.text;
      const title = {read:'Vinculado · solo lectura',process:'Proceso simulado',physical:'Sensor físico',manual:'Valor manual'}[opt.value];
      opt.hidden = opt.disabled = active && !title;
      opt.text = active && title || opt.dataset.original;
    }
    dom.propAnalogMode.parentElement.hidden=active;
    if (!active) return;
    const digital=el.type==='tank';
    document.getElementById('vesselKind').value=el.type;
    document.getElementById('digitalLevelRow').hidden=!digital;
    document.getElementById('digitalLevel').value=el.level;
    dom.propTag2Wrap.hidden=true;
    if(digital){
      dom.propTag3Wrap.firstChild.nodeValue='Llenado digital ';
      dom.propTag4Wrap.firstChild.nodeValue='Vaciado digital ';
    }
    dom.propTag.parentElement.hidden = digital || simulated || el.analogMode==='manual';
    document.getElementById('vesselSourceRow').hidden=digital;
    document.getElementById('vesselSource').value=el.analogMode;
    document.getElementById('transmitterRow').hidden=digital||!['process','manual'].includes(el.analogMode);
    document.getElementById('vesselTransmitter').value=el.transmitter||'';
    document.getElementById('flowInfo').hidden=simulated;
    document.getElementById('sensorManual').hidden=!digital;
    document.getElementById('holdLevel').checked=el.tankMode==='manual';
    dom.propTag3Wrap.hidden = dom.propTag4Wrap.hidden = !simulated;
    document.getElementById('vesselSensors').hidden = false;
    document.getElementById('vesselPercent').checked = el.percentVisible !== false;
    for (const key of ['liquid','lowInput','highInput']) document.getElementById('vessel-'+key).value = el[key];
  }
  function save(el) {
    el.transmitter=document.getElementById('vesselTransmitter').value.trim().toUpperCase();
    if(el.type==='tank')el.tankMode=document.getElementById('holdLevel').checked?'manual':'auto';
    if(el.type==='tank')el.level=Math.max(0,Math.min(100,Number(document.getElementById('digitalLevel').value)));
    el.percentVisible = document.getElementById('vesselPercent').checked;
    for (const key of ['liquid','lowInput','highInput']) el[key] = document.getElementById('vessel-'+key).value;
    configure(el);
  }

  function probePositions(el) {
    const positions={high:249-1.86*el.highThreshold,low:249-1.86*el.lowThreshold};
    // Keep close labels separate without changing the detection thresholds.
    if(el.highInput && el.lowInput && positions.low-positions.high<22){
      const middle=Math.max(74,Math.min(238,(positions.high+positions.low)/2));
      positions.high=middle-11;
      positions.low=middle+11;
    }
    return positions;
  }
  function indicators(el,positions) {
    return ['high','low'].map(key=>{
      const tag=el[key+'Input'];
      if(!tag)return '';
      const y=positions[key];
      const actual=249-1.86*el[key+'Threshold'];
      const high=key==='high';
      const x=205;
      const left=126;
      const nc=el[key+'SensorContactType']==='nc';
      return `<g data-probe="${key}" transform="translate(0 ${y})">
        <title>${high?'Alto':'Bajo'} · ${tag} · ${el[key+'Threshold']} % · ${nc?'NC':'NO'}</title>
        ${actual===y?'':`<path d="M194 ${actual-y}L205 0" stroke="#e3edf5" stroke-width="2"/>`}
        <g transform="translate(205 0) scale(.8) translate(-205 0)">
        <rect x="${left}" y="-12" width="66" height="24" rx="5" fill="#081b2e" stroke="#b8cbda"/>
        <text x="${left+33}" y="5" ${tag.length>6?'textLength="58" lengthAdjust="spacingAndGlyphs"':''} font-size="${tag.length>4?11:15}" font-family="Arial" font-weight="bold" text-anchor="middle" fill="white">${tag} <tspan data-bit="" fill="#94a3b8">0</tspan></text>
        <circle cx="${x}" r="10" fill="#192e40" stroke="#e3edf5" stroke-width="2"/>
        <circle data-lamp="" cx="${x}" r="6" fill="#64748b"/></g>
      </g>`;
    }).join('');
  }
  function svg(el, pct) {
    const id = 'vessel' + ++sequence;
    const positions=probePositions(el);
    const occupied=['low','high'].filter(k=>el[k+'Input']).map(k=>positions[k]);
    const center=[156,115,197,84,228].find(y=>occupied.every(mark=>Math.abs(y-mark)>26))||156;
    const gradient = (name, stops, vertical=false) =>
      `<linearGradient id="${id+name}" ${vertical?'x2="0" y2="1"':''}>${stops.map(([x,c])=>`<stop offset="${x}%" stop-color="${c}"/>`).join('')}</linearGradient>`;
    const steel = `url(#${id}s)`, rim = `url(#${id}r)`;
    return `<svg data-vessel="" viewBox="0 0 240 330" style="position:absolute;inset:0;width:100%;height:89%;pointer-events:auto" aria-label="Tanque vertical">
    <defs>
      ${gradient('s',[[0,'#364753'],[7,'#91a4af'],[23,'#f7fcff'],[36,'#c3cfd5'],[69,'#71818b'],[84,'#384955'],[95,'#adbdc5'],[100,'#475862']])}
      ${gradient('r',[[0,'#fff'],[25,'#b3c5cf'],[65,'#455661'],[90,'#263744'],[100,'#9cabba']],true)}
      ${gradient('g',[[0,'#081a29bb'],[12,'#ffffff15'],[18,'#ffffff55'],[32,'#ffffff04'],[78,'#00132922'],[100,'#001729aa']])}
      <clipPath id="${id}c"><rect x="46" y="63" width="148" height="186" rx="12"/></clipPath>
    </defs>
    <ellipse cx="120" cy="311" rx="103" ry="10" fill="#172c4133"/>
    <g fill="${steel}" stroke="#344957">
      ${[45,171].map(x=>`<rect x="${x}" y="266" width="24" height="42"/><rect x="${x-7}" y="306" width="38" height="6" rx="2"/>`).join('')}
      <path d="M100 40V10H140V40M106 277V309H134V277"/>
      <rect x="91" y="6" width="58" height="9" rx="2"/>
      <path d="M23 57C23 9 217 9 217 57V255C217 305 23 305 23 255Z"/>
      <path d="M35 43Q93 13 186 35" stroke="white" stroke-width="3" fill="none" opacity=".6"/>
      ${[49,255].map(y=>`<rect x="19" y="${y}" width="202" height="10" rx="3" fill="${rim}"/>${[29,59,90,120,150,181,211].map(x=>`<circle cx="${x}" cy="${y+5}" r="3" fill="${steel}"/>`).join('')}`).join('')}
      <rect x="42" y="60" width="156" height="192" rx="15" fill="${rim}"/>
    </g>
    <g clip-path="url(#${id}c)">
      <rect x="46" y="63" width="148" height="186" fill="#183142"/>
      <g data-water="" style="transform:translateY(${186*(1-pct/100)}px);transition:transform .22s linear">
        <rect x="46" y="63" width="148" height="188" fill="${color(el)}"/>
        <ellipse cx="120" cy="63" rx="74" ry="5" fill="white" opacity=".35"/>
      </g>
      <rect x="46" y="63" width="148" height="186" fill="url(#${id}g)"/>
      ${Array.from({length:19},(_,i)=>`<path d="M194 ${72.3+i*9.3}h-${i%5===4?22:10}" stroke="#effaff" stroke-width="1.6"/>`).join('')}
    </g>
    ${el.percentVisible===false||el.levelUnits==='litres'?'':`<g transform="translate(0 ${center-156})"><rect x="84" y="142" width="72" height="28" rx="5" fill="#071928d9" stroke="#cee7f488"/><text data-percent="" x="120" y="162" text-anchor="middle" fill="white" font-family="Arial" font-weight="bold" font-size="18">${Math.round(pct)} %</text></g>`}
    ${el.type==='analog-tank'&&el.analogMode==='process'?`<text class="hmi-tank-flow" x="120" y="281" text-anchor="middle" fill="#081b2e" style="font:700 14px Arial;paint-order:stroke;stroke:#deeff6;stroke-width:3px"></text>`:''}
    ${indicators(el,positions)}
    ${el.percentVisible===false||!['both','litres'].includes(el.levelUnits)?'':`<g transform="translate(120 ${el.levelUnits==='both'?193:155})"><rect x="-46" y="-13" width="92" height="26" rx="5" fill="#081e32" stroke="#80daeb"/><text data-litres="" y="5" fill="#ceffff" text-anchor="middle" font-size="14" font-weight="bold"></text></g>`}
    </svg>`;
  }
  function paint(node,pct,signals) {
    for(const key of ['low','high']){
      const probe=node.querySelector('[data-probe="'+key+'"]');
      if(!probe)continue;
      const bit=Number(signals[key]), wet=signals[key+'Detected'];
      const state=String(bit)+wet;
      if(probe.dataset.state===state)continue;
      probe.dataset.state=state;
      probe.querySelector('[data-lamp]').setAttribute('fill',wet?'#36f6a2':'#64748b');
      const digit=probe.querySelector('[data-bit]');
      digit.textContent=bit;
      digit.setAttribute('fill',bit?'#36f6a2':'#cbd5e1');
    }
    const water = node.querySelector('[data-water]');
    if (!water || water.dataset.level === String(pct)) return;
    water.dataset.level = pct;
    water.style.transform = `translateY(${186*(1-pct/100)}px)`;
    const readout = node.querySelector('[data-percent]');
    if (readout) readout.textContent = Math.round(pct)+' %';
  }
  return {contactTag, vertical, changeKind, configure, properties, save, svg, paint};
})();
