"""HMI 4.6.7: round-trip gear, starter and parallel hydraulic properties."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


root = Path(__file__).resolve().parents[2]
with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=root)) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', ignore_default_args=['--hide-scrollbars'],
                                args=['--no-sandbox','--disable-features=OverlayScrollbar'])
    page = browser.new_page(viewport={'width': 1400, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(7000)
    page.goto('http://127.0.0.1:%d/' % server.server_port)
    page.wait_for_function('window.SimuPLCHMI && window.SimuPLCControlHost && ladderFrame.contentWindow.LadderEditor')
    page.wait_for_timeout(1600)
    page.evaluate("window.isFull=true;SimuPLCHMIPlan.refresh()")
    page.evaluate("""()=>{
      document.getElementById('modeHMIBtn').click();
      SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',source:'fbd',elements:[
       {id:'a',type:'tank',vessel:'vertical',x:25,y:100,w:230,h:365,analogMode:'process',liquidPorts:{}},
       {id:'b',type:'tank',vessel:'vertical',x:926,y:100,w:230,h:365,analogMode:'process',liquidPorts:{}},
       {id:'p',type:'pump',tag:'I1',x:395,y:150,w:210,h:170},
       {id:'q',type:'pump',tag:'I4',x:670,y:300,w:210,h:170},
       {id:'m',type:'motor',tag:'I7',x:85,y:480,w:235,h:185},
       {id:'belt',type:'conveyor',motorId:'m',x:355,y:480,w:730,h:140}
      ]})
    }""")
    def select(key,value):
        page.select_option('#'+key,value)
    def set_number(key,value):
        field=page.locator('#'+key)
        field.fill(str(value))
        field.press('Tab')
    def click(id,selector):
        page.locator(f'[data-id="{id}"] '+selector).click()
    click('p','.pump-section')
    select('starterKind','star')
    assert page.locator('#hmiPropTag3').is_visible()
    set_number('flowLpm',450)
    click('a','[data-vessel]')
    select('levelUnits','both')
    select('flow-discharge','p')
    select('flow-discharge2','q')
    click('b','[data-vessel]')
    set_number('capacityL',2000)
    select('flow-supply','p')
    select('flow-supply2','q')
    click('m','.motor-section')
    select('mechanical','gear')
    set_number('gearRatio',20)
    click('belt','.hmi-conveyor-belt')
    select('mount','left')
    page.evaluate('SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))')
    elements={e['id']:e for e in page.evaluate('SimuPLCHMI.getProject().elements')}
    assert elements['a']['liquidPorts']['discharge2']=='q'
    assert elements['b']['liquidPorts']['supply2']=='q'
    assert elements['b']['capacityL']==2000
    assert elements['m']['gearRatio']==20 and elements['belt']['mount']=='left'
    assert elements['p']['flowLpm']==450 and elements['p']['starterKind']=='star'
    assert all(e=='Invalid or unexpected token' for e in errors),errors
    print('OK 4.6.7 properties')
    browser.close()
