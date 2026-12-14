window.HmiMotor=(()=>{
  let count=0;
  function markup(drive){
    const id='induction'+ ++count;
    const gradient=(k,palette)=>`<linearGradient id="${id+k}" x2="0" y2="1">${palette.split(' ').map((c,i,a)=>`<stop offset="${i/(a.length-1)}" stop-color="#${c}"/>`).join('')}</linearGradient>`;
    const fill=k=>'url(#'+id+k+')';
    return `<svg class="motor-section" viewBox="0 0 300 172" aria-label="Motor industrial">
      <defs>
        ${gradient('steel','263e50 d2e3ed f5faff 8096a7 334858 96aabb')}
        ${gradient('blue','112e46 528fbc 296994 113c66 081f37')}
        ${gradient('base','91acbc 304458 112335')}
      </defs>
      <g stroke="#0b263b" stroke-width="2" fill="${fill('blue')}">
        <path d="M46 135h39v23H46zM168 135h39v23h-39z"/>
        <rect x="23" y="155" width="210" height="13" rx="4" fill="${fill('base')}"/>
        <rect x="5" y="51" width="205" height="93" rx="32"/>
        <rect x="34" y="46" width="157" height="103" rx="14"/>
        ${Array.from({length:15},(_,i)=>`<rect x="${42+9*i}" y="43" width="6" height="107" rx="3" stroke-width="1"/>`).join('')}
        <rect x="69" y="77" width="68" height="37" rx="4" fill="#14354b" stroke="#85adc0"/>
        <text data-motor-mode="" x="103" y="101" text-anchor="middle" font-family="monospace" font-size="19" fill="white" stroke="none">3~</text>
        <circle cx="212" cy="96" r="56"/>
        <circle cx="212" cy="96" r="47" fill="${fill('steel')}"/>
        <circle cx="212" cy="96" r="39" fill="#0a2334"/>
        ${Array.from({length:8},(_,i)=>`<circle transform="rotate(${i*45} 212 96)" cx="212" cy="45" r="3" fill="${fill('steel')}"/>`).join('')}
        <g transform="translate(212 96)">
          <g data-shaft="" fill="${fill('steel')}">
            <circle r="34"/>
            ${Array.from({length:6},(_,i)=>`<path transform="rotate(${i*60})" d="M-4 -11L-9 -29H6L4 -11Z" fill="#164c67"/>`).join('')}
            <circle r="12"/><path d="M-3 -12V-33H3V-12Z" fill="#ffb33c" stroke="none"/>
          </g>
        </g>
        <rect x="52" y="4" width="113" height="52" rx="7" fill="${fill('base')}"/>
        <rect x="60" y="10" width="97" height="27" rx="3" fill="#081f2c"/>
        <text data-drive-display="" x="108" y="30" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="19" fill="#6cffe2" stroke="none">${drive?'0.0 Hz':'STOP'}</text>
        <circle data-motor-light="" cx="70" cy="46" r="5" fill="#8497a6"/>
        <path d="M86 46h17m6 0h17m6 0h17" stroke="#9ebdce" stroke-width="5"/>
      </g></svg>`;
  }
  function paint(el,node,{rate,label,phase}){
    const drive=el.type==='analog-motor',active=!!rate;
    const shaft=node.querySelector('[data-shaft]');
    for(const k of ['fault','star','delta','main-only'])node.classList.toggle(k,k===phase);
    node.classList.toggle('on',active);
    node.classList.toggle('reverse',rate<0);
    node.classList.toggle('forward',rate>0);
    if(active&&!shaft.spin)shaft.spin=shaft.animate([{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],{duration:850,iterations:Infinity});
    if(shaft.spin&&shaft.spin.playbackRate!==rate)shaft.spin.playbackRate=rate;
    const display=drive?(Math.abs(rate)*(el.driveHz===60?60:50)).toFixed(1)+' Hz':active?(rate>0?'→ RUN':'← RUN'):phase==='fault'?'FAULT':'STOP';
    node.querySelector('[data-drive-display]').textContent=display;
    node.querySelector('[data-motor-mode]').textContent=phase==='star'?'Y':phase==='delta'?'Δ':'3~';
    node.querySelector('[data-motor-light]').setAttribute('fill',phase==='fault'?'#ff514c':active?'#36ffaa':'#869cad');
    node.querySelector('.hmi-motor-state').textContent=drive?(rate<0?'← ':rate>0?'→ ':'')+(100*Math.abs(rate)).toFixed(1)+' %':label;
  }
  return {markup,paint};
})();
