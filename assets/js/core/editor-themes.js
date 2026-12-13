// Appearance belongs to the browser profile, never to an electrical project.
(()=>{
  const root=document.documentElement;
  const palettes={
    original:['Original','#ffffff','#e1e5eb','#bac4d0','#f6f8fa','#172334'],
    logosoft:['LOGO','#eef2f6','#cfd9e4','#b4c2d0','#dce6f0','#213852'],
    plomo:['Plomo Pro','#e3e7eb','#c8cfd6','#aeb8c2','#d4dae0','#21303f'],
    graphite:['Grafito industrial','#2d343b','#414951','#56616e','#232a32','#eef4fa',true],
    deep:['Negro profundo','#101419','#222c35','#37424f','#191f27','#e3edf7',true]
  };
  const key='simuplc_editor_theme_v1';
  const valid=id=>Object.hasOwn(palettes,id);
  function initial(){
    try{
      const saved=localStorage.getItem(key);
      if(valid(saved))return saved;
      const c=JSON.parse(localStorage.getItem('simuplc_control_editor_preferences_v1')||'null');
      if(c?.theme==='dark'||c?.theme==='gray')return c.darkCanvas==='deep'?'deep':'graphite';
      if(c?.theme==='light')return 'original';
      const old=localStorage.getItem('logicsoft:theme')||localStorage.getItem('logicsoft.theme.two');
      if(old==='dark')return 'graphite';
      if(valid(old))return old;
    }catch(_){}
    return null;
  }
  const savedTheme=initial();
  let current=savedTheme||'graphite';
  // Preserve a legacy FBD choice even if Control later saves unrelated settings.
  try{
    if(savedTheme&&!valid(localStorage.getItem(key)))localStorage.setItem(key,current);
  }catch(_){}
  let lastStyle;
  function hostStyle(){
    const style=document.body.classList.contains('mode-hmi')?'original':
      (root.classList.contains('night-sheet')?'dark':current);
    if(style===lastStyle)return;
    lastStyle=style;
    for(const name of ['logosoft','plomo','dark'])
      root.classList.toggle('theme-'+name,name===style);
  }
  function apply(id){
    current=id;
    const [label,sheet,grid,major,panel,ink,dark=false]=palettes[id];
    root.dataset.appearance=id;
    root.classList.toggle('night-sheet',dark);
    for(const [name,value] of Object.entries({sheet,grid,major,panel,ink}))
      root.style.setProperty('--shared-'+name,value);
    const editor=document.body?.dataset.themeEditor;
    if(!editor)return;
    if(editor==='fbd')hostStyle();
    const btn=document.getElementById('sharedThemeBtn');
    if(btn){
      btn.title='Tema compartido · '+label;
      btn.setAttribute('aria-label',btn.title);
      btn.textContent=label+' ▾';
    }
    window.dispatchEvent(new CustomEvent('editor-theme',{detail:{id,dark,ink,grid,major}}));
  }
  function choose(id){
    if(!valid(id))return;
    if(parent!==window){
      try{if(parent.SimuThemes&&parent.location.origin===location.origin)return parent.SimuThemes.choose(id);}catch(_){}
    }
    try{localStorage.setItem(key,id);}catch(_){}
    apply(id);
    for(const name of ['controlFrame','ladderFrame']){
      const frame=document.getElementById(name);
      if(frame)frame.contentWindow.postMessage({type:'simuplc-theme',id},location.origin);
    }
  }
  function firstThemeTip(open){
    const settings=document.getElementById('editorSettingsBtn');
    if(savedTheme||!settings)return;
    const observer=new IntersectionObserver(entries=>{
      if(!entries.some(entry=>entry.isIntersecting))return;
      observer.disconnect();
      try{
        if(localStorage.getItem(key))return;
        localStorage.setItem(key,current);
      }catch(_){return;}
      const tip=document.createElement('div');
      tip.id='firstThemeTip';
      tip.innerHTML='<button type="button">Puedes cambiar el tema aquí <span aria-hidden="true">→ 🎨</span></button><button type="button" aria-label="Cerrar ayuda">×</button>';
      document.body.append(tip);
      const toolbar=document.getElementById('toolbar');
      function position(){
        const r=settings.getBoundingClientRect(), center=r.left+r.width/2;
        const visible=r.left>=0&&r.right<=innerWidth;
        const left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-8,(visible?center:innerWidth/2)-tip.offsetWidth/2));
        tip.style.left=left+'px';
        tip.style.top=toolbar.getBoundingClientRect().bottom+12+'px';
        tip.style.setProperty('--point',center-left+'px');
        tip.classList.toggle('points-up',visible);
      }
      const events=new AbortController();
      const opts={signal:events.signal};
      function close(){events.abort();tip.remove();}
      tip.firstChild.onclick=()=>{close();open.click();};
      tip.lastChild.onclick=close;
      document.addEventListener('pointerdown',e=>{if(!tip.contains(e.target))close();},{...opts,capture:true});
      document.addEventListener('keydown',e=>{if(e.key==='Escape')close();},opts);
      toolbar.addEventListener('scroll',position,opts);
      window.addEventListener('resize',position,opts);
      position();
    });
    observer.observe(document.getElementById('toolbar'));
  }
  window.SimuThemes={choose,get id(){return current;}};
  addEventListener('message',e=>{
    if(e.origin===location.origin&&e.source===parent&&e.data?.type==='simuplc-theme'&&valid(e.data.id)&&current!==e.data.id)apply(e.data.id);
  });
  addEventListener('lsfull:storage',e=>{
    if(e.detail.key!==key)return;
    const id=initial()||'graphite';
    if(id!==current)apply(id);
  });
  document.addEventListener('DOMContentLoaded',()=>{
    const editor=root.dataset.themeEditor;
    document.body.dataset.themeEditor=editor;
    if(editor==='fbd'){
      window.addEventListener('simuplc-editor-mode-changed',hostStyle);
    }
    const btn=editor==='control'&&document.getElementById('sharedThemeBtn');
    if(!btn){apply(current);return;}
    const menu=document.createElement('dialog');
    menu.id='sharedThemes';
    menu.setAttribute('aria-label','Tema de los editores');
    menu.innerHTML='<header>Tema de los editores<button type="button" aria-label="Cerrar">×</button></header><small>Control · Ladder · FBD</small>';
    menu.querySelector('button').onclick=()=>menu.close();
    for(const [id,[label,sheet]] of Object.entries(palettes)){
      const option=document.createElement('button');
      option.type='button';option.dataset.theme=id;
      option.innerHTML='<i></i>'+label;
      option.firstChild.style.background=sheet;
      option.onclick=()=>{menu.close();choose(id);};
      menu.append(option);
    }
    document.body.append(menu);
    menu.onclick=e=>{if(e.target===menu)menu.close();};
    btn.onclick=()=>{
      for(const b of menu.querySelectorAll('[data-theme]'))b.setAttribute('aria-pressed',String(b.dataset.theme===current));
      menu.showModal();
      menu.querySelector('[aria-pressed=true]').focus();
    };
    apply(current);
    firstThemeTip(btn);
  });
})();
