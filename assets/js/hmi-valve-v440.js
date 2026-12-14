// Section view. The gate travels the full 26-unit bore at 100% command.
window.HmiValve = (() => {
  let seq=0;
  function markup(proportional){
    const id='flowValve'+ ++seq;
    const grad=(k,colors,horizontal=false)=>`<linearGradient id="${id+k}" ${horizontal?'':'x2="0" y2="1"'}>${colors.map((c,i)=>`<stop offset="${i/(colors.length-1)}" stop-color="${c}"/>`).join('')}</linearGradient>`;
    const steel=['#344857','#b4c4ce','#f6fbff','#a3b4be','#788896','#394c5a','#8497a3'];
    const accent=proportional?['#103f57','#18aeb6','#58ede4','#0f898f','#0c4658']:['#1c3954','#327ebc','#89d6ff','#25689c','#142e4b'];
    const fill=k=>'url(#'+id+k+')';
    const bolts=(x,y)=>`<circle cx="${x}" cy="${y}" r="3.4" fill="${fill('h')}"/>`;
    return `<svg class="valve-section" viewBox="0 0 240 150" aria-label="${proportional?'Válvula proporcional':'Válvula digital'}">
      <defs>${grad('h',steel)}${grad('v',steel,true)}${grad('a',accent,true)}
      <radialGradient id="${id}cast" cx=".35" cy=".2" r=".86">
        <stop stop-color="#f3faff"/><stop offset=".45" stop-color="#8b9daa"/><stop offset=".92" stop-color="#304454"/><stop offset="1" stop-color="#a6b8c5"/>
      </radialGradient></defs>
      <g stroke="#1d3344" stroke-width="1.6" fill="${fill('h')}">
        <path d="M6 92H234V124H6Z"/>
        <path fill="${fill('cast')}" d="M49 88Q78 92 94 69H146Q162 92 191 88V128Q162 124 144 142Q120 154 96 142Q78 124 49 128Z"/>
        ${[0,1].map(i=>`<g transform="${i?'translate(240 0) scale(-1 1)':''}">
          <rect x="5" y="89" width="9" height="38" rx="2"/>
          <rect x="34" y="78" width="12" height="60" rx="3"/>
          <rect x="48" y="78" width="13" height="60" rx="3"/>
          ${[84,132].map(y=>`<rect x="30" y="${y-2}" width="35" height="4" rx="1" fill="${fill('v')}"/>`).join('')}
        </g>`).join('')}
        <path d="M84 94H156Q162 94 162 100V116Q162 122 156 122H84Q78 122 78 116V100Q78 94 84 94Z" fill="#102534"/>
        <rect data-bore="" x="80" y="95" width="80" height="26" rx="4" fill="#13ceac"/>
        <rect x="100" y="35" width="40" height="39" rx="4" fill="#162a38"/>
        <g data-gate="" style="transition:transform .22s ease-out">
          <rect x="114" y="36" width="12" height="63" fill="${fill('v')}"/>
          <rect x="104" y="92" width="32" height="30" rx="3" fill="${fill('v')}"/>
          <path d="M107 118H133" stroke="#263748" stroke-width="4"/>
        </g>
        <rect x="88" y="64" width="64" height="12" rx="3"/>
        ${bolts(95,70)}${bolts(145,70)}
        <rect x="83" y="8" width="74" height="35" rx="8" fill="${fill('a')}"/>
        <rect x="80" y="34" width="80" height="9" rx="3"/>
        ${proportional?`<path d="M66 23Q67 3 120 3T174 23Z" fill="${fill('a')}"/><rect x="63" y="21" width="114" height="7" rx="3"/>`:
        `<rect x="151" y="14" width="18" height="17" rx="2" fill="#263642"/><rect x="169" y="18" width="9" height="9" rx="2"/>`}
        <rect x="108" y="14" width="24" height="16" rx="4" fill="#0c2331"/>
        <circle data-position-lamp="" cx="120" cy="22" r="5.5" fill="#ff664d"/>
        <path d="M85 108H98M142 108H155L150 103M155 108L150 113" fill="none" stroke="#e0faff" stroke-width="2"/>
      </g>
    </svg>`;
  }
  function paint(node,rate){
    const svg=node.querySelector('.valve-section');
    if(!svg||svg.dataset.rate===String(rate))return;
    svg.dataset.rate=rate;
    svg.querySelector('[data-gate]').style.transform='translateY('+(-30*rate)+'px)';
    svg.querySelector('[data-position-lamp]').setAttribute('fill',rate<=0?'#ff654e':rate<1?'#ffcf47':'#42ffaf');
    svg.querySelector('[data-bore]').setAttribute('opacity',rate>0 ? .45+.55*rate : 0);
    const state=node.querySelector('.hmi-valve-state');
    if(state)state.textContent=rate>0?'ABIERTA':'CERRADA';
  }
  return {markup,paint};
})();
