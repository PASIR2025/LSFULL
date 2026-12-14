window.HmiGear=(()=>{
  let seq=0;
  const ratio=m=>m.mechanical==='gear'?Math.max(1,Number(m.gearRatio)||10):1;
  function markup(m){
    const id='gearSide'+ ++seq;
    const gear=m.mechanical==='gear';
    return `<svg class="motor-section" viewBox="0 0 330 156" aria-label="Motor lateral">
      <defs>
        <linearGradient id="${id}" x2="0" y2="1"><stop stop-color="#0a3268"/><stop offset=".25" stop-color="#4390da"/><stop offset=".7" stop-color="#125498"/><stop offset="1" stop-color="#031832"/></linearGradient>
        <linearGradient id="${id}s" x2="0" y2="1"><stop stop-color="#30455a"/><stop offset=".22" stop-color="#e8f4ff"/><stop offset=".56" stop-color="#97a8b8"/><stop offset=".85" stop-color="#415061"/><stop offset="1" stop-color="#a7c0d0"/></linearGradient>
      </defs>
      <g fill="url(#${id})" stroke="#071b32" stroke-width="2">
        <path d="M30 119H160V147H30Z"/><rect x="20" y="142" width="153" height="10" rx="3"/>
        <rect x="4" y="36" width="174" height="98" rx="28"/>
        ${Array.from({length:10},(_,i)=>`<rect x="31" y="${39+i*9}" width="118" height="7" rx="3"/>`).join('')}
        <rect x="56" y="3" width="88" height="39" rx="5"/><rect x="62" y="9" width="76" height="26" rx="3" fill="#102434"/>
        <rect x="147" y="31" width="14" height="108" rx="4"/>
        <g fill="url(#${id}s)">
          <rect x="176" y="72" width="149" height="26"/>
          <rect x="187" y="55" width="46" height="60" rx="6"/>
          <rect x="204" y="55" width="12" height="60" fill="#ff9128"/>
          ${gear?`<rect x="227" y="23" width="81" height="121" rx="14"/>
          <circle cx="267" cy="85" r="38" fill="#293c51"/>
          <circle cx="267" cy="85" r="31"/>
          ${[239,295].map(x=>[36,131].map(y=>`<circle cx="${x}" cy="${y}" r="5"/>`).join('')).join('')}
          <g transform="translate(267 85)"><g data-output=""><path d="M0 0V-30" stroke="#ffbf19" stroke-width="7"/></g><circle r="9"/></g>`:''}
        </g>
        <g transform="translate(210 85) scale(.28 1)"><g data-shaft=""><path d="M0 -28V0" stroke="#ffef4e" stroke-width="11"/></g></g>
      </g>
      <text data-drive-display="" x="100" y="28" text-anchor="middle" fill="#bdfff5" font-size="15" font-weight="bold"/>
      <circle data-motor-light="" cx="46" cy="22" r="6"/>
    </svg>`;
  }
  function attach(elements,width,height){
    for(const m of elements)if(m.homeMirror)m.homeMirror=false;
    for(const belt of elements){
      if(belt.type!=='conveyor'||!['left','right'].includes(belt.mount))continue;
      const motor=elements.find(m=>m.id===belt.motorId&&m.mechanical==='gear');
      if(!motor||motor.pinned)continue;
      const sign=belt.mount==='left'?-1:1;
      const angle=(belt.rotation||0)*Math.PI/180;
      const d=sign*(belt.w/2+motor.w/2-6);
      // Reserve room for the drive on short canvases when docking horizontally.
      if(!belt.pinned&&Math.abs(Math.cos(angle))>.99&&belt.w+motor.w-6<=width){
        const left=sign*Math.cos(angle)<0;
        belt.x=left?Math.max(belt.x,motor.w-6):Math.min(belt.x,width-belt.w-motor.w+6);
      }
      motor.rotation=belt.rotation||0;
      motor.homeMirror=sign===1;
      motor.x=Math.max(0,Math.min(width-motor.w,belt.x+(belt.w-motor.w)/2+d*Math.cos(angle)-motor.h*.12*Math.sin(angle)));
      motor.y=Math.max(24,Math.min(height-motor.h,belt.y+(belt.h-motor.h)/2+d*Math.sin(angle)+motor.h*.12*Math.cos(angle)));
    }
  }
  function paint(m,node,rate){
    if(m.mechanical!=='gear'&&m.mechanical!=='coupled')return;
    const svg=node.querySelector('.motor-section');
    svg.style.transform=m.homeMirror?'scaleX(-1)':'';
    const display=svg.querySelector('text');
    display.style.transform=m.homeMirror?'translateX(200px) scaleX(-1)':'';
    const output=svg.querySelector('[data-output]');
    if(!output)return;
    const speed=rate/ratio(m);
    if(speed&&!output.spin)output.spin=output.animate([{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],{duration:320,iterations:Infinity});
    if(output.spin){
      output.spin.playbackRate=Math.abs(speed);
      const direction=speed<0?'reverse':'normal';
      if(speed&&output.spin.effect.getTiming().direction!==direction){
        const fraction=(output.spin.currentTime||0)%320;
        output.spin.effect.updateTiming({direction});
        output.spin.currentTime=320-fraction;
      }
    }
    node.querySelector('.hmi-motor-state').textContent+=' · '+Math.round(Math.abs(speed)*(m.nominalRpm||1800))+' rpm';
  }
  return {markup,attach,paint,ratio};
})();
