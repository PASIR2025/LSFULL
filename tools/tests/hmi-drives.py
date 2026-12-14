"""Unified motor and pump, linked belt and tank discharge."""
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
    # Inject only in this browser test to drive the same simulation step with known PLC values.
    instrumentation = """window.testDrive=(outputs,analogOutputs)=>{
      const state={outputs,analogOutputs};
      const belt=project.elements.find(e=>e.id==='belt');
      const motor=project.elements.find(e=>e.id==='motor1');
      const tank=project.elements.find(e=>e.id==='tank1');
      tank.analogValue=50;tank.drainSpeed=20;
      currentState=()=>state;project.mode='operate';hardStopped=false;simulationRunning=true;
      lastProcessTick=performance.now()-250;processTankSimulation();updateRuntimeUi();
      const result=[beltRate(belt,state),tank.analogValue,motorState(motor,state).phase];
      project.mode='design';simulationRunning=false;hardStopped=true;
      return result;
    };"""
    def fixture(route):
        html=(root/'index.html').read_text()
        route.fulfill(content_type='text/html',body=html.replace('window.SimuPLCHMI={getProject:',instrumentation+'window.SimuPLCHMI={getProject:'))
    page.route('http://127.0.0.1:%d/' % server.server_port,fixture)
    page.goto('http://127.0.0.1:%d/' % server.server_port)
    page.wait_for_function('window.SimuPLCHMI && window.SimuPLCControlHost && ladderFrame.contentWindow.LadderEditor')
    page.wait_for_timeout(1600)
    page.evaluate("window.isFull=true;SimuPLCHMIPlan.refresh()")
    page.evaluate("""()=>{
      document.getElementById('modeHMIBtn').click();
      SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',source:'fbd',elements:[
      {id:'motor1',type:'motor',tag:'Q1',tag2:'Q2',x:110,y:55,w:265,h:210},
      {id:'belt',type:'conveyor',tag:'Q5',x:75,y:315,w:750,h:160,spawnAtEntry:false},
      {id:'pump1',type:'pump',tag:'Q4',x:485,y:50,w:255,h:195},
      {id:'tank1',type:'analog-tank',vessel:'vertical',analogMode:'process',x:860,y:55,w:250,h:365,liquidPorts:{}}
      ]})
    }""")
    def read(key):
        return page.evaluate("id=>SimuPLCHMI.getProject().elements.find(e=>e.id===id)",key)
    def select(key,val):
        page.locator('#'+key).select_option(val)
    def reload():
        page.evaluate("SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))")
    assert page.locator('[data-hmi-add=analog-motor],[data-hmi-add=analog-pump]').count()==0
    page.locator('.motor-section').click()
    assert page.locator('#starterKind').input_value()=='reverse'
    select('driveKind','analog')
    assert read('motor1')['type']=='analog-motor'
    assert read('motor1')['tag']=='AO1'
    select('driveHz','60')
    select('driveKind','digital')
    assert read('motor1')['tag2']=='Q2'
    select('starterKind','star')
    assert page.locator('#hmiPropTag3').is_visible()
    select('driveKind','analog')
    page.locator('.hmi-conveyor-belt').click()
    select('beltMotor','motor1')
    for field,number in [('W',900),('H',125)]:
        entry=page.locator('#hmiProp'+field)
        entry.fill(str(number))
        entry.press('Tab')
    reload()
    assert (read('belt')['w'],read('belt')['h'])==(900,125),read('belt')
    assert read('belt')['motorId']=='motor1'
    page.locator('.pump-section').click()
    select('driveKind','analog')
    assert read('pump1')['type']=='analog-pump'
    page.locator('#hmiPipes').click()
    for key,direction in [('tank1','out'),('pump1','in')]:
        page.locator(f'[data-equipment={key}][data-pipe-edit={direction}]').click()
    page.locator('#hmiPipes').click()
    reload()
    assert read('tank1')['liquidPorts']['discharge']=='pump1'
    page.locator('[data-vessel]').click()
    assert page.locator('#flow-discharge').input_value()=='pump1'
    select('flow-discharge','')
    select('flow-discharge','pump1')
    assert read('tank1')['liquidPorts']['discharge']=='pump1'
    page.evaluate("""()=>{
      const p=SimuPLCHMI.getProject();
      const m=p.elements.find(e=>e.id==='motor1');
      Object.assign(m,{tag:'AO1',tag2:'Q1',tag3:'Q2',commandScaleMode:'percent'});
      Object.assign(p.elements.find(e=>e.id==='pump1'),{tag:'AO2',commandScaleMode:'percent'});
      p.elements.push({id:'valve1',type:'valve',tag:'Q4',label:'Descarga',x:150,y:500,w:160,h:150});
      const t=p.elements.find(e=>e.id==='tank1');
      t.liquidPorts.outlet='valve1';
      SimuPLCHMI.loadProject(p);
    }""")
    for run,reverse,opened,expected in [(False,False,False,0),(True,False,False,.5),(True,True,True,-.5)]:
        speed,level,_=page.evaluate("o=>testDrive(o,{AO1:50,AO2:50})",dict(Q1=run,Q2=reverse,Q4=opened))
        assert speed==expected,(speed,expected)
        assert (46.9<=level<=47.51 if opened else level==50),level
    assert page.evaluate("testDrive({Q1:true,AO1:true},{})[0]")==0
    assert all(e=='Invalid or unexpected token' for e in errors),errors
    print('OK HMI 4.6.1 · mode switching, sizing, motor, pump, ports and reload')
    browser.close()
