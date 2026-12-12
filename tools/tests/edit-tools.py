"""Labels, selection, movement and per-editor history in isolated Chromium profiles."""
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
    def hold():
        page.wait_for_timeout(850)
        assert ev("getComputedStyle(document.querySelector('.conn-tag.selected')).backgroundColor==='rgb(255, 190, 50)' && getComputedStyle(tagMenu).display==='none'")
        page.screenshot(path=f'/tmp/selected-{w}.png')
    def drag(x,y,dx,dy,long=False):
        assert 0<x<w and 0<y<h
        if touch:
            def send(event,pts):
                session.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=pts))
            send('touchStart',[dict(x=x,y=y)])
            if long:hold()
            for i in range(1,6):
                send('touchMove',[dict(x=x+dx*i/5,y=y+dy*i/5)])
            send('touchEnd',[])
        else:
            page.mouse.move(x,y)
            page.mouse.down()
            if long:hold()
            page.mouse.move(x+dx,y+dy,steps=5)
            page.mouse.up()
        page.wait_for_timeout(160)
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_timeout(2900)
    ev=page.evaluate
    ev('modeFBDBtn.click()')
    assert ev('!FBDGridSnap.isEnabled()')
    page.set_default_timeout(3000)
    page.wait_for_timeout(900)
    tap=page.touchscreen.tap if touch else page.mouse.click
    def wait():page.wait_for_timeout(260)
    def press(sel,frame=page):
        el=frame.locator(sel)
        (el.tap if touch else el.click)()
        wait()
    def command(key):
        press('#fbdSelect')
        press('[data-action="'+key+'"]')
    ev("""()=>{
        document.querySelector('#sidebar').classList.remove('open');
        FBDGridSnap.setEnabled(false);panX=5;panY=85;scale=.47;updateTransform();
        createNode('input',120,400);
        for(const y of [380,665,940])createNode('output',695,y);
        for(const n of nodes.slice(1))createConnection(nodes[0].output,n.inputs[0]);
        updateConnections()
    }""")
    wait()
    ev("""()=>{
        for(const [i,c] of connections.entries()){
          const start=terminalEdge(c.from),end=terminalEdge(c.to);
          const x=[560,340,470][i];
          c.bends=[{x,y:start.y},{x,y:end.y}];
          renderConnection(c);
        }
    }""")
    wait()
    assert ev("connections[1].path.getAttribute('d').includes(' a') && document.querySelectorAll('.junction-dot').length===2")
    page.screenshot(path=f'/tmp/crossing-{w}.png')
    for enabled in (False,True):
        ev("document.getElementById('controlFrame').contentDocument.getElementById('wireBridges').click()")
        page.wait_for_function("on=>connections[1].path.getAttribute('d').includes(' a')===on",arg=enabled)
        assert ev("document.querySelectorAll('.junction-dot').length===2 && connections.length===3")
        assert ev("!!document.querySelector('.fbd-crest')")==enabled
    print(w,'same-source bridge toggle OK')
    for i in [1,2]:
        ev('i=>convertWireToLabel(connections[i])',i)
        wait()
    def design():
        return ev("(()=>{const {nodes,connections}=serializeFBD();return {nodes,connections}})()")
    def center(sel):
        box=page.locator(sel).first.bounding_box()
        return box['x']+box['width']/2,box['y']+box['height']/2
    assert ev("document.querySelectorAll('.junction-dot').length")==2
    for theme in ['deep','graphite','plomo','logosoft','original']:
        ev('t=>SimuThemes.choose(t)',theme)
        wait()
        assert ev("Array.from(document.querySelectorAll('.conn-tag')).every(t=>getComputedStyle(t).backgroundColor==='rgb(0, 71, 255)')")
        if theme in ['deep','original']:page.screenshot(path=f'/tmp/labels-{theme}-{w}.png')
    labels=design()
    assert [c['mode'] for c in labels['connections']]==['wire','label','label']
    press('#undoBtn')
    assert ev("connections.map(c=>c.mode)")==['wire','label','wire']
    press('#redoBtn')
    assert design()['connections']==labels['connections']
    print(w,'labels OK')
    drag(*center('.conn-tag-src'),22,12,long=True)
    assert not page.locator('#tagMenu').is_visible()
    press('#btnEdit')
    assert page.locator('#tagMenu').is_visible()
    press('#tagRevert')
    assert ev("connections[1].mode==='wire'")
    press('#undoBtn')
    tap(*center('.conn-tag:not(.conn-tag-src)'));wait()
    press('#btnEdit')
    press('#tagDelete')
    assert ev('connections.length')==2
    press('#undoBtn')
    print(w,'label actions OK')
    wait()
    manual=design()['connections'][1]['srcTag']
    assert manual['tx']>labels['connections'][1]['srcTag']['tx']+30,manual
    def move_source():
        x,y=center('#workspace .node')
        assert ev('!selectedNode')
        drag(x,y,14,15);wait()
    move_source()
    assert abs(design()['connections'][1]['srcTag']['tx']-manual['tx']-14/.47)<1
    assert design()['connections'][1]['dstTag']==labels['connections'][1]['dstTag']
    page.keyboard.press('Control+z');wait()
    assert design()['connections'][1]['srcTag']==manual
    page.keyboard.press('Control+Shift+z');wait()
    assert design()['connections'][1]['srcTag']!=manual
    press('#undoBtn')
    command('all')
    command('group')
    grouped=design()
    assert len(set(n['params']['groupId'] for n in grouped['nodes']))==1
    command('clear')
    x,y=center('#workspace .node')
    tap(x,y);wait()
    drag(x,y,23,35)
    wait()
    moved=design()
    assert all(a['x']-b['x']>40 for a,b in zip(moved['nodes'],grouped['nodes'])),moved['nodes'][0]['x']
    assert abs(moved['connections'][1]['srcTag']['tx']-manual['tx']-23/.47)<1
    press('#undoBtn')
    assert design()["nodes"][0]['x']==grouped['nodes'][0]['x']
    press('#redoBtn')
    assert design()['connections']==moved['connections']
    print(w,'group drag OK')
    command('all');command('lock')
    command('clear')
    x,y=center('#workspace .node')
    tap(x,y);wait();drag(x,y,15,25)
    assert design()['nodes'][0]['x']==moved['nodes'][0]['x']
    command('unlock');command('ungroup')
    assert all(not n['params'].get('groupId') and not n['params'].get('locked') for n in design()['nodes'])
    command('area')
    drag(x-40,y-60,80,120)
    assert ev("document.querySelectorAll('.node.batch').length")==1,(x,y,center('#workspace .node'),ev("document.querySelectorAll('.node.batch').length"))
    command('one')
    tap(x,y)
    tap(*ev("()=>{let r=nodes[1].el.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"))
    wait()
    assert ev("document.querySelectorAll('.node.batch').length")==2
    press('#deleteBtn')
    assert ev('nodes.length')==2,ev('nodes.length')
    press('#undoBtn')
    assert ev('nodes.length')==4
    print(w,'selection OK')
    ev("removeConnection(connections[1])")
    wait()
    assert ev("document.querySelectorAll('.junction-dot').length")==1
    press('#undoBtn')
    assert ev("document.querySelectorAll('.junction-dot').length")==2
    command('all');command('group');command('lock')
    saved=ev('JSON.parse(JSON.stringify(serializeFBD()))')
    ev('s=>SimuPLCSeparateEditors.loadFBDState(s)',saved)
    wait()
    assert design()['connections']==saved['connections']
    assert all(n['params'].get('locked') and n['params'].get('groupId') for n in design()['nodes'])
    print(w,'round trip OK')
    ev('modeLadderBtn.click()')
    page.wait_for_timeout(700)
    f=page.locator('#ladderFrame').element_handle().content_frame()
    l=f.evaluate
    page.screenshot(path=f'/tmp/ladder-{w}.png')
    for x in [250,600]:
        l("x=>{setPendingType('NO');addElementAtPointer(x,250);drawCanvasOnly()}",x)
        wait()
    assert l('state.ladder.rungs[0].elements.length')==2
    press('#undoBtn')
    assert l('state.ladder.rungs[0].elements.length')==1
    press('#redoBtn')
    assert l('state.ladder.rungs[0].elements.length')==2
    l("""()=>{
       drawCanvasOnly();
       const [a,b]=state.ladder.rungs[0].elements;
       handleProPointerDown(getProPinById(a.id+':out'));
       handleProPointerDown(getProPinById(b.id+':in'));
    }""")
    wait()
    wire=l('getLadderProject().proWires')
    assert len(wire)==1
    page.keyboard.press('Control+z');wait()
    assert l('state.proWires.length')==0
    page.keyboard.press('Control+y');wait()
    assert l('getLadderProject().proWires')==wire
    ev('modeFBDBtn.click()');wait()
    assert design()['connections']==saved['connections']
    assert errors==['Invalid or unexpected token'],errors
    print(w,'Ladder OK')
    page.close()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for size in [(390,844),(1366,768),(820,1180)]:
        if "--width" not in sys.argv or int(sys.argv[sys.argv.index("--width")+1])==size[0]:check(browser,*size)
    browser.close()
suite['server'].shutdown()
