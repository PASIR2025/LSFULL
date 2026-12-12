"""Control 3.1–3.3. Real mouse and emulated touchscreen input in temporary profiles."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright

suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
setup,load,saved,project,setpref=[suite[k] for k in ('setup','load','saved','project','setpref')]
out=Path('/tmp/wiring33')
out.mkdir(exist_ok=True)

def row(kind):
    data=project()
    terminal='3' if kind=='pb_no' else 'X2'
    data['elements']=[dict(id=f'e{i}',type=kind,x=400+190*i,y=500,tag=('S' if kind=='pb_no' else 'H')+str(i),rotation=0) for i in range(1,6)]
    data['wires']=[dict(id=f'w{i}',a=dict(e=f'e{i}',t=terminal),b=dict(e=f'e{i+1}',t=terminal),manualRoute=True,routePoints=[],routeStartAxis='h',routeEndAxis='h',wireColor='#1251ed') for i in range(1,5)]
    return data

def network(p):
    data=saved(p)
    return [(w['id'],w['a'],w['b'],w.get('wireColor')) for w in data['wires']],data['junctions']

def midpoint(p,w):
    return p.locator(f'.wire-hit[data-id={w}]').evaluate('n=>{let q=n.getPointAtLength(n.getTotalLength()/2).matrixTransform(n.getScreenCTM());return [q.x,q.y]}')

def center(p,e):
    pos=p.locator(f'.device[data-id={e}]').bounding_box()
    return [pos['x']+pos['width']/2,pos['y']+pos['height']/2]

def check(b,width,height):
    p=setup(b,False,width,height)
    touch=width<1000
    session=p.context.new_cdp_session(p)
    def drag(point,dx,dy,guide=False,shot=None):
        x,y=point
        def send(event,a,b):
            session.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=[] if event=='touchEnd' else [dict(x=a,y=b)]))
        if touch:send('touchStart',x,y)
        else:
            p.mouse.move(x,y)
            p.mouse.down()
        for i in range(1,6):
            a,c=x+dx*i/5,y+dy*i/5
            if touch:send('touchMove',a,c)
            else:p.mouse.move(a,c)
        p.wait_for_timeout(70)
        if shot:p.screenshot(path=out/f'{shot}-{width}.png')
        if guide:assert p.locator('.alignment-guide').count(),(width,point,dx,dy,saved(p)['wires'][0])
        if touch:send('touchEnd',0,0)
        else:p.mouse.up()
        assert not p.locator('.alignment-guide').count()
    baseline=network(p)
    pt=midpoint(p,'w1')
    drag(pt,34,0)
    assert len(saved(p)['wires'][0]['routePoints'])==2
    drag(midpoint(p,'w1'),-32,0,True)
    assert not saved(p)['wires'][0]['routePoints']
    assert baseline==network(p)
    if not touch:
        p.evaluate('zoomIn.click()')
        pos=center(p,'e3')
        drag(pos,38,0)
        moved=center(p,'e3')
        drag(moved,pos[0]-moved[0]+2,0,True,'vertical')
        assert abs(center(p,'e3')[0]-pos[0])<.5
        assert network(p)==baseline
        setpref(p,'terminalMagnet',False)
        drag(center(p,'e3'),35,0)
        moved=center(p,'e3')
        drag(moved,pos[0]-moved[0]+4,0)
        assert abs(center(p,'e3')[0]-pos[0])>2
        setpref(p,'terminalMagnet',True)
    print(width,'vertical OK')
    for kind in ['pb_no','pilot']:
        load(p,row(kind))
        before=network(p)
        sign=-1 if kind=='pb_no' else 1
        start=midpoint(p,'w1')
        drag(start,0,sign*42)
        assert len(saved(p)['wires'][0]['routePoints'])==2
        p.evaluate('SimuPLCControlEditor.undo()')
        assert not saved(p)['wires'][0]['routePoints']
        p.evaluate('SimuPLCControlEditor.redo()')
        assert len(saved(p)['wires'][0]['routePoints'])==2
        now=midpoint(p,'w1')
        drag(now,0,start[1]-now[1]+2,True,'return-'+kind)
        assert not saved(p)['wires'][0]['routePoints']
        initial=center(p,'e3')
        drag(initial,0,sign*65)
        current=center(p,'e3')
        assert abs(current[1]-initial[1])>20
        drag(current,0,initial[1]-current[1]+2,True,'align-'+kind)
        elements=saved(p)['elements']
        assert abs(elements[2]['y']-elements[0]['y'])<.01
        assert network(p)==before
        load(p,saved(p))
        assert network(p)==before
        print(width,kind,'horizontal, align, undo, redo, reload OK')
    # Three real branches on a common rail. Moving its middle segment must not
    # move junctions, create contacts, change colors or rewrite adjacent wires.
    data=row('pilot')
    data['junctions']=[dict(id='j'+str(i),x=631+i*190,y=735) for i in range(5)]
    data['wires']=[dict(id='leg'+str(i),a=dict(e='e'+str(i+1),t='X2'),b=dict(j='j'+str(i))) for i in range(5)]
    for i in range(4):
        data['wires'].append(dict(id='rail'+str(i),a=dict(j='j'+str(i)),b=dict(j='j'+str(i+1)),wireColor='#1251ed'))
    load(p,data)
    old=network(p)
    assert len(old[1])==5
    drag(midpoint(p,'rail1'),0,38)
    assert network(p)==old
    assert len(next(w for w in saved(p)['wires'] if w['id']=='rail1')['routePoints'])==2
    p.screenshot(path=out/f'rail-{width}.png')
    p.evaluate('SimuPLCControlEditor.undo()')
    assert network(p)==old
    p.evaluate('SimuPLCControlEditor.redo()')
    assert network(p)==old
    assert len(next(w for w in saved(p)['wires'] if w['id']=='rail1')['routePoints'])==2
    print(width,'rail OK')
    if touch:
        data=project()
        data['wires']=[]
        load(p,data)
        for i in (1,3):
            p.locator(f'.device[data-id=e{i}] .term').first.tap()
            if i==1:p.wait_for_function('!!SimuPLCControlEditor.getState().pending')
            else:p.wait_for_function('SimuPLCControlEditor.getProject().wires.length===1')
        assert len(saved(p)['wires'])==1
        print(width,'terminal taps OK')
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for size in [(1366,768),(390,844),(820,1180)]:check(browser,*size)
        browser.close()
    suite['server'].shutdown()
