"""Exercise routing in Chromium with real mouse and CDP touch events."""
from pathlib import Path
import runpy,sys
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
url='https://pasir2025.github.io/LSFULL/' if '--live' in sys.argv else suite['url']

def check(browser,w,h):
    touch=w<1000
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,service_workers='block')
    page.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) and r.request.method=='GET' else r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    session=page.context.new_cdp_session(page)
    def drag(x,y,dx,dy):
        assert 0<x<w and 0<y<h
        if touch:
            def send(event,pts):
                session.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=pts))
            send('touchStart',[dict(x=x,y=y)])
            for i in range(1,6):
                send('touchMove',[dict(x=x+dx*i/5,y=y+dy*i/5)])
            send('touchEnd',[])
        else:
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x+dx,y+dy,steps=5)
            page.mouse.up()
        page.wait_for_timeout(160)
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_timeout(2900)
    ev=page.evaluate
    ev('modeFBDBtn.click()')
    assert ev('!FBDGridSnap.isEnabled()')
    ev('FBDGridSnap.setEnabled(true)')
    page.wait_for_timeout(850)
    ev("""()=>{panX=10;panY=105;scale=.45;updateTransform();
      createNode('and',40,70);createNode('or',640,625);
      createNode('and',35,340);createNode('or',690,340);
      const wire=(a,b)=>SimuPLCFBDWiring.create(nodes[a].output,nodes[b].inputs[0]);
      wire(0,1);wire(2,3);updateConnections();
      window.pos=(i,f)=>{let p=connections[i].path,q=p.getPointAtLength(p.getTotalLength()*f);
      let t=new DOMPoint(q.x,q.y).matrixTransform(p.getScreenCTM());return [t.x,t.y,document.elementFromPoint(t.x,t.y)?.getAttribute('class')]};
    }""")
    page.wait_for_timeout(300)
    assert ev("document.querySelectorAll('#wires .fbd-crest').length===1 && connections[1].path.getAttribute('d').includes(' a')")
    x,y,target=ev('pos(0,.36)')
    assert target.startswith('wire')
    drag(x,y,36,0)
    assert ev("Math.abs(connections[0].bends[0]?.x-415)<1")
    x,y,target=ev('pos(0,.14)')
    drag(x,y,0,40)
    assert ev("Math.abs(connections[0].bends[1]?.y-161)<2")
    assert ev("getComputedStyle(connections[0].path.previousElementSibling).strokeDasharray!=='none'")
    assert ev("connections[0].selected && connections[1].bends.length===0")
    if w==390: page.screenshot(path='/tmp/fbd-wire.png')
    saved=ev('serializeFBD()')
    assert saved['connections'][0]['bends']
    ev('async data=>{await deserializeFBD(data);updateConnections()}',saved)
    page.wait_for_timeout(350)
    assert ev('serializeFBD().connections')==saved['connections']
    for theme in ['original','logosoft','plomo','graphite','deep']:
        ev("theme=>{clearSelection();SimuThemes.choose(theme);document.querySelector('#sidebar').classList.remove('open');panX=60;panY=180;scale=.6;updateTransform()}",theme)
        page.wait_for_timeout(180)
        terminal=page.locator('#workspace .node').first.locator('.terminal.output').first
        (terminal.tap if touch else terminal.click)(timeout=3000)
        page.wait_for_timeout(100)
        css=terminal.evaluate("n=>[n.className,getComputedStyle(n,'::before').backgroundColor,getComputedStyle(n,'::before').boxShadow]")
        assert 'pin-selected' in css[0] and 'rgb(0, 122, 255)'==css[1] and 'rgb(0, 89, 201)' in css[2]
    if w==390: page.screenshot(path='/tmp/fbd-pin.png')
    # Align the actual terminals to exercise a straight horizontal connection.
    ev("()=>{clearSelection();panX=10;panY=110;scale=.45;updateTransform()}")
    page.wait_for_timeout(400)
    ev("""()=>{
        let c=connections[1],el=c.to.closest('.node');
        el.style.top=(parseFloat(el.style.top)+terminalEdge(c.from).y-terminalEdge(c.to).y)+'px';
        updateConnections()}""")
    page.wait_for_timeout(350)
    print('straight',ev("connections[1].path.getAttribute('d')"))
    x,y,_=ev("pos(1,.30)")
    drag(x,y,0,35)
    assert ev('connections[1].bends.length===4')
    drag(x,y+35,0,-34)
    assert ev('connections[1].bends.length===0'),ev('connections[1].bends')
    # One source and three receivers, with a shared vertical trunk.
    ev("""()=>{
      [...connections].forEach(c=>removeConnection(c));
      [...nodes].forEach(n=>removeNode(n));
      panX=15;panY=115;scale=.5;updateTransform();
      createNode('input',125,160);
      for(const y of [160,460,760]) createNode('output',595,y);
    }""")
    page.wait_for_timeout(350)
    ev("""()=>{
      const c=SimuPLCFBDWiring.create(nodes[0].output,nodes[1].inputs[0]);
      const a=terminalEdge(c.from);
      c.bends=[{x:360,y:a.y},{x:360,y:terminalEdge(c.to).y}];
      renderConnection(c);
      window.point=(x,y)=>{const t=new DOMPoint(x,y).matrixTransform(wiresSVG.getScreenCTM());return [t.x,t.y]};
    }""")
    page.wait_for_timeout(300)
    tap=page.touchscreen.tap if touch else page.mouse.click
    for idx in [2,3]:
        pin=page.locator('#workspace .node').nth(idx).locator('.terminal.input').first
        (pin.tap if touch else pin.click)(timeout=3000)
        assert ev('!!pendingInput')
        tap(*ev("point(360,terminalEdge(nodes[1].inputs[0]).y)"))
        page.wait_for_timeout(250)
        assert ev('connections.length')==idx,ev("connections.map(c=>c.bends)")
    def verify():
        return ev("""()=>{
          const dots=[...document.querySelectorAll('#wires .junction-dot')];
          return [dots.length,dots.every(d=>getComputedStyle(d).fill===getComputedStyle(connections[0].path).stroke &&
            getComputedStyle(d).stroke==='none' && d.parentElement===wiresSVG.lastElementChild)]
        }""")
    print('junctions',verify())
    if w==390: page.screenshot(path='/tmp/dots390.png')
    assert verify()==[2,True]
    drag(*ev("point(360,310)"),30,0)
    assert ev("Array.from(document.querySelectorAll('.junction-dot')).every(d=>Math.abs(+d.getAttribute('cx')-420)<2)")
    assert ev("document.querySelectorAll('.junction-dot').length")==2
    ev("clearSelection();connections.reverse();updateConnections()")
    page.wait_for_timeout(300)
    assert verify()==[2,True]
    ev("connections.forEach(c=>c.path.classList.add('signal'))")
    page.wait_for_timeout(250)
    assert verify()==[2,True]
    ev("""()=>{
      FBDGridSnap.setEnabled(false);
      clearSelection();
      nodes[1].el.style.left='960px';
      nodes[2].el.style.left='410px';
      updateConnections();
    }""")
    page.wait_for_timeout(350)
    assert ev("getComputedStyle(workspace).backgroundImage==='none'")
    def blockmove(idx,dx,dy):
        box=page.locator('#workspace .node').nth(idx).bounding_box()
        x,y=box['x']+box['width']/2,box['y']+box['height']/2
        tap(x,y)
        page.wait_for_timeout(120)
        drag(x,y,dx,dy)
    dy=ev("(terminalEdge(nodes[0].output).y-terminalEdge(nodes[2].inputs[0]).y)*scale")
    blockmove(2,0,dy+4)
    delta=ev("terminalEdge(nodes[0].output).y-terminalEdge(nodes[2].inputs[0]).y")
    assert abs(delta)<.1,delta
    dx=ev("nodes[2].el.getBoundingClientRect().left-nodes[3].el.getBoundingClientRect().left")
    blockmove(3,dx+4,0)
    delta=ev("nodes[2].el.getBoundingClientRect().left-nodes[3].el.getBoundingClientRect().left")
    assert abs(delta)<.1,delta
    print(w,'FBD OK')
    ev('modeLadderBtn.click()')
    page.wait_for_timeout(550)
    frame=page.locator('#ladderFrame').element_handle().content_frame()
    l=frame.evaluate
    initial=l("""()=>{
       resetDemoProject();
       for(const [x,y] of [[350,210],[730,420],[430,560],[810,790]]){
         setPendingType('NO');addElementAtPointer(x,y);
       }
       drawCanvasOnly();
       const els=state.ladder.rungs[0].elements;
       for(let i of [0,2]){
          for(const id of [els[i].id+':out',els[i+1].id+':in']){
             const p=getProPinById(id);handleProPointerDown({x:p.x,y:p.y});
          }
       }
       setProZoom(.5);drawCanvasOnly();
       return state.proWires.map(wirePointsFor);
    }""")
    page.wait_for_timeout(200)
    rect=frame.locator('#ladderCanvas').bounding_box()
    assert len(initial)==2
    x,y,dx=l("""()=>{const [a,b]=state.proWires.map(wirePointsFor);
        const p=worldToScreen(a[1].x,(a[1].y+a[2].y)/2);
        return [p.x,p.y,worldToScreen(b[1].x+3,0).x-p.x]}""")
    drag(rect['x']+x,rect['y']+y,dx,0)
    routes=l("state.proWires.map(wirePointsFor)")
    assert routes[0][1]['x']==routes[1][1]['x']!=initial[0][1]['x'],routes
    assert routes[0][0]==initial[0][0] and routes[0][-1]==initial[0][-1]
    assert routes[1]==initial[1]
    l("tryLoadModel(JSON.parse(JSON.stringify(getSerializableLadder())))")
    page.wait_for_timeout(250)
    assert routes==l("state.proWires.map(wirePointsFor)")
    l("""()=>{
      resetDemoProject();
      for(const [x,y] of [[250,200],[800,200],[260,500]]){
        setPendingType('NO');addElementAtPointer(x,y);
      }
      setProZoom(.5);drawCanvasOnly();
      const els=state.ladder.rungs[0].elements;
      window.pick=(i,s)=>handleProPointerDown(getProPinById(els[i].id+':'+s));
      pick(0,'out');pick(1,'in');pick(2,'out');
      const [a,b]=wirePointsFor(state.proWires[0]);
      handleProPointerDown({x:500,y:a.y});
    }""")
    page.wait_for_timeout(250)
    assert l('state.proWires.length===2 && getAutomaticJunctionMarkers().some(p=>Math.abs(p.x-500)<1)'),l('state.proWires.map(wirePointsFor)')
    x,y=l("()=>{let p=worldToScreen(400,wirePointsFor(state.proWires[0])[0].y);return [p.x,p.y]}")
    drag(rect['x']+x,rect['y']+y,0,35)
    assert l("getAutomaticJunctionMarkers().some(p=>Math.abs(p.x-500)<1 && p.y>250)"),l('state.proWires.map(wirePointsFor)')
    if w==390: page.screenshot(path='/tmp/ladder-wire.png')
    after=l("state.proWires.map(wirePointsFor)")
    l("tryLoadModel(JSON.parse(JSON.stringify(getSerializableLadder())))")
    page.wait_for_timeout(250)
    assert after==l("state.proWires.map(wirePointsFor)")
    assert l("""()=>{
      resetDemoProject();
      for(const [x,y] of [[250,200],[500,200],[800,200],[260,500]]){
        setPendingType('NO');addElementAtPointer(x,y);
      }
      drawCanvasOnly();
      const els=state.ladder.rungs[0].elements;
      const pin=(i,s)=>getProPinById(els[i].id+':'+s);
      for(const p of [pin(1,'out'),pin(2,'in'),pin(3,'out'),pin(2,'in')]) handleProPointerDown(p);
      const q=pin(2,'in');
      return getAutomaticJunctionMarkers().some(m=>m.x<q.x && q.x-m.x<50 && Math.abs(m.y-q.y)<1);
    }"""),l('state.proWires.map(wirePointsFor)')
    assert errors==['Invalid or unexpected token'],errors
    print(w,'Ladder OK')
    page.close()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for size in [(1366,768),(390,844),(820,1180)]:check(browser,*size)
    browser.close()
suite['server'].shutdown()
