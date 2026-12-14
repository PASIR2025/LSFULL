"""Check the actual electrical solver, bridge, motor, pump and liquid model."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright

suite=runpy.run_path(str(Path(__file__).with_name('control-motors.py')))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=b.new_page(viewport={'width':1400,'height':900},service_workers='block')
    p.set_default_timeout(6000)
    p.on('pageerror',lambda e:print(str(e)[:120]))
    p.goto(suite['url'])
    p.wait_for_function('window.SimuPLCHMI&&window.SimuPLCControlHost')
    p.wait_for_timeout(1600)
    p.evaluate("""async model=>{
      window.isFull=true;SimuPLCHMIPlan.refresh();
      await SimuPLCControlHost.setProject(model);
      document.getElementById('modeHMIBtn').click();
      SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',source:'control',elements:[
       {id:'a',type:'motor',label:'Motor A',tag:'Q1',x:70,y:80,w:300,h:240},
       {id:'b',type:'motor',label:'Motor B',tag:'M2',powerLink:true,x:460,y:80,w:300,h:240},
       {id:'p',type:'pump',tag:'M2',powerLink:true,x:150,y:390,w:270,h:220},
       {id:'t',type:'tank',vessel:'vertical',analogMode:'process',level:30,analogValue:30,liquidPorts:{supply:'p'},x:860,y:105,w:260,h:400}
      ]})
    }""",suite['motors']())
    p.select_option('#hmiProgramSource','control')
    p.locator('.motor-section').first.click()
    p.select_option('#driveKind','power')
    p.wait_for_function("Array.from(powerMotor.options).some(o=>o.value==='M1')")
    p.select_option('#powerMotor','M1')
    def run():
        p.click('#hmiOperateModeBtn')
        p.wait_for_timeout(1600)
        print(p.locator('.hmi-motor-state').all_text_contents(),p.locator('.hmi-pump-state').all_text_contents())
        return p.evaluate("Array.from(document.querySelectorAll('[data-shaft]'),n=>n.spin?n.spin.playbackRate*(n.spin.effect.getTiming().direction==='reverse'?-1:1):0)")
    rates=run()
    assert rates==[1,-1],rates
    assert 'SIN CAUDAL' in p.locator('.hmi-pump-state').inner_text()
    p.click('#hmiOperateModeBtn')
    p.locator('.pump-section').click()
    p.select_option('#pumpForward','reverse')
    assert run()==rates
    assert p.locator('.hmi-pump-state').inner_text()=='FUNCIONANDO'
    p.click('#hmiOperateModeBtn')
    p.evaluate('m=>SimuPLCControlHost.setProject(m)',suite['star_delta']())
    assert run()==[.65,-1]
    p.click('#hmiOperateModeBtn')
    model=suite['motors']()
    model['wires']=[]
    p.evaluate('m=>SimuPLCControlHost.setProject(m)',model)
    assert run()==[0,0]
    b.close()
suite['suite']['server'].shutdown()
