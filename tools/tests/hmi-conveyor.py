"""Check belt-relative placement and visible beam edges in Chromium."""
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
    page.evaluate("document.getElementById('modeHMIBtn').click()")
    for angle, dx, dy in [(0,1,0),(90,0,1),(180,-1,0),(270,0,-1)]:
        for length in [400, 520]:
            page.evaluate("""([rotation,w])=>SimuPLCHMI.loadProject({
              type:'simuplc-hmi-v1',source:'fbd',elements:[
                {id:'b',type:'conveyor',tag:'Q1',tag2:'I1',tag3:'I2',tag4:'I3',
                 x:600-w/2,y:280,w,h:160,rotation,beam25:20,spawnAtEntry:false},
                {id:'c',type:'box',x:50,y:60,w:120,h:90,homeBeltId:'b',homePercent:20}
              ]})""", [angle,length])
            page.evaluate('SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))')
            x,y=page.evaluate("SimuPLCHMI.getProject().elements.filter(e=>e.id==='c').map(e=>[e.x+e.w/2,e.y+e.h/2])[0]")
            assert abs(x-600+.3*length*dx)<.01 and abs(y-360+.3*length*dy)<.01,(angle,x,y)
            sensor=page.locator('[data-conveyor-sensor=I1]')
            assert sensor.get_attribute('data-signal')=='1'
            r=sensor.bounding_box()
            c=page.locator('.hmi-box-shape').bounding_box()
            axis,size=('x','width') if dx else ('y','height')
            assert abs(r[axis]+r[size]/2-c[axis]-c[size]/2)<1
    page.locator('.hmi-box-shape').click()
    for percent,signal in [(26.0,'1'),(26.1,'0'),(50,'0')]:
        page.locator('#boxPercent').fill(str(percent))
        page.locator('#boxPercent').press('Tab')
        assert sensor.get_attribute('data-signal')==signal,percent
    assert page.locator('[data-conveyor-sensor=I2]').get_attribute('data-signal')=='1'
    assert all(e=='Invalid or unexpected token' for e in errors),errors
    print('OK HMI 4.6 · 4 orientations, 2 lengths, save/reload, beam edges')
    browser.close()
