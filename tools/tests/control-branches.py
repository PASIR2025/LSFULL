"""Control 3.5. Exercise the actual project API, terminal and SVG pointer targets."""
from pathlib import Path
import runpy
from playwright.sync_api import sync_playwright
s=runpy.run_path(str(Path(__file__).with_name('control-visual.py')))
setup,load,saved,pilots,theme,connect=[s[k] for k in ('setup','load','saved','pilots','theme','connect')]
out=Path('/tmp/zoom35')
out.mkdir(exist_ok=True)

def topology(data):
    def key(ep):
        return ep.get('j') or (ep['e'],ep['t'])
    return [(key(w['a']),key(w['b'])) for w in data['wires']]

def verify(b,width,height):
    p=setup(b,False,width,height)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    theme(p,'graphite')
    def tap(x,y):
        if width<1000:p.touchscreen.tap(x,y)
        else:p.mouse.click(x,y)
    def at(x,y):
        return p.locator('#wires').evaluate('(n,[x,y])=>{const q=new DOMPoint(x,y).matrixTransform(n.getScreenCTM());return [q.x,q.y]}',[x,y])
    def term(i):
        n=p.locator(f'.device[data-id=e{i}] .term[data-t=X2]')
        if width<1000:n.tap()
        else:n.click()
        p.wait_for_function('!!SimuPLCControlEditor.getState().pending')
    data=pilots()
    data['elements']=data['elements'][1:]
    data['wires']=[dict(id='w1',a=dict(e='e1',t='X2'),b=dict(e='e5',t='X2'),manualRoute=True,routePoints=[dict(x=601,y=812),dict(x=1321,y=812)],wireColor='#1251ed',conductorLengthM=10)]
    load(p,data)
    initial=saved(p)
    def pending():
        return p.evaluate('!!SimuPLCControlEditor.getState().pending')
    def drag(x,y):
        if width<1000:
            session=p.context.new_cdp_session(p)
            for dy in [0,12,31,55]:
                session.send('Input.dispatchTouchEvent',dict(type='touchMove' if dy else 'touchStart',touchPoints=[dict(x=x,y=y+dy)]))
            session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
            session.detach()
            p.wait_for_timeout(250)
        else:
            p.mouse.move(x,y)
            p.mouse.down()
            p.mouse.move(x,y+55,steps=6)
            p.mouse.up()
    term(3)
    p.locator('#cancelWiring').click()
    assert not pending()
    term(3)
    tap(*at(961,690))
    assert not pending()
    term(3)
    drag(*at(961,690))
    assert pending()
    p.wait_for_timeout(400)
    p.locator("#cancelWiring").click()
    load(p,data)
    term(3)
    drag(*at(961,812))
    moved=saved(p)
    assert not pending() and not moved['junctions'] and topology(moved)==topology(initial)
    assert moved['wires'][0]['routePoints']!=initial['wires'][0]['routePoints']
    load(p,data)
    assert p.is_checked('#wireDirect')
    p.evaluate('wireDirect.click()')
    p.reload()
    p.wait_for_function('!!window.SimuPLCControlEditor')
    assert not p.is_checked('#wireDirect')
    load(p,data)
    term(3)
    tap(*at(961,812))
    assert not pending() and topology(saved(p))==topology(initial) and not saved(p)['junctions']
    term(3)
    target=p.locator('.device[data-id=e4] .term[data-t=X2]')
    (target.tap if width<1000 else target.click)()
    assert len(saved(p)['wires'])==2
    p.evaluate('wireDirect.click()')
    load(p,data)
    print(width,'cancel, pan, drag, pins only OK')
    for i in [3,2,4]:
        term(i)
        tap(*at(421+180*i+2,812))
        p.wait_for_function('!SimuPLCControlEditor.getState().pending')
        print(width,'branch',i,len(saved(p)['junctions']))
    linked=saved(p)
    assert len(linked['junctions'])==3 and len(linked['wires'])==7
    assert sorted(j['x'] for j in linked['junctions'])==[781,961,1141]
    assert p.locator('.junction').count()==3
    assert sum(w.get('wireColor')=='#1251ed' for w in linked['wires'])==4
    assert abs(sum(w.get('conductorLengthM',0) for w in linked['wires'])-10)<.00001
    p.screenshot(path=out/f'rail-{width}.png')
    p.evaluate('SimuPLCControlEditor.undo()')
    assert len(saved(p)['junctions'])==2
    p.evaluate('SimuPLCControlEditor.redo()')
    assert topology(saved(p))==topology(linked)
    if width==1366:
        box=p.locator('.device[data-id=e1]').bounding_box()
        x,y=box['x']+box['width']/2,box['y']+box['height']/2
        p.mouse.move(x,y)
        p.mouse.down()
        p.mouse.move(x-45,y-68,steps=5)
        p.mouse.up()
        assert saved(p)['elements'][0]['y']!=linked['elements'][0]['y']
        assert topology(saved(p))==topology(linked) and saved(p)['junctions']==linked['junctions']
        p.screenshot(path=out/'moved.png')
        from copy import deepcopy
        powered=deepcopy(linked)
        powered['elements'] += [dict(id='N',type='neutral_n',x=388,y=420,tag='N',rotation=0),
                                dict(id='L',type='line_l',x=553,y=365,tag='L',rotation=0)]
        powered['wires'].append(dict(id='wn',a=dict(e='N',t='1'),b=dict(e='e1',t='X2')))
        for i in range(1,6):
            powered['wires'].append(dict(id=f'wl{i}',a=dict(e='L',t='1'),b=dict(e=f'e{i}',t='X1')))
        load(p,powered)
        p.evaluate('runBtn.click()')
        p.wait_for_function("document.querySelectorAll('.junction.return-live:not(.derived-junction)').length===3")
        assert p.locator('.device.live[data-id^=e]').count()==5
        p.screenshot(path=out/'simulation.png')
        p.evaluate('runBtn.click()')
        print('5 pilots energized, 3 return junctions')
    load(p,linked)
    for i in (2,3,4):
        p.locator(f'.device[data-id=e{i}] .device-body-hit').evaluate('n=>n.click()')
        p.evaluate('deleteBtn.click()')
    assert not saved(p)['junctions']
    assert len(saved(p)['wires'])==1
    assert abs(saved(p)['wires'][0]['conductorLengthM']-10)<.00001
    assert set(topology(saved(p))[0])==set(topology(initial)[0])
    p.close()
    p=setup(b,False,width,height)
    load(p,linked)
    assert topology(saved(p))==topology(linked)
    assert saved(p)['junctions']==linked['junctions']
    theme(p,'graphite')
    for kind in ('real','derived'):
        if kind=='derived':connect(p)
        data=saved(p)
        for zoom in [1.5,1,.6,.3]:
            data['camera']=dict(zoom=zoom,panX=width*.54-961*zoom,panY=height*.6-(812 if kind=='real' else 710)*zoom)
            p.evaluate('d=>SimuPLCControlEditor.setProject(d)',data)
            dot=p.locator('.junction[cx="961"]').first
            diameter=dot.bounding_box()['width']
            assert abs(diameter-9*zoom)<.1,(diameter,zoom)
            hit=p.locator('.junction-hit[cx="961"]').first
            assert hit.bounding_box()['width']>=23.9
            if width==1366 and kind=='derived':p.screenshot(path=out/f'zoom-{zoom}.png')
        assert saved(p)['junctions']==data['junctions']
        tap(*at(961,812 if kind=='real' else 710))
        p.wait_for_selector('.origin-ring')
    if width==1366:
        cross=pilots()
        cross['elements']=[dict(id=f'e{i}',type='pilot',tag=f'H{i}',x=x,y=y,rotation=0)
                           for i,(x,y) in enumerate([(400,600),(1000,600),(700,360),(700,880),(450,360)])]
        cross['wires']=[dict(id='a',a=dict(e='e0',t='X2'),b=dict(e='e1',t='X2'),manualRoute=True,routePoints=[]),
                        dict(id='b',a=dict(e='e2',t='X2'),b=dict(e='e3',t='X1'),manualRoute=True,routePoints=[])]
        load(p,cross)
        snapshot=saved(p)
        term(4)
        tap(*at(741,682))
        assert saved(p)['wires']==snapshot['wires'] and not saved(p)['junctions']
        assert p.evaluate('!!SimuPLCControlEditor.getState().pending')
        print('ambiguous crossing left unchanged')
    assert not errors,errors
    print(width,'common, lengths, clean load, zoom, tap OK')
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for size in [(1366,768),(390,844),(820,1180)]:verify(b,*size)
        b.close()
    s['suite']['server'].shutdown()
