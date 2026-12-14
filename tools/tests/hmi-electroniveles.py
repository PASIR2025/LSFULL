"""Run against the real three editors in an isolated, local Chromium context."""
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
    page.evaluate("""()=>{
      clearAll(); createNode('input',150,150); createNode('input',150,300);
      document.getElementById('modeHMIBtn').click();
      SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',source:'fbd',elements:[
        {id:'t',type:'tank',tag:'I1',tag2:'I2',level:45,x:350,y:140,w:265,h:380}
      ]});
    }""")
    # At this aspect ratio the third wheel step introduces a vertical scrollbar.
    page.set_viewport_size({'width':1280,'height':757})
    viewport=page.locator('#hmiViewport')
    viewport.hover()
    for step in range(4):
        before=page.locator('#hmiCanvasStage').get_attribute('data-scale')
        page.mouse.wheel(0,-110)
        page.wait_for_function('old=>hmiCanvasStage.dataset.scale!==old',arg=before)
        samples=page.evaluate('''async()=>{
          const frames=[];
          for(let i=0;i<10;i++){
            await new Promise(requestAnimationFrame);
            frames.push([hmiCanvasStage.dataset.scale,hmiViewport.clientWidth,hmiViewport.clientHeight].join('/'));
          }
          return [...new Set(frames)];
        }''')
        assert len(samples)==1,(step,samples)
    lamps=page.locator('[data-lamp]').evaluate_all('els=>els.map(e=>e.getBoundingClientRect().x)')
    assert len(lamps)==2 and abs(lamps[0]-lamps[1])<1
    assert lamps[0]>page.locator('[data-percent]').bounding_box()['x']
    page.click('#hmiZoomControls [data-hmi-zoom="fit"]')
    page.set_viewport_size({'width':1400,'height':900})
    page.locator('[data-vessel]').click()

    def verify(low, high):
        assert page.evaluate("""()=>[SimuPLCHMI.getProject(),JSON.parse(localStorage.getItem('simuplc_hmi_project_v1'))]
          .map(p=>{const t=p.elements.find(e=>e.id==='t');return [t.lowInput,t.highInput]})""") == [[low, high]]*2

    assert 'I1' in page.inner_text('#pick-lowInput')
    page.fill('#vessel-lowInput','i2')
    page.press('#vessel-lowInput','Tab')
    verify('I2','I1')
    page.fill('#vessel-highInput','I10')
    verify('I2','I10')
    page.select_option('#pick-highInput','I1')
    verify('I2','I1')
    page.click('#hmiOperateModeBtn')
    page.wait_for_function("nodes.some(n=>n.name==='I2'&&n.value===1)")
    assert page.evaluate("nodes.find(n=>n.name==='I1').value")==0
    page.click('#hmiOperateModeBtn')
    page.locator('[data-vessel]').click()
    page.evaluate("""()=>{
      const api=ladderFrame.contentWindow.LadderEditor;
      const data=api.getProject();
      data.rungs=[{id:'r',elements:['I5','I6'].map((label,i)=>({id:'e'+i,type:'NO',label,x:200+150*i,y:160}))}];
      api.setProject(data);
    }""")
    page.select_option('#hmiProgramSource','ladder')
    print('Ladder', page.inner_text('#pick-lowInput'))
    page.select_option('#pick-lowInput','I5')
    page.select_option('#pick-highInput','I6')
    verify('I5','I6')
    page.click('#hmiOperateModeBtn')
    page.wait_for_function('ladderFrame.contentWindow.SimuPLCHmiLadderRuntime.getState().inputs.I5===true')
    assert page.evaluate('ladderFrame.contentWindow.SimuPLCHmiLadderRuntime.getState().inputs.I6') is False
    page.click('#hmiOperateModeBtn')
    page.locator('[data-vessel]').click()
    page.evaluate("""async()=>{
      const h=SimuPLCControlHost, model=await h.getProject();
      model.elements=['SQ1','FC'].map((tag,i)=>({tag,id:'c'+i,type:'final_no',rotation:0,x:400+200*i,y:300}));
      model.wires=[]; await h.setProject(model);
    }""")
    page.select_option('#hmiProgramSource','control')
    page.select_option('#pick-lowInput','SQ1')
    page.select_option('#pick-highInput','FC')
    verify('SQ1','FC')
    page.click('#hmiOperateModeBtn')
    page.wait_for_function('SimuPLCControlHost.hmi.getState().inputs.SQ1===true')
    assert page.evaluate('SimuPLCControlHost.hmi.getState().inputs.FC') is False
    page.click('#hmiOperateModeBtn')
    assert page.evaluate("""async()=>{
      const saved=JSON.parse(JSON.stringify(await SimuPLCHMIProject.makeComplete('Prueba de sensores')));
      SimuPLCHMI.newProject();
      return await SimuPLCHMIProject.loadComplete(saved);
    }""")
    verify('SQ1','FC')
    assert all(e=='Invalid or unexpected token' for e in errors), errors
    print('OK FBD, Ladder, Control y proyecto completo',errors)
    browser.close()
    server.shutdown()
