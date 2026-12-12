"""Regression and evidence for explicitly routed Control connections."""
from pathlib import Path
import subprocess,runpy
from playwright.sync_api import sync_playwright
s=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
setup,load,saved,project,theme=[s[k] for k in ('setup','load','saved','project','theme')]
out=Path('/tmp/routes36')
out.mkdir(exist_ok=True)
def circuit():
    data=project()
    data['elements']=[dict(id='plc',type='plc_logo8',x=500,y=820,tag='LOGO1',rotation=0)]
    data['wires']=[]
    for i,x in enumerate([350,500,650,800,950]):
        data['elements'].append(dict(id=f's{i}',type='pb_no',x=x,y=440,tag=f'S{i+1}',rotation=0))
    return data

def link(p,i,reverse=False):
    for e,t in ([('s'+str(i),'4'),('plc','IN'+str(i))][::-1] if reverse else [('s'+str(i),'4'),('plc','IN'+str(i))]):
        p.locator(f'.term[data-e="{e}"][data-t="{t}"]').evaluate("n=>n.click()")

def capture(p,name):
    p.evaluate('fitTop.click()')
    p.mouse.move(4,4)
    p.wait_for_timeout(2200)
    p.screenshot(path=out/(name+'.png'))

def baseline(b):
    p=setup(b)
    original=subprocess.check_output(['git','show','09ce070:control.html'],cwd=Path(__file__).resolve().parents[2])
    p.route('**/control.html',lambda r:r.fulfill(body=original,content_type='text/html; charset=utf-8'))
    p.reload()
    theme(p,'graphite')
    load(p,circuit())
    for i in range(5):link(p,i)
    print('before',p.locator('.wire').evaluate_all('ns=>ns.map(n=>n.getAttribute("d"))'))
    capture(p,'before')
    p.close()
def verify(b,width,height):
    p=setup(b,False,width,height)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    theme(p,'graphite')
    data=circuit()
    load(p,data)
    for i in range(5):link(p,i,i%2)
    linked=saved(p)
    assert len(linked['wires'])==5 and not linked['junctions']
    for i,w in enumerate(linked['wires']):
        pts=w['routePoints'][::-1] if i%2 else w['routePoints']
        assert len(pts)==2 and 522<pts[0]['y']==pts[1]['y']<820
        assert pts[0]['x']==391+150*i and pts[1]['x']==602.5+41*i
    assert all(' A ' not in d for d in p.locator('.wire').evaluate_all("ns=>ns.map(n=>n.getAttribute('d'))"))
    capture(p,'after' if width==1366 else f'after-{width}')
    load(p,linked)
    assert linked['wires']==saved(p)['wires']
    data['elements'][1]['x']=561.5
    load(p,data)
    link(p,0)
    assert not saved(p)['wires'][0]['routePoints']
    data['elements'].append(dict(id='block',type='pilot',x=561.5,y=610,tag='H1',rotation=0))
    load(p,data)
    link(p,0,True)
    path=saved(p)['wires'][0]['routePoints']
    assert len(path)==4 and path[0]['y']>692 and path[-1]['y']<610,path
    assert path[1]['x']==path[2]['x'] and not 561.5<=path[1]['x']<=643.5
    if width==1366:
        capture(p,'obstacle')
        lateral=circuit()
        lateral['elements']=lateral['elements'][1:3]
        for i,e in enumerate(lateral['elements']):
            e.update(rotation=270,x=400+350*i,y=400+120*i)
        load(p,lateral)
        for i,t in enumerate(['4','3']):
            p.locator(f'.term[data-e=s{i}][data-t="{t}"]').evaluate('n=>n.click()')
        pts=saved(p)['wires'][0]['routePoints']
        assert len(pts)==2 and 482<pts[0]['x']==pts[1]['x']<750
        assert [q['y'] for q in pts]==[441,561]
        print('lateral OK')
    data=circuit()
    data['wires']=[dict(id='old',a=dict(e='s0',t='4'),b=dict(e='plc',t='IN0'),manualRoute=True,
                         routeStartAxis='h',routeEndAxis='h',routePoints=[dict(x=284,y=522),dict(x=284,y=820)],
                         wireColor='#1251ed',conductorLengthM=12)]
    load(p,data)
    old=saved(p)['wires'][0]
    assert old['routePoints']==data['wires'][0]['routePoints']
    p.locator('.wire-hit').evaluate("n=>n.dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))")
    p.click('#restoreWireRoute')
    new=saved(p)['wires'][0]
    assert new['routePoints'][0]['x']==391
    for k in ('a','b','wireColor','conductorLengthM','id'):assert new[k]==old[k]
    p.evaluate('propClose.click();SimuPLCControlEditor.undo()')
    assert saved(p)['wires'][0]==old
    p.evaluate('SimuPLCControlEditor.redo()')
    assert saved(p)['wires'][0]==new
    print(width,'straight, reverse, offset, obstacle, reload, manual, reset, undo and redo OK')
    data=circuit()
    data['elements'].append(dict(id='dc',type='supply_dc',x=300,y=180,tag='DC',rotation=0))
    load(p,data)
    for i in range(5):link(p,i)
    for t,e,d in [('+','plc','L+'),('-','plc','M')]+[('+',f's{i}','3') for i in range(5)]:
        for node,term in [('dc',t),(e,d)]:
            p.locator(f'.term[data-e="{node}"][data-t="{term}"]').evaluate('n=>n.click()')
    p.evaluate('runBtn.click()')
    for i in range(5):
        box=p.locator(f'.device[data-id=s{i}]').bounding_box()
        p.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
        p.mouse.down()
        p.wait_for_function("key=>{const e=SimuPLCControlEditor.getState().elements.find(e=>e.id==='plc');return e.powered&&e.inputs[key]&&Object.values(e.inputs).filter(Boolean).length===1}",arg='I'+str(i+1))
        p.mouse.up()
        p.wait_for_function("!Object.values(SimuPLCControlEditor.getState().elements.find(e=>e.id==='plc').inputs).some(Boolean)")
    print(width,'I1-I5 press and release OK')
    assert not errors,errors
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        baseline(b)
        for size in [(1366,768),(390,844),(820,1180)]:verify(b,*size)
        b.close()
    s['server'].shutdown()
