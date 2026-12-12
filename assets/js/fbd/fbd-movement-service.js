(function(global){
  'use strict';
  if(global.SimuPLCFBDMovement) return;

  var adapter=global.SimuPLCFBDAdapter;
  if(!adapter){ console.error('[SimuPLC FBD] Adaptador de movimiento no disponible.'); return; }
  var stats={bound:0,mouseMoves:0,touchMoves:0,completed:0};
  var positionTransformer=null;

  function transformPosition(x,y){
    var transform=positionTransformer || global.__SimuPLCFBDPositionTransformer;
    if(typeof transform!=='function') return {x:x,y:y};
    try{
      var result=transform(x,y);
      return result && Number.isFinite(result.x) && Number.isFinite(result.y) ? result : {x:x,y:y};
    }catch(_e){ return {x:x,y:y}; }
  }

  function bind(el,node){
    if(!el || !node || el.__simuplcFbdMovementBound) return false;
    el.__simuplcFbdMovementBound=true;
    stats.bound++;
    var sx=0,sy=0,ix=0,iy=0,dragging=false,raf=0,px=0,py=0;

    // Measure once on the first move, never on a simple tap or per frame.
    let guides=null,moveSet=null;
    function measure(){
      const scale=adapter.getScale(), rect=el.getBoundingClientRect();
      const xs=[],ys=[];
      const pins=block=>Array.from(block.querySelectorAll('.terminal')).filter(pin=>pin.getClientRects().length);
      const moving=pins(el).map(pin=>{
        const r=pin.getBoundingClientRect();
        return {output:pin.classList.contains('output'),y:r.top+r.height/2};
      });
      for(const other of document.querySelectorAll('#workspace .node')){
        if(other===el||other.classList.contains('batch')) continue;
        const r=other.getBoundingClientRect();
        xs.push(ix+(r.left+r.width/2-rect.left-rect.width/2)/scale);
        for(const pin of pins(other)){
          const output=pin.classList.contains('output');
          const box=pin.getBoundingClientRect();
          for(const own of moving){
            if(own.output!==output) ys.push(iy+(box.top+box.height/2-own.y)/scale);
          }
        }
      }
      return {xs,ys};
    }
    function position(){
      if(px===ix && py===iy) return {x:ix,y:iy};
      const point=transformPosition(px,py);
      if(!guides) guides=measure();
      function nearest(value,targets,fallback){
        let best=fallback,d=7/adapter.getScale();
        for(const target of targets){
          const delta=Math.abs(value-target);
          if(delta<d){best=target;d=delta;}
        }
        return best;
      }
      return {x:nearest(px,guides.xs,point.x),y:nearest(py,guides.ys,point.y)};
    }
    function applyPos(){
      raf=0;
      var point=position();
      if(moveSet) moveSet(point.x-ix,point.y-iy);
      el.style.left=point.x+'px';
      el.style.top=point.y+'px';
      try{ document.body.classList.add('dragging-node'); }catch(_e){}
      adapter.updateConnections();
    }
    function queuePos(nx,ny){
      px=nx; py=ny;
      if(!raf) raf=requestAnimationFrame(applyPos);
    }
    function begin(clientX,clientY){
      moveSet=global.FBDGroups?.begin(node);
      if(moveSet===false)return;
      guides=null;
      sx=clientX; sy=clientY;
      ix=parseFloat(el.style.left)||0; iy=parseFloat(el.style.top)||0;
      px=ix; py=iy;
      dragging=true;
      try{ document.body.classList.add('dragging-node'); }catch(_e){}
    }
    function finish(){
      try{ global.__libGestureActive=false; }catch(_e){}
      if(raf){ cancelAnimationFrame(raf); raf=0; }
      var point=position();
      if(moveSet) moveSet(point.x-ix,point.y-iy);
      el.style.left=point.x+'px'; el.style.top=point.y+'px';
      adapter.flushConnections();
      try{ document.body.classList.remove('dragging-node'); }catch(_e){}
      dragging=false;
      stats.completed++;
    }

    function onMouseMove(event){
      if(!dragging) return;
      queuePos(ix+(event.clientX-sx)/adapter.getScale(),iy+(event.clientY-sy)/adapter.getScale());
      stats.mouseMoves++;
    }
    function onMouseUp(){
      if(!dragging) return;
      finish();
      document.removeEventListener('mousemove',onMouseMove);
      document.removeEventListener('mouseup',onMouseUp);
    }
    el.addEventListener('mousedown',function(event){
      if(event.button!==0) return;
      if(event.target && event.target.closest && event.target.closest('.node-associated-description,.fbd-free-text')) return;
      if(event.target.closest('.terminal,button,input,textarea,select,[contenteditable]')) return;
      if(adapter.getSimulation()) return;
      if(adapter.getSelectedNode()!==node) global.SimuPLCFBDSelection.selectNode(node);
      event.preventDefault();
      begin(event.clientX,event.clientY);
      if(!dragging) return;
      document.addEventListener('mousemove',onMouseMove);
      document.addEventListener('mouseup',onMouseUp);
    });

    function onTouchMove(event){
      if(!dragging) return;
      var touch=event.changedTouches && event.changedTouches[0];
      if(!touch) return;
      queuePos(ix+(touch.clientX-sx)/adapter.getScale(),iy+(touch.clientY-sy)/adapter.getScale());
      stats.touchMoves++;
      if(event.cancelable) event.preventDefault();
    }
    function onTouchEnd(){
      if(!dragging) return;
      finish();
      document.removeEventListener('touchmove',onTouchMove);
      document.removeEventListener('touchend',onTouchEnd);
      document.removeEventListener('touchcancel',onTouchEnd);
    }
    el.addEventListener('touchstart',function(event){
      if(event.touches.length!==1) return;
      if(event.target && event.target.closest && event.target.closest('.node-associated-description,.fbd-free-text')) return;
      if(event.target.closest('.terminal,button,input,textarea,select,[contenteditable]')) return;
      if(adapter.getSimulation()) return;
      if(adapter.getSelectedNode()!==node) global.SimuPLCFBDSelection.selectNode(node);
      var touch=event.changedTouches && event.changedTouches[0];
      if(!touch) return;
      begin(touch.clientX,touch.clientY);
      if(!dragging) return;
      document.addEventListener('touchmove',onTouchMove,{passive:false});
      document.addEventListener('touchend',onTouchEnd);
      document.addEventListener('touchcancel',onTouchEnd);
      event.stopPropagation();
      if(event.cancelable) event.preventDefault();
    },{passive:false});
    return true;
  }

  global.SimuPLCFBDMovement=Object.freeze({
    bind:bind,
    setPositionTransformer:function(transform){ positionTransformer=typeof transform==='function' ? transform : null; },
    getDiagnostics:function(){ return {ok:true,module:'fbd-movement-service',stats:Object.assign({},stats)}; }
  });
})(window);
