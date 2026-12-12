"""Control 3.8 integration checks on actual pointer targets."""
from pathlib import Path
import runpy
from playwright.sync_api import sync_playwright
s=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
def check(b,width,height):
    p=s['setup'](b,width=width,height=height)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    def saved():return s['saved'](p)
    def click(sel):
        if width<1000:p.tap(sel)
        else:p.click(sel)
    def menu(op):
        click('#groupSelectBtn')
        click('#layoutMenu [data-layout='+op+']')
    def pos(sel):
        return p.locator(sel).evaluate("""n=>{if(n.tagName==='path'){const q=n.getPointAtLength(n.getTotalLength()/2).matrixTransform(n.getScreenCTM());return [q.x,q.y]}let r=n.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}""")
    def tap(pt):
        (p.touchscreen.tap if width<1000 else p.mouse.click)(*pt)
    def device(i):
        return p.locator('.device[data-id=e%d]'%i).evaluate("""n=>{
          const r=n.getBoundingClientRect();
          for(const f of [.5,.25,.75,.1,.9]){
            const x=r.x+r.width*f,y=r.y+r.height/2,t=document.elementFromPoint(x,y);
            if(t?.closest('.device')===n&&!t.closest('.term'))return [x,y];
          }
          return [r.x+r.width/2,r.y+r.height/2]
        }""")
    def wire(i):
        tap(pos('.wire-hit[data-id=w%d]'%i))
    def paint(c):
        click('#wirePaletteBtn')
        click('#wireChoices [data-color="'+c+'"]')
    def drag(a,z):
        if width<1000:
            cd=p.context.new_cdp_session(p)
            for t,q in [('touchStart',a),('touchMove',z),('touchEnd',None)]:
                cd.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=q[0],y=q[1])] if q else []))
            cd.detach()
        else:
            p.mouse.move(*a);p.mouse.down();p.mouse.move(*z,steps=5);p.mouse.up()
        p.wait_for_timeout(100)
    def undo():p.evaluate('SimuPLCControlEditor.undo();fitTop.click()')
    assert p.input_value('#wireIntensity')=='50'
    red,blue='#dc1717','#1251ed'
    wire(1);paint(red)
    assert saved()['wires'][0].get('wireColor')==red,errors
    paint('')
    assert not saved()['wires'][0].get('wireColor')
    undo()
    assert saved()['wires'][0].get('wireColor')==red
    undo()
    menu('pick');wire(1);wire(2)
    assert p.locator('.wire-focus').count()==2,errors
    paint(blue)
    assert all(w.get('wireColor')==blue for w in saved()['wires'][:2])
    undo()
    assert not any(w.get('wireColor') for w in saved()['wires'])
    paint(red);click('#wirePaletteBtn');click('#wireBrush')
    wire(1)
    assert saved()['wires'][0].get('wireColor')==red
    blank=p.evaluate("""()=>{let r=document.querySelector('#viewport').getBoundingClientRect();return [r.x+20,r.y+70]}""")
    drag(blank,[blank[0]+30,blank[1]+10])
    assert p.get_attribute('#wireBrush','aria-pressed')=='true'
    tap(blank)
    assert p.get_attribute('#wireBrush','aria-pressed')=='false'
    print(width,'paint OK')
    s['load'](p,s['project']())
    menu('pick');tap(device(3));tap(device(4));tap(device(7));tap(device(7))
    assert p.locator('.group-selected').count()==2,(p.inner_text('#layoutCount'),errors)
    click('#layoutBar [data-layout=join]')
    data=saved()
    assert [e['id'] for e in data['elements'] if e.get('layoutGroup')]==['e3','e4']
    assert data['elements'][2]['layoutGroup']==data['elements'][3]['layoutGroup']
    p.reload();click('#simuplcFallbackRecover');p.evaluate('fitTop.click()')
    assert saved()['elements'][2]['layoutGroup']==data['elements'][2]['layoutGroup']
    def move():
        a=device(3);drag(a,[a[0]+35,a[1]+20])
    move()
    delta=[e['x']-a['x'] for e,a in zip(saved()['elements'],data['elements'])]
    assert delta[2]==delta[3]>0 and sum(delta)==2*delta[2],(delta,errors)
    def topology(project):
        return [(w['id'],w['a'],w['b']) for w in project['wires']]
    assert topology(saved())==topology(data)
    undo()
    assert saved()['elements'][2]['x']==data['elements'][2]['x']
    p.evaluate('SimuPLCControlEditor.redo();fitTop.click()')
    tap(device(3));menu('lock')
    fixed=saved()
    assert fixed['elements'][3]['positionLocked']
    move();p.keyboard.press('Delete')
    assert saved()['elements']==fixed['elements']
    p.evaluate('runBtn.click()');p.wait_for_timeout(450)
    tap(device(3));p.wait_for_timeout(400)
    assert p.locator('.wire.live[data-id=w2]').count()
    p.evaluate('runBtn.click()');p.wait_for_timeout(400)
    tap(device(3));menu('unlock');tap(device(3));menu('split')
    assert not any(e.get('layoutGroup') for e in saved()['elements'])
    menu('pick');tap(device(3));tap(device(7));click('#layoutBar [data-layout=delete]')
    assert len(saved()['elements'])==len(data['elements'])-2
    undo()
    assert len(saved()['elements'])==len(data['elements'])
    menu('area')
    x,y=device(3);u,v=device(4)
    left=p.locator(".device[data-id=e3]").bounding_box()["x"]
    drag([left-9,y-10],[u+20,v+10])
    assert p.locator('.group-selected').count()>=2,(p.inner_text('#layoutCount'),errors)
    p.screenshot(path=f'/tmp/area-{width}.png')
    click('#layoutBar [data-layout=cancel]')
    menu('pick');tap(device(3));tap(device(7))
    previous=saved()
    move()
    moved=saved()
    assert topology(moved)==topology(previous)
    assert [e['id'] for e,a in zip(moved['elements'],previous['elements']) if e['x']!=a['x']]==['e3','e7']
    assert not errors,errors
    print(width,'group, lock, simulation, delete, area OK')
    p.close()
def integrated(b,width,height):
    p=b.new_page(viewport={'width':width,'height':height},is_mobile=width<1000,has_touch=width<1000)
    p.set_default_timeout(10000)
    p.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(s['url']) else r.abort())
    p.goto(s['url']+'index.html',wait_until='domcontentloaded')
    p.wait_for_function('!!window.SimuPLCUnifiedProjects && !!window.LSFULLStorageReady')
    p.evaluate("document.getElementById('modeControlBtn').click()")
    f=p.locator('#controlFrame').element_handle().content_frame()
    f.wait_for_function('!!window.SimuPLCControlEditor')
    p.wait_for_timeout(2700)
    s['load'](f,s['project']())
    def click(selector):
        if width<1000:f.tap(selector)
        else:f.click(selector)
    click('#groupSelectBtn')
    click('#layoutMenu [data-layout=pick]')
    for i in (3,4):click('.device[data-id=e%d]'%i)
    p.screenshot(path=f'/tmp/full-{width}.png')
    click('#layoutBar [data-layout=join]')
    els=s['saved'](f)['elements']
    assert els[2]['layoutGroup']==els[3]['layoutGroup']
    print(width,'integrated group OK')
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for size in [(1366,768),(390,844),(820,1180)]:
            integrated(b,*size)
            check(b,*size)
        b.close()
    s['server'].shutdown()
