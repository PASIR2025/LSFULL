// Orthogonal geometry only. Editors own terminal validation and serialization.
window.BranchRoutes=(()=>{
  function axis(a,b){return Math.abs(a.x-b.x)<.05?'x':'y';}
  function overlap(a,b,c,d){
    const k=axis(a,b), t=k==='x'?'y':'x';
    if(axis(c,d)!==k || Math.abs(c[k]-a[k])>.1) return false;
    return Math.min(Math.max(a[t],b[t]),Math.max(c[t],d[t]))>
      Math.max(Math.min(a[t],b[t]),Math.min(c[t],d[t]))+.1;
  }
  function branch(points,i,p,end,side,lead){
    const a=points[i], b=points[i+1], k=axis(a,b), t=k==='x'?'y':'x';
    const q={[k]:a[k],[t]:Math.min(Math.max(a[t],b[t]),Math.max(Math.min(a[t],b[t]),p[t]))};
    const path=[...points.slice(0,i+1),q];
    if(k==='y'){
      if(Math.abs(end.y-q.y)<.05){
        const x=end.x+side*lead;
        path.push({x:q.x,y:q.y+lead},{x,y:q.y+lead},{x,y:end.y});
      }else path.push({x:q.x,y:end.y});
    }else if(Math.abs(end.y-q.y)>.05){
      const x=end.x+side*lead;
      path.push({x,y:q.y},{x,y:end.y});
    }
    return [...path,end];
  }
  function shift(pts,i,value,lead){
    const a=pts[i],b=pts[i+1],k=axis(a,b);
    const u={...a,[k]:value},v={...b,[k]:value};
    const before=pts.slice(0,i),after=pts.slice(i+2);
    const dx=Math.sign(b.x-a.x)*Math.min(lead,Math.abs(b.x-a.x)/4);
    if(!before.length){
      before.push(a);
      if(k==='y'){u.x+=dx;before.push({x:u.x,y:a.y});}
    }
    if(!after.length){
      after.push(b);
      if(k==='y'){v.x-=dx;after.unshift({x:v.x,y:b.y});}
    }
    return [...before,u,v,...after];
  }
  return {axis,overlap,branch,shift};
})();
