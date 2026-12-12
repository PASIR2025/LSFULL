"""Control phase 3.7. Temporary contexts and real SVG pointer targets."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
setup,load,saved,project,setpref,theme,styles=[suite[k] for k in ('setup','load','saved','project','setpref','theme','styles')]
out=Path('/tmp/stage37')
out.mkdir(exist_ok=True)
def element(id,t,x,y,tag):
    return dict(id=id,type=t,x=x,y=y,tag=tag,rotation=0)
def wire(id,a,t,b,u):
    return dict(id=id,a=dict(e=a,t=t),b=dict(e=b,t=u))
def power():
    d=project()
    d['elements']=[element('s','supply_3ppe',660,340,'L'),element('q','itm_3p',598.5,470,'QF1'),element('k','contactor_3p',660,700,'KM1'),element('f','thermal_relay_3p',660,860,'FR1'),element('m','motor_3p_3wire',660,1020,'M1')]
    d['wires']=[]
    for i in range(3):
        a,b=str(1+2*i),str(2+2*i)
        d['wires'] += [wire(f'{i}a','s',f'L{i+1}','q',a),wire(f'{i}b','q',b,'k',a),wire(f'{i}c','k',b,'f',a),wire(f'{i}d','f',b,'m','UVW'[i])]
    d['wires'].append(wire('earth','s','PE','m','PE'))
    return d
def rail(flip):
    d=project()
    d['elements']=[element('left','pilot',359,318,'H1'),element('right','pilot',1059,878,'H2')]
    def point(x,y):return dict(x=y,y=x) if flip else dict(x=x,y=y)
    d['junctions']=[dict(id=str(i),**point(x,y)) for i,(x,y) in enumerate([(600,400),(600,700),(600,950),(1030,700)])]
    d['wires']=[dict(id=f'w{i}',a=dict(j=str(i if i<2 else 1)),b=dict(j=str(i+1)),wireColor='#cc2222') for i in range(3)]
    return d
def test(b,width,height):
    p=setup(b,False,width,height)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    touch=width<1000
    session=p.context.new_cdp_session(p)
    def shot(name):
        p.mouse.move(1,1)
        p.wait_for_timeout(180)
        p.screenshot(path=out/f'{name}-{width}.png')
    def click(x,y):
        if touch:p.touchscreen.tap(x,y)
        else:p.mouse.click(x,y)
    def hit(n):
        if touch:n.tap()
        else:n.click()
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
    assert p.input_value('#wireDesign')=='neutral'
    theme(p,'graphite')
    for flip in (False,True):
        load(p,rail(flip))
        before=saved(p)
        axis='x' if flip else 'y'
        def node():return saved(p)['junctions'][1][axis]
        def check():
            after=saved(p)
            assert len(after['junctions'])==4 and len(after['wires'])==3
            for x,y in zip(before['wires'],after['wires']):
                for k in ['a','b','wireColor']:assert x[k]==y[k]
            for i in (0,2,3):assert before['junctions'][i]==after['junctions'][i]
            assert p.locator('.junction').count()==1
            assert p.locator('.wire[data-id=w2]').get_attribute('d').count('L')==2
        def pos(key):
            n=p.locator(key)
            return n.evaluate("""n=>{let q=n.tagName==='circle'?new DOMPoint(n.cx.baseVal.value,n.cy.baseVal.value):n.getPointAtLength(n.getTotalLength()*.33);
                q=q.matrixTransform(n.getScreenCTM());return [q.x,q.y]}""")
        if not flip:shot('before')
        drag(pos('.wire-hit[data-id=w2]'),40 if flip else 0,0 if flip else 40)
        assert node()>710,node()
        check()
        if not flip:shot('moved')
        last=node()
        drag(pos('.junction-hit'),-62 if flip else 0,0 if flip else -62)
        assert node()<700,node()
        check()
        p.evaluate('SimuPLCControlEditor.undo()')
        assert node()==last
        p.evaluate('SimuPLCControlEditor.redo()')
        assert node()<700
        load(p,saved(p))
        check()
        click(*pos('.junction-hit'))
        p.wait_for_selector('.origin-ring')
    print(width,'T slider OK')
    data=project()
    data.update(elements=[],wires=[])
    load(p,data)
    if not p.locator('#library').evaluate("n=>n.getBoundingClientRect().right>40"):hit(p.locator('#libraryBtn'))
    for i,t in enumerate(('itm_3p','contactor_3p','thermal_relay_3p')):
        hit(p.locator(f'.part-btn[data-type={t}]'))
        scroll=p.evaluate('libraryScroll.scrollTop')
        click(width*.65,height*(.24+.25*i))
        assert len(saved(p)['elements'])==i+1,(width,t)
        assert p.evaluate('library.getBoundingClientRect().right>40 && libraryScroll.scrollTop===%s'%scroll)
    shot('library')
    click(width*.9,height*.9)
    p.wait_for_function("document.body.classList.contains('library-hidden')")
    hit(p.locator('#libraryBtn'))
    p.evaluate('runBtn.click()')
    assert p.evaluate("document.body.classList.contains('library-hidden')")
    p.evaluate('runBtn.click()')
    print(width,'library OK')
    load(p,power())
    def colors():return {v[0]:v[1] for v in styles(p) if v[0]!='earth'}
    assert len(set(colors().values()))==1,colors()
    shot('neutral')
    setpref(p,'wireDesign','auto')
    auto=colors()
    assert len(set(auto.values()))==3,auto
    for i in range(3):assert len({auto[f'{i}{x}'] for x in 'abcd'})==1
    shot('auto')
    p.evaluate('runBtn.click()')
    p.wait_for_timeout(300)
    assert p.locator('.wire.live').count()==3,styles(p)
    shot('open')
    p.locator('.device[data-id=q]').click()
    p.wait_for_timeout(350)
    assert p.locator('.wire.live').count()==6,styles(p)
    shot('closed')
    setpref(p,'simColors',False)
    assert len({c for k,c in colors().items() if k.endswith('a')})==1,colors()
    setpref(p,'simColors',True)
    p.evaluate('runBtn.click()')
    setpref(p,'wireDesign','neutral')
    p.click('#wirePaletteBtn')
    p.click('#wireChoices [data-color="#1251ed"]')
    assert p.input_value('#wireDesign')=='custom'
    setpref(p,'wireDesign','auto')
    p.evaluate('editorSettingsBtn.click()')
    shot('preferences')
    p.reload()
    assert p.input_value('#wireDesign')=='auto'
    setpref(p,'peDashes',False)
    assert p.evaluate("document.body.classList.contains('solid-earth')")
    for enabled in (True,False):
        p.evaluate("v=>localStorage.setItem('simuplc_control_editor_preferences_v1',JSON.stringify({showWireColors:v,wireL1:'#123456'}))",enabled)
        p.reload()
        assert p.input_value('#wireDesign')==('auto' if enabled else 'neutral')
        assert p.evaluate("window.__simuplcEditorPrefs.wireL1")=='#123456'
        assert p.is_checked('#simManual')==enabled
    assert not errors,errors
    print(width,'phase chain OK')
    p.close()
def scenarios(b):
    p=setup(b)
    theme(p,'graphite')
    setpref(p,'wireDesign','auto')
    def switched(data,tag,idx):
        key=f'ctrl{idx}'
        x=960+idx*220
        data['elements'] += [element(key,'coil',x,800,tag),element(key+'s','selector_no',x,600,'S'+str(idx+1)),
                             element(key+'n','neutral_n',x+110,430,'N'),element(key+'l','line_l',x+20.5,430,'L')]
        data['wires'] += [wire(key+'w1',key+'l','1',key+'s','1'),wire(key+'w2',key+'s','2',key,'A1'),wire(key+'w3',key,'A2',key+'n','1')]
    def click(id):
        p.locator(f'.device[data-id={id}]').click()
        p.wait_for_timeout(220)
    def motor():
        return p.evaluate("""()=>{const s=SimuPLCControlEditor.getState(),m=s.elements.find(e=>e.id==='m');return [m.motorRunning,m.motorDirection,!!s.shortCircuit]}""")
    def auto(id):
        return p.locator(f'.wire[data-id="{id}"]').evaluate("n=>n.classList.contains('auto-tint')")
    data=power()
    switched(data,'KM1',0)
    load(p,data)
    p.evaluate('runBtn.click()')
    click('q')
    click('ctrl0s')
    print('direct',motor())
    assert motor()[0] and not motor()[2]
    direction=motor()[1]
    click('ctrl0s')
    assert not motor()[0]
    p.evaluate('runBtn.click()')
    data['elements'].append(element('reverse','contactor_3p',875,700,'KM2'))
    switched(data,'KM2',1)
    for i in range(3):
        data['wires'] += [wire('in'+str(i),'q',str(2+2*i),'reverse',str(1+2*i)),
                          wire('out'+str(i),'reverse',str(2+2*i),'f',str(5-2*i))]
    load(p,data)
    assert auto('0b') and not auto('0d') and auto('1d') and not auto('2d')
    p.evaluate('runBtn.click()')
    click('q')
    click('ctrl1s')
    print('reverse',motor())
    assert motor()[0] and motor()[1]!=direction and not motor()[2]
    p.evaluate('runBtn.click()')
    data=power()
    data['elements'] += [element('source2','positive',925,350,'+')]
    data['wires'].append(wire('other','source2','1','q','1'))
    load(p,data)
    assert not auto('0a') and not auto('0d') and auto('1d')
    print('multiple potentials OK')
    data=power()
    data['elements'][4]['type']='motor_3p_6wire'
    for w in data['wires']:
        if w['id'].endswith('d'):w['b']['t']+='1'
    data['elements'] += [element('star','contactor_3p',480,1150,'KM2'),element('delta','contactor_3p',880,1150,'KM3')]
    for i in range(3):
        data['wires'] += [wire('y'+str(i),'m','UVW'[i]+'2','star',str(1+2*i)),
                          wire('di'+str(i),'f',str(2+2*i),'delta',str(1+2*i)),
                          wire('do'+str(i),'delta',str(2+2*i),'m','WUV'[i]+'2')]
        switched(data,'KM'+str(i+1),i)
    data['wires'] += [wire('y12','star','2','star','4'),wire('y23','star','4','star','6')]
    load(p,data)
    assert not auto('y12') and not auto('y23')
    p.evaluate('runBtn.click()')
    click('q')
    click('ctrl0s')
    click('ctrl1s')
    print('star',motor())
    assert motor()[0] and not motor()[2]
    click('ctrl1s')
    click('ctrl2s')
    print('delta',motor())
    assert motor()[0] and not motor()[2]
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        scenarios(b)
        for size in [(390,844),(820,1180),(1366,768)]:test(b,*size)
        b.close()
    suite['server'].shutdown()
