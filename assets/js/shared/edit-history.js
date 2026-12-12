// Store design snapshots only, scoped to this editor and this page session.
(()=>{
  const ladder=!!document.getElementById('ladderCanvas');
  const anchor=document.getElementById(ladder?'deleteElement':'undoBtn');
  if(!anchor) return;
  const back=ladder?document.createElement('button'):anchor;
  const forward=document.createElement('button');
  if(ladder) anchor.after(back);
  back.after(forward);
  let list=[],index=-1,busy=false,timer=0;
  const running=()=>ladder?state.simulationOn:simulation;
  function read(){
    const data=ladder?getLadderProject():window.serializeFBD();
    delete data.savedAt;
    if(ladder) delete data.proZoom;
    else {
      if(data.settings) delete data.settings.view;
      // Transient input presses are not design changes.
      for(const node of data.nodes) delete node.active;
    }
    return JSON.stringify(data);
  }
  function remote(){
    return !ladder && document.body.classList.contains('mode-ladder')
      ? document.getElementById('ladderFrame')?.contentWindow?.EditorHistory : null;
  }
  function status(){return {undo:!busy&&!running()&&index>0,redo:!busy&&!running()&&index<list.length-1};}
  function refresh(){
    const flags=remote()?.status()||status();
    back.disabled=!flags.undo;
    forward.disabled=!flags.redo;
    if(ladder && window.parent!==window) window.parent.EditorHistory?.refresh();
  }
  function record(){
    clearTimeout(timer);timer=0;
    if(busy||running()) return refresh();
    const data=read();
    if(data!==list[index]){
      list.splice(index+1);
      list.push(data);
      if(list.length>60) list.shift();
      index=list.length-1;
    }
    refresh();
  }
  function schedule(){
    if(!busy){clearTimeout(timer);timer=setTimeout(record,35);}
  }
  function step(delta){
    if(!ladder&&document.body.classList.contains('mode-ladder')) return remote()?.step(delta);
    if(!ladder&&!document.body.classList.contains('mode-fbd')) return;
    if(busy||running()) return;
    record();
    const target=index+delta;
    if(!list[target]) return;
    busy=true;
    refresh();
    try{
      const data=JSON.parse(list[target]);
      if(ladder){
        data.proZoom=state.proZoom;
        if(!setLadderProject(data)) throw Error('Ladder');
      }else{
        window.FBDGroups?.clear();
        clearSelection();
        if(window.deserializeFBD(data)===false) throw Error('FBD');
      }
      index=target;
      list[index]=read();
    }finally{busy=false;refresh();}
  }
  for(const [button,id,label,glyph,delta] of [[back,'undoBtn','Deshacer','↶',-1],[forward,'redoBtn','Rehacer','↷',1]]){
    button.id=id;button.type='button';button.title=label;
    button.setAttribute('aria-label',label);
    if(ladder) button.className='btn secondary';
    button.textContent=glyph;
    button.addEventListener('click',e=>{e.stopImmediatePropagation();step(delta);},true);
  }
  function reset(){
    if(busy)return;
    list=[];index=-1;
    schedule();
  }
  window.EditorHistory={record,schedule,step,refresh,status,reset};
  if(!ladder) window.addEventListener('simuplc-editor-mode-changed',()=>requestAnimationFrame(refresh));
  window.addEventListener('keydown',e=>{
    if(!ladder&&!document.body.matches('.mode-fbd,.mode-ladder')) return;
    if(!(e.ctrlKey||e.metaKey)||e.target.closest?.('input,textarea,select,[contenteditable]')) return;
    const key=e.key.toLowerCase();
    if(key!=='z'&&key!=='y') return;
    e.stopImmediatePropagation();e.preventDefault();
    step(key==='y'||e.shiftKey?1:-1);
  },true);
  for(const event of ['pointerup','click','change','keyup']){
    window.addEventListener(event,e=>{
      if(e.target===back||e.target===forward||(!ladder&&!document.body.classList.contains('mode-fbd'))) return;
      schedule();
    },true);
  }
  window.addEventListener('pointerdown',()=>{if(timer && !busy) record();},true);
  record();
})();
