// The flange is also the network anchor. The drive shows simulated output Hz.
window.HmiPump=(()=>{
  let serial=0;
  function markup(drive){
    const id='centrifugal'+ ++serial;
    const grad=(name,colors)=>`<linearGradient id="${id+name}" x2="0" y2="1">${colors.map((c,i)=>`<stop offset="${i/(colors.length-1)}" stop-color="#${c}"/>`).join('')}</linearGradient>`;
    const fill=k=>'url(#'+id+k+')';
    return `<svg class="pump-section" viewBox="0 0 270 146" aria-label="Bomba centrífuga${drive?' con variador':''}">
      <defs>
        ${grad('metal',['405663','eef9ff','9eadb6','455967','233949'])}
        ${grad('cast',['132f4c','538ebb','215781','0d3358','071f38'])}
        ${grad('base',['829dab','233944','162936'])}
      </defs>
      <g stroke="#10283d" stroke-width="2" fill="${fill('metal')}">
        <path d="M40 110v22h68v-22M164 110v22h48v-22"/>
        <rect x="19" y="130" width="215" height="13" rx="4" fill="${fill('base')}"/>
        <rect x="100" y="60" width="65" height="44" rx="6"/>
        <rect x="4" y="43" width="123" height="78" rx="24" fill="${fill('cast')}"/>
        ${Array.from({length:11},(_,i)=>`<rect x="${19+i*9}" y="44" width="6" height="76" rx="3" fill="${fill('cast')}" stroke-width="1"/>`).join('')}
        <rect x="119" y="42" width="13" height="80" rx="5"/>
        <rect x="174" y="9" width="28" height="52"/>
        <rect data-pump-port="" x="162" y="3" width="52" height="11" rx="3"/>
        <path d="M231 69h30v26h-30Z"/><rect data-pump-inlet="" x="257" y="60" width="10" height="44" rx="2"/>
        <circle cx="188" cy="82" r="51" fill="${fill('cast')}"/>
        <circle cx="188" cy="82" r="43"/><circle cx="188" cy="82" r="34" fill="#082436"/>
        ${Array.from({length:8},(_,i)=>`<circle transform="rotate(${45*i} 188 82)" cx="188" cy="35" r="3.2" stroke-width="1"/>`).join('')}
        <g transform="translate(188 82)">
          <g class="hmi-pump-impeller" fill="#5bdde5" stroke="#bcffff" stroke-width="1">
          ${Array.from({length:6},(_,i)=>`<path transform="rotate(${60*i})" d="M0 -6Q-4 -23 15 -27Q5 -19 8 -5Z"/>`).join('')}
          </g>
          <circle r="9"/><circle r="4" fill="#243c4d"/>
        </g>
        ${drive?`<rect x="14" y="3" width="103" height="51" rx="6" fill="${fill('base')}"/>
          <rect x="21" y="9" width="89" height="26" rx="3" fill="#051e25"/>
          <text data-hz="" x="65" y="28" fill="#7effce" stroke="none" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="18">0.0 Hz</text>
          <path d="M48 44h13m5 0h13m5 0h13" stroke="#93afc1" stroke-width="5"/>`:
          '<rect x="37" y="22" width="55" height="31" rx="5"/><rect x="43" y="28" width="43" height="19" rx="4" fill="#193042"/>'}
        <circle data-run="" cx="${drive?32:65}" cy="${drive?44:37}" r="5" fill="#80949e"/>
      </g></svg>`;
  }
  function paint(node,el,rate){
    const lamp=node.querySelector('[data-run]');
    lamp.setAttribute('fill',rate>0?'#38ff93':'#80949e');
    const display=node.querySelector('[data-hz]');
    if(display)display.textContent=(rate*(el.driveHz===60?60:50)).toFixed(1)+' Hz';
  }
  return {markup,paint};
})();
