// Oblique projection. Rotate the index in the circular plane before projecting the hub.
window.HmiMotor=(()=>{
  let count=0;
  function markup(drive){
    const id='induction'+ ++count;
    const gradient=(k,palette)=>`<linearGradient id="${id+k}" x2="0" y2="1">${palette.split(' ').map((c,i,a)=>`<stop offset="${i/(a.length-1)}" stop-color="#${c}"/>`).join('')}</linearGradient>`;
    const fill=k=>'url(#'+id+k+')';
    const repeat=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
    const bolt=(x,y)=>`<ellipse cx="${x}" cy="${y}" rx="3.3" ry="3.8" fill="${fill('s')}" stroke="#082650"/>`;
    const foot=x=>`<g transform="translate(${x} 12)">
      <path d="M0 68L31 47H68L37 68V76H0Z" fill="${fill('b')}"/>
      <path d="M0 68L31 47H68L37 68Z" fill="#2470c2" stroke="#7cb7fb"/>
      <path d="M17 64L27 36H51L34 64Z" fill="#114991"/>${bolt(10,65)}</g>`;
    return `<svg class="motor-section" viewBox="0 0 352 232" aria-label="Motor industrial con acoplamiento">
    <defs>
      ${gradient('b','062457 236dd2 114d9e 0a3379 031a40 0a3673')}
      ${gradient('f','799adb 1b60bc 0a3984 06255c 001636')}
      ${gradient('s','324154 ebf5ff 8997a5 ffffff 63717d 202937 a9b5bb')}
      ${gradient('o','8d3200 ff8b22 ffc763 ff6b00 a73d00 692506')}
      ${gradient('face','dbe6ee 899cab 435562 253140')}
    </defs>
    <g transform="translate(55 79) rotate(18)" stroke="#041932" stroke-width="1.2" stroke-linejoin="round">

      <path d="M57 -63H3A44 63 0 0 0 3 63H57Z" fill="${fill('b')}"/>
      <ellipse cx="25" rx="43" ry="64" fill="${fill('f')}"/>
      <path d="M28 -64H175V64H28A43 64 0 0 1 28 -64" fill="${fill('b')}"/>
      ${repeat(13,i=>{
        const y=10*i-60,x=31-46*Math.sqrt(1-(y/66)**2);
        return `<path d="M${x} ${y}h154v6H${x}Z" fill="#06285f"/><path d="M${x} ${y}h154l-2 -3H${x+3}Z" fill="#347bd3" stroke="#659de3" stroke-width=".8"/>`;
      })}
      ${foot(10)}${foot(112)}
      <ellipse cx="172" rx="46" ry="68" fill="${fill('b')}" stroke="#6999dd"/>
      <path d="M172 -66H186V66H172A45 66 0 0 1 172 -66" fill="${fill('b')}"/>
      <ellipse cx="186" rx="45" ry="66" fill="${fill('f')}" stroke="#6495dc"/>
      ${repeat(8,i=>bolt(186+40*Math.cos(i*Math.PI/4),59*Math.sin(i*Math.PI/4)))}
      <ellipse cx="187" rx="35" ry="52" fill="${fill('b')}"/>
      <ellipse cx="193" rx="29" ry="43" fill="${fill('s')}"/>
      <ellipse cx="196" rx="25" ry="37" fill="#111b26"/>
      <path d="M196 -24H266V24H196A16 24 0 0 1 196 -24" fill="${fill('s')}"/>
      <path d="M226 -36H283V36H226A24 36 0 0 1 226 -36" fill="${fill('s')}"/>
      <path d="M241 -36H257L245 -22L240 -10L246 1L241 12L246 24L257 36H241L230 24L225 12L230 1L225 -10L230 -22Z" fill="${fill('o')}" stroke="#803604"/>
      <g transform="translate(283 0) scale(.68 1)">
        <circle r="36" fill="${fill('face')}" stroke="#e6f3ff"/>
        <g data-shaft=""><path d="M-4 -35H4V-7H-4Z" fill="#ffda16" stroke="#f8b400"/><circle cy="25" r="3" fill="#102331"/></g>
        <circle r="9" fill="${fill('s')}"/><circle r="5" fill="#182331"/>
      </g>
    </g>
    <g stroke="#051e4c" stroke-linejoin="round">
      <path d="M108 33L178 54V86L108 64Z" fill="${fill('b')}"/>
      <path d="M178 54L214 33V64L178 86Z" fill="#082e71"/>
      <path d="M104 29L142 6L218 30L179 55Z" fill="#2669c7" stroke="#8cbeff"/>
      ${bolt(115,29)}${bolt(143,12)}${bolt(206,31)}${bolt(179,49)}
      <g transform="matrix(1 .31 0 1 111 41)">
        <rect width="64" height="19" rx="3" fill="#071f38"/>
        <circle data-motor-light="" cx="7" cy="9" r="4"/>
        <text data-drive-display="" x="37" y="14" fill="#cbffff" stroke="none" text-anchor="middle" font-family="monospace" font-size="12" font-weight="bold"></text>
      </g>
    </g></svg>`;
  }
  function paint(el,node,{rate,label,phase}){
    const drive=el.type==='analog-motor',active=!!rate;
    const shaft=node.querySelector('[data-shaft]');
    for(const k of ['fault','star','delta','main-only'])node.classList.toggle(k,k===phase);
    node.classList.toggle('on',active);
    node.classList.toggle('reverse',rate<0);
    node.classList.toggle('forward',rate>0);
    // Visual cue only. Star does not impose a fixed shaft RPM on a real motor.
    const speed=rate*(phase==='star' ? .65 : 1);
    if(active&&!shaft.spin)shaft.spin=shaft.animate([{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],{duration:320,iterations:Infinity});
    if(shaft.spin&&shaft.dataset.speed!==String(speed)){
      // A negative playback rate would stop at time zero. Reverse the
      // keyframes and reflect the cycle position to preserve the index angle.
      const backwards=speed<0;
      if(speed&&backwards!==(shaft.spin.effect.getTiming().direction==='reverse')){
        const fraction=(shaft.spin.currentTime||0)%320;
        shaft.spin.effect.updateTiming({direction:backwards?'reverse':'normal'});
        shaft.spin.currentTime=320-fraction;
      }
      shaft.spin.playbackRate=Math.abs(speed);
      shaft.dataset.speed=String(speed);
    }
    const display=drive?(Math.abs(rate)*(el.driveHz===60?60:50)).toFixed(1)+' Hz':phase==='star'?'Y':phase==='delta'?'Δ':active?(rate>0?'↻ RUN':'↺ RUN'):phase==='fault'?'FAULT':'STOP';
    node.querySelector('[data-drive-display]').textContent=display;
    node.querySelector('[data-motor-light]').setAttribute('fill',phase==='fault'?'#ff514c':active?'#36ffaa':'#869cad');
    node.querySelector('.hmi-motor-state').textContent=drive?(rate<0?'← ':rate>0?'→ ':'')+(100*Math.abs(rate)).toFixed(1)+' %':label;
  }
  return {markup,paint};
})();
