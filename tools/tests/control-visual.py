"""Control 3.4 visual regressions. Use isolated Chromium contexts."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
setup,load,saved,project,setpref,theme=[suite[k] for k in ('setup','load','saved','project','setpref','theme')]
out=Path('/tmp/visual34')
out.mkdir(exist_ok=True)
def pilots(kind='pilot'):
    data=project()
    data['wires']=[]
    data['elements']=[dict(id='n',type='neutral_n',x=345,y=380,tag='N',rotation=0)]
    for i in range(1,6):
        data['elements'].append(dict(id=f'e{i}',type=kind,x=380+i*180,y=590,tag=f'H{i}',rotation=0))
    return data
def connect(p,kind='pilot'):
    load(p,pilots(kind))
    for i in range(1,6):
        for e,t in [('n','1'),(f'e{i}','X2' if kind=='pilot' else '4')]:
            p.locator(f'.device[data-id={e}] .term[data-t="{t}"]').evaluate("n=>n.click()")
def check(b,w,h):
    p=setup(b,False,w,h)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    def shot(name):
        p.mouse.move(2,2)
        p.wait_for_timeout(180)
        p.screenshot(path=out/f'{name}-{w}.png')
    def dots():
        return sorted(p.locator('.derived-junction').evaluate_all("ns=>ns.filter(n=>n.cy.baseVal.value===710).map(n=>n.cx.baseVal.value)"))
    def tap(n):
        if w<1000:n.tap()
        else:n.click()
    connect(p)
    base=saved(p)
    assert dots()==[601,781,961,1141],dots()
    assert p.locator('.junction').first.evaluate('n=>getComputedStyle(n).stroke')=='none'
    shot('common')
    theme(p,'graphite')
    node=p.locator('.junction-hit[cx="961"]')
    tap(node)
    p.wait_for_selector('.pending-junction')
    assert p.locator('.origin-ring').count()==1
    shot('origin')
    assert saved(p)['wires']==base['wires']
    p.locator('.device[data-id=e4] .term[data-t=X1]').evaluate('n=>n.click()')
    assert len(saved(p)['wires'])==7 and len(saved(p)['junctions'])==1
    p.evaluate('SimuPLCControlEditor.undo()')
    assert saved(p)['wires']==base['wires']
    load(p,base)
    p.locator('.device[data-id=e3] .device-body-hit').evaluate("n=>n.click()")
    assert p.locator('.device.selected .symbol-stage img').first.evaluate("n=>getComputedStyle(n).filter!=='none'")
    shot('device')
    p.evaluate('deleteBtn.click()')
    assert len(saved(p)['elements'])==5 and dots()==[601,781,1141]
    p.evaluate('SimuPLCControlEditor.undo()')
    assert dots()==[601,781,961,1141]
    hit=p.locator('.wire-hit').nth(2)
    hit.evaluate("n=>n.dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    assert p.locator('.wire-focus').count()==1
    shot('selected')
    assert 'wire-focus' not in p.evaluate('SimuPLCControlPDFSourceV25.capture().html').split('id="wires"')[-1].split('</svg>')[0]
    if w==1366:
        def move(dy):
            x,y=p.locator('.wire.selected').evaluate("""n=>{
              const q=n.getPointAtLength(n.getTotalLength()-Math.abs(n.getPointAtLength(n.getTotalLength()).y-n.getPointAtLength(n.getTotalLength()-100).y)-85).matrixTransform(n.getScreenCTM());
              return [q.x,q.y]}""")
            p.mouse.move(x,y)
            p.mouse.down()
            p.mouse.move(x,y+dy,steps=6)
            p.mouse.up()
        move(48)
        # The branch now leaves the vertical neutral leg instead of H3.
        assert dots()==[365.5,601,781,1141],dots()
        shot('separate')
        coords=saved(p)['wires'][2]['routePoints']
        assert coords[0]['y']!=710
        p.locator('.wire-hit').evaluate_all("ns=>ns.find(n=>n.dataset.id==='"+base['wires'][2]['id']+"').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        move(-48)
        assert dots()==[601,781,961,1141],dots()
    load(p,base)
    p.evaluate('runBtn.click()')
    p.wait_for_selector('.junction.return-live')
    assert dots()==[601,781,961,1141]
    shot('live')
    p.evaluate('runBtn.click()')
    for kind in ['pb_no']:
        connect(p,kind)
        assert p.locator('.derived-junction').count()==4
    cross=pilots()
    cross['elements']=[dict(id=f'e{i}',type='pilot',tag=f'H{i}',x=x,y=y,rotation=0) for i,(x,y) in enumerate([(400,600),(1000,600),(700,360),(700,880)])]
    cross['wires']=[dict(id='a',a=dict(e='e0',t='X2'),b=dict(e='e1',t='X2'),manualRoute=True,routePoints=[],wireColor='#dc1717'),dict(id='b',a=dict(e='e2',t='X2'),b=dict(e='e3',t='X1'),manualRoute=True,routePoints=[],wireColor='#1251ed')]
    load(p,cross)
    theme(p,'deep')
    wires=saved(p)['wires']
    def arc():return ' A ' in p.locator('.wire[data-id=a]').get_attribute('d')
    assert arc() and not p.locator('.junction').count()
    straight=p.locator('.wire[data-id=b]')
    original=straight.get_attribute('d')
    assert original.count('M')==1 and ' A ' not in original
    setpref(p,'wireDesign','custom')
    def check_crest():
        assert p.locator('.bridge-crest').count()==1
        assert p.evaluate('''()=>{
            const crest=document.querySelector('.bridge-crest');
            const wire=id=>document.querySelector('.wire[data-id="'+id+'"]');
            return getComputedStyle(crest).stroke===getComputedStyle(wire('a')).stroke &&
              getComputedStyle(crest).pointerEvents==='none' &&
              !!(wire('b').compareDocumentPosition(crest)&Node.DOCUMENT_POSITION_FOLLOWING);
        }''')
    check_crest()
    shot('bridge')
    p.evaluate('runBtn.click()')
    check_crest()
    p.evaluate('runBtn.click()')
    load(p,dict(cross,wires=list(reversed(cross['wires']))))
    check_crest()
    load(p,cross)
    setpref(p,'wireBridges',False)
    assert not arc() and not p.locator(".bridge-crest").count() and straight.get_attribute('d')==original
    setpref(p,'wireBridges',True)
    assert arc() and wires==saved(p)['wires'] and not saved(p)['junctions']
    # An existing editable junction is not a derived shared-path indicator.
    data=pilots()
    data['junctions']=[dict(id='j',x=855,y=770)]
    data['wires']=[dict(id=f'w{i}',a=dict(e=f'e{i}',t='X2'),b=dict(j='j')) for i in (1,3,5)]
    load(p,data)
    tap(p.locator('.junction-hit').first)
    p.wait_for_selector('.junction.pending-junction')
    assert len(saved(p)['wires'])==3
    p.locator('.device[data-id=e2] .term[data-t=X2]').evaluate('n=>n.click()')
    assert len(saved(p)['wires'])==4
    assert len(saved(p)['junctions'])==1
    load(p,project())
    p.locator('.wire-hit[data-id=w10]').evaluate("n=>n.dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    assert p.locator('.wire-focus').count()==1
    assert p.locator('.wire.selected').evaluate("n=>getComputedStyle(n).strokeDasharray")=='10px, 7px'
    assert not errors,errors
    print(w,'branches, selection, simulation, bridges OK')
    p.close()
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for size in [(1366,768),(390,844),(820,1180)]:check(b,*size)
        b.close()
    suite['server'].shutdown()
