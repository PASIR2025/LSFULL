window.FBDLabels=(()=>{
  const all=()=>connections.flatMap(c=>[c.srcBranch,c.dstBranch]).filter(Boolean);
  function origin(b){
    const el=b.pinEl.closest('.node');
    return {x:parseFloat(el.style.left)||0,y:parseFloat(el.style.top)||0};
  }
  function place(b){
    const pin=terminalEdge(b.pinEl), source=b.pinEl.classList.contains('output');
    const w=b.tagEl.offsetWidth/2,h=b.tagEl.offsetHeight/2;
    b.tagEl.classList.toggle('conn-tag-src',source);
    b.owner=origin(b);
    b.tx=pin.x+(source?1:-1)*(w+(source?106:48));
    b.ty=pin.y-(source?125:0);
    const occupied=all().filter(t=>t!==b).map(t=>[t.tx-t.tagEl.offsetWidth/2,t.ty-32,t.tx+t.tagEl.offsetWidth/2,t.ty+32]);
    for(const n of nodes){
      const {left,top}=n.el.style,x=parseFloat(left),y=parseFloat(top);
      occupied.push([x,y,x+n.el.offsetWidth,y+n.el.offsetHeight]);
    }
    const free=y=>!occupied.some(([l,t,r,d])=>b.tx+w+14>l && b.tx-w-14<r && y+h+12>t && y-h-12<d);
    const base=b.ty;
    for(let i=0;i<=occupied.length+10;i++){
      const y=base-96*i;
      if(y>=h && free(y)){b.ty=y;return;}
      if(y<h) break;
    }
    b.ty=pin.y+125;
    while(!free(b.ty)) b.ty+=96;
  }
  function snap(b,x,y){
    let dx=7/scale,dy=dx,tx=x,ty=y;
    for(const tag of all()){
      if(tag===b) continue;
      if(Math.abs(tag.tx-x)<dx){dx=Math.abs(tag.tx-x);tx=tag.tx;}
      if(Math.abs(tag.ty-y)<dy){dy=Math.abs(tag.ty-y);ty=tag.ty;}
    }
    const pin=terminalEdge(b.pinEl);
    if(Math.abs(pin.y-y)<dy) ty=pin.y;
    b.tx=tx;b.ty=ty;
  }
  function render(b){
    const p=terminalEdge(b.pinEl),pos=origin(b);
    if(b.owner){
      const dx=pos.x-b.owner.x,dy=pos.y-b.owner.y;
      b.tx+=dx;b.ty+=dy;
      if(dx||dy) for(const v of b.bends){v.x+=dx;v.y+=dy;}
    }
    b.owner=pos;
    const source=b.pinEl.classList.contains('output');
    const x=b.tx+b.tagEl.offsetWidth*(source?-.38:.5),y=b.ty;
    const points=[p];
    if(b.bends.length){
      for(const v of b.bends) points.push({x:v.x,y:points.at(-1).y},v);
      points.push({x:points.at(-1).x,y});
    }else{
      const stem=p.x+(source?35:-22);
      points.push({x:stem,y:p.y});
      if(source?x<=stem:x>=stem){
        const detour=p.y+(y>=p.y?-1:1)*75, approach=x+(source?-32:32);
        points.push({x:stem,y:detour},{x:approach,y:detour},{x:approach,y});
      }else points.push({x:stem,y});
    }
    points.push({x,y});
    const d=points.map(({x,y},i)=>(i?'L':'M')+x+','+y).join(' ');
    b.path.setAttribute('d',d);b.hit.setAttribute('d',d);
    b.tagEl.style.left=b.tx+'px';b.tagEl.style.top=y+'px';
    if(source) window.FBDRoutes?.label(b.path,points);
  }
  return {place,snap,render};
})();
