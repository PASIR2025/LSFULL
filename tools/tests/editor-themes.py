"""Perfil temporal de Chromium, sin conexión con servicios externos."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,runpy,sys
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
out=Path('/tmp/themes382')
out.mkdir(exist_ok=True)
url='https://pasir2025.github.io/LSFULL/' if '--live' in sys.argv else suite['url']
def fixture(name):
    return json.loads((suite['ROOT']/f'docs/generated-tests/{name}_pid_pwm_state.json').read_text())

def check(browser,width,height):
    page=browser.new_page(viewport=dict(width=width,height=height),has_touch=width<1000,is_mobile=width<1000)
    page.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) and r.request.method=='GET' else r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(9000)
    def boot():
        page.goto(url,wait_until='domcontentloaded')
        page.wait_for_function('!!window.SimuPLCUnifiedProjects && !!window.SimuThemes')
        page.wait_for_timeout(2600)
        def child(id):return page.locator('#'+id+'Frame').element_handle().content_frame()
        return {'Control':child('control'),'Ladder':child('ladder'),'FBD':page.main_frame}
    frames=boot()
    ev=page.evaluate
    def mode(name):
        ev("name=>document.getElementById('mode'+name+'Btn').click()",name)
        page.wait_for_timeout(340)
    mode('FBD')
    ev("async ([f,l])=>{await deserializeFBD(f);createNode('and',320,345);await SimuPLCSeparateEditors.loadLadderState(l)}",[fixture('fbd'),fixture('ladder')])
    mode('Control')
    suite['load'](frames['Control'],suite['project']())
    hmi=ev('SimuPLCHMI.getProject()')
    for name in ('Ladder','FBD'):
        assert not frames[name].locator('#themeBtnTwo,#sharedThemeBtn,#sharedThemes').count()
    def select(id):
        mode('Control')
        frame=frames['Control']
        def click(sel):
            if width<1000:frame.tap(sel)
            else:frame.click(sel)
        click('#editorSettingsBtn')
        click('#sharedThemeBtn')
        if width==1366 and idx==2:page.screenshot(path=out/'menu.png')
        click(f'#sharedThemes [data-theme="{id}"]')
        click('#editorSettingsClose')
        page.wait_for_timeout(180)
        for f in frames.values():assert f.evaluate('SimuThemes.id')==id
    def model():
        return [ev('serializeFBD().connections'),frames['Ladder'].evaluate('getLadderProject().proWires'),frames['Control'].evaluate('SimuPLCControlEditor.getProject().wires')]
    baseline=model()
    colors=dict(original='#ffffff',logosoft='#eef2f6',plomo='#e3e7eb',graphite='#2d343b',deep='#101419')
    for idx,id in enumerate(colors):
        select(id)
        for name,f in frames.items():
            mode(name)
            if name=='FBD':
                ev('''()=>{panX=56;panY=70;scale=Math.min(1.0,(innerWidth-80)/820);updateTransform();updateConnections()}''')
                page.wait_for_timeout(160)
                gradient=f.locator('#workspace .node:not(.analog-node)').first.evaluate('n=>getComputedStyle(n).backgroundImage')
                expected={'original':'radial-gradient','logosoft':'255, 231, 123','plomo':'240, 243, 246',
                          'graphite':'207, 213, 220','deep':'207, 213, 220'}
                assert expected[id] in gradient,(id,gradient)
                analog=f.locator('#workspace .analog-node').first.evaluate('n=>getComputedStyle(n).backgroundImage')
                assert ('237, 248, 255' if id=='original' else expected[id]) in analog,(id,analog)
            selector=dict(Control='#paper',Ladder='#ladderCanvas',FBD='#workspace')[name]
            color=f.locator(selector).evaluate("n=>getComputedStyle(n).backgroundColor")
            assert color=='rgb'+str(tuple(bytes.fromhex(colors[id][1:]))),(name,color,id)
            if width>1000 or id=='deep':
                page.screenshot(path=out/f'{width}-{name}-{id}.png')
        assert ev('SimuPLCHMI.getProject()')==hmi
        assert model()==baseline
        if id=='deep':
            assert ev("getComputedStyle(document.querySelector('.term-label')).color")=='rgb(227, 237, 247)'
            assert frames['Ladder'].evaluate("state.lineColor")=='#e3edf7'
        print(width,id,'OK')
    if width==1366:
        mode('Control')
        c=frames['Control']
        c.evaluate('runBtn.click()')
        c.wait_for_selector('.wire.live',state='attached')
        c.evaluate('runBtn.click()')
        mode('FBD')
        assert ev('()=>{SimuPLCFBDSimulation.start();return SimuPLCFBDSimulation.isRunning()}')
        ev('SimuPLCFBDSimulation.stop({silent:true})')
        mode('Ladder')
        l=frames['Ladder']
        l.evaluate('toggleSimulationMode()')
        l.wait_for_function('state.simulationOn')
        l.evaluate('toggleSimulationMode()')
        print('Simulation OK')
    if width==1366 and '--live' not in sys.argv:
        page.wait_for_function('!!navigator.serviceWorker.controller')
        page.context.set_offline(True)
    frames=boot()
    assert all(f.evaluate('SimuThemes.id')=='deep' for f in frames.values())
    # Known pre-existing parse error in simuplc-save-choice-pdf-final on each load.
    if errors:
        assert errors==['Invalid or unexpected token']*2,errors
        bad=ev('''()=>Array.from(document.scripts).filter(s=>!s.src&&(!s.type||s.type==='text/javascript')).filter(s=>{
            try{new Function(s.textContent);return false}catch(e){return true}
        }).map(s=>s.id)''')
        assert bad==['simuplc-save-choice-pdf-final'],bad
    page.close()
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for size in [(1366,768),(390,844),(820,1180)]:check(b,*size)
        b.close()
    suite['server'].shutdown()
