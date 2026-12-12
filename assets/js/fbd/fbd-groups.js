window.FBDGroups=(()=>{
  const chosen=new Set(), button=document.createElement('button'),menu=document.createElement('div');
  button.id='fbdSelect';button.textContent='⬚';button.title='Seleccionar y agrupar';
  button.setAttribute('aria-label',button.title);
  document.getElementById('deleteBtn').after(button);
  menu.id='fbdGroupMenu';menu.hidden=true;document.body.append(menu);
  let mode='',gesture=null;
  const nodeOf=el=>nodes.find(n=>n.el===el.closest('.node'));
  const family=n=>n.groupId?nodes.filter(m=>m.groupId===n.groupId):[n];
  function show(){
    for(const n of chosen) if(!nodes.includes(n)) chosen.delete(n);
    for(const n of nodes){
      n.el.classList.toggle('batch',chosen.has(n));
      n.el.classList.toggle('position-lock',!!n.locked);
    }
    button.classList.toggle('batch',!!mode||chosen.size>0);
    button.title=mode==='one'?'Toca bloques para seleccionar. Toca el fondo para terminar.':'Seleccionar y agrupar';
  }
  function clear(){chosen.clear();mode='';menu.hidden=true;show();}
  function pick(n,add=true){for(const m of family(n)) add?chosen.add(m):chosen.delete(m);}
  function remove(){
    if(simulation||!chosen.size) return false;
    for(const n of [...chosen]) if(nodes.includes(n)) removeNode(n);
    clearSelection();clear();pushHistory('eliminar selección');return true;
  }
  function command(key){
    if(simulation) return;
    menu.hidden=true;
    if(key==='clear') return clear();
    if(key==='area'||key==='one'||key==='all'){
      clearSelection();clear();
      if(key==='all') nodes.forEach(n=>chosen.add(n));
      else mode=key;
    }else{
      if(!chosen.size && selectedNode) pick(selectedNode);
      if(key==='delete') return remove();
      const group='g-'+crypto.randomUUID();
      for(const n of chosen){
        if(key==='group'&&chosen.size>1) n.groupId=group;
        if(key==='ungroup') delete n.groupId;
        if(key==='lock'||key==='unlock') n.locked=key==='lock';
      }
      if(key==='ungroup') chosen.clear();
      mode='';
      pushHistory('selección');
    }
    show();
  }
  for(const [key,text] of Object.entries({area:'Seleccionar por área',one:'Seleccionar uno por uno',all:'Seleccionar todo',group:'Agrupar',ungroup:'Desagrupar',lock:'Bloquear posición',unlock:'Desbloquear posición',delete:'Eliminar selección',clear:'Quitar selección'})){
    const item=document.createElement('button');
    item.type='button';item.dataset.action=key;item.textContent=text;
    item.onclick=()=>command(key);menu.append(item);
  }
  button.onclick=()=>{
    if(simulation)return;
    const r=button.getBoundingClientRect();
    menu.style.left=Math.max(5,Math.min(innerWidth-230,r.left))+'px';
    menu.style.top=r.bottom+3+'px';menu.hidden=!menu.hidden;
  };
  const box=document.createElement('div');box.id='fbdBox';document.body.append(box);
  function rect(e){
    const x=Math.min(e.clientX,gesture.x),y=Math.min(e.clientY,gesture.y);
    return {x,y,r:Math.max(e.clientX,gesture.x),b:Math.max(e.clientY,gesture.y)};
  }
  function block(e){e.preventDefault();e.stopImmediatePropagation();}
  const active=()=>document.body.classList.contains('mode-fbd')&&!simulation;
  window.addEventListener('pointerdown',e=>{
    if(!menu.contains(e.target)&&!button.contains(e.target)) menu.hidden=true;
    if(!active()||!e.isPrimary||e.button!==0)return;
    if(e.target.closest('#deleteBtn')&&chosen.size){block(e);return;}
    if(!canvas.contains(e.target))return;
    const n=nodeOf(e.target);
    if(mode==='area'){
      block(e);
      gesture={x:e.clientX,y:e.clientY,id:e.pointerId};
      canvas.setPointerCapture(e.pointerId);
    }else if(mode==='one'){
      block(e);
      if(n) pick(n,!chosen.has(n));else mode='';
      show();
    }else if(e.target.closest('.terminal')) clear();
    else if(!n||!chosen.has(n)){
      clear();
      if(n&&n.groupId){pick(n);show();}
    }
  },true);
  // Touch events also reach the legacy pan and block handlers on mobile.
  for(const name of ['touchstart','touchmove','touchend']){
    window.addEventListener(name,e=>{
      if(active() && (mode || gesture) && canvas.contains(e.target)) block(e);
    },{capture:true,passive:false});
  }
  window.addEventListener('pointermove',e=>{
    if(gesture?.id!==e.pointerId)return;
    block(e);const {x,y,r,b}=rect(e);
    Object.assign(box.style,{display:'block',left:x+'px',top:y+'px',width:r-x+'px',height:b-y+'px'});
  },true);
  window.addEventListener('pointerup',e=>{
    if(gesture?.id!==e.pointerId)return;
    block(e);const {x,y,r,b}=rect(e);
    for(const n of nodes){
      const q=n.el.getBoundingClientRect();
      if(q.left>=x&&q.right<=r&&q.top>=y&&q.bottom<=b) pick(n);
    }
    gesture=null;box.style.display='none';mode='';show();
  },true);
  window.addEventListener('pointercancel',()=>{gesture=null;box.style.display='none';});
  window.addEventListener('click',e=>{
    if(!active())return;
    if(e.target.closest('#deleteBtn')&&chosen.size){block(e);remove();}
    else if(mode && canvas.contains(e.target)) block(e);
  },true);
  window.addEventListener('keydown',e=>{
    if(!active()||e.target.closest('input,textarea,[contenteditable]')) return;
    if(e.key==='Escape') clear();
    if(e.key==='Delete'&&chosen.size){block(e);remove();}
  },true);
  window.addEventListener('simuplc-editor-mode-changed',clear);
  document.getElementById('simulate').addEventListener('click',clear,true);
  function begin(node){
    const set=chosen.has(node)?[...chosen]:family(node);
    if(set.some(n=>n.locked))return false;
    const members=set.map(n=>({n,x:parseFloat(n.el.style.left),y:parseFloat(n.el.style.top)}));
    const ids=new Set(set.map(n=>n.el));
    const bends=[];
    for(const c of connections){
      if(ids.has(c.from.closest('.node'))&&ids.has(c.to.closest('.node')))
        for(const p of c.bends)bends.push({p,x:p.x,y:p.y});
    }
    return (dx,dy)=>{
      for(const {n,x,y} of members){
        n.el.style.left=x+dx+'px';n.el.style.top=y+dy+'px';
      }
      for(const {p,x,y} of bends){p.x=x+dx;p.y=y+dy;}
    };
  }
  return {begin,clear,show,remove};
})();
