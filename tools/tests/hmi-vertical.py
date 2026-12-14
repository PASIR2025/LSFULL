#!/usr/bin/env python3
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
MOCK="""<script>(function(){var d=new Map();var s={getItem:k=>d.has(String(k))?d.get(String(k)):null,setItem:(k,v)=>d.set(String(k),String(v)),removeItem:k=>d.delete(String(k)),clear:()=>d.clear()};Object.defineProperty(window,'localStorage',{value:s,configurable:true});})();</script>"""
def inline(html):
 def sr(m):
  p=ROOT/m.group(1).split('?',1)[0].replace('./','')
  return '<script>'+p.read_text(encoding='utf-8')+'</script>' if p.exists() else m.group(0)
 def cr(m):
  p=ROOT/m.group(1).split('?',1)[0].replace('./','')
  return '<style>'+p.read_text(encoding='utf-8')+'</style>' if p.exists() else m.group(0)
 html=re.sub(r'<script[^>]+src=["\']([^"\']+)["\'][^>]*>\s*</script>',sr,html,flags=re.I)
 html=re.sub(r'<link[^>]+href=["\']([^"\']+\.css(?:\?[^"\']*)?)["\'][^>]*>',cr,html,flags=re.I)
 return html
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':1400,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 html=MOCK+inline((ROOT/'index.html').read_text(encoding='utf-8'));html=re.sub(r'(<iframe[^>]+id=["\']ladderFrame["\'][^>]+)src=["\'][^"\']+["\']',r'\1src="about:blank"',html,flags=re.I)
 # Instrument the existing closure only in this isolated browser fixture.
 html=html.replace('window.SimuPLCHMI={getProject:',"""window.testTank={
   drive(run,pct){
     const t=this.read();t.analogValue=50;
     currentState=()=>({outputs:{Q3:run},analogOutputs:{AO1:100,AO2:pct}});
     this.tick();updateRuntimeUi();return t.analogValue;
   },
   devicesSelect(){selectedId=this.read().id;renderProperties()},
   devices(){
     const t=this.read();
     selectedId=t.id;t.x=530;t.y=120;t.w=260;t.h=360;
     for(const [id,type,tag,x,y,label] of [
       ['p','pump','Q3',30,210,'P-01'],['v','analog-valve','AO1',290,100,'V-01'],
       ['d','valve','Q4',915,360,'V-02']]){
       project.elements.push(normalizeElement({id,type,tag,x,y,label,w:190,h:175,commandScaleMode:'percent'}));
     }
     renderCanvas();renderProperties();
   },
   trial(pressure,open,drain){
     const t=this.read();t.analogValue=50;
     currentState=()=>({outputs:{Q1:true,Q3:pressure,Q4:drain},analogOutputs:{AO1:open}});
     this.tick();updateRuntimeUi();return t.analogValue;
   },
   link(value){analogRuntime(this.read(),document.querySelector("#hmiCanvas .hmi-object-analog-tank"),{analogInputs:{AI1:value}})},
   simulate(){virtualContacts.clear();currentState=()=>({outputs:{Q1:true,Q2:false}});clearAll();project.source='fbd';
     createNode('input',100,100);createNode('input',100,200);
     nodes.forEach((n,i)=>n.name='I'+(i+1));
     window.contacts=()=>Object.fromEntries(nodes.map(n=>[n.name,!!n.value]))},
   tick(){simulationRunning=true;hardStopped=false;project.mode='operate';lastProcessTick=performance.now()-250;processTankSimulation();},
   read(){return project.elements.find(HmiProcesses.vertical)}
 };window.SimuPLCHMI={getProject:""")
 pg.set_content(html,wait_until='load',timeout=120000)
 pg.wait_for_timeout(1300)
 pg.evaluate("""()=>{
 window.isFull=false;
 document.getElementById('modeHMIBtn').click();
 SimuPLCHMI.newProject();
 document.querySelector('[data-hmi-add="vertical-tank"]').click();
 }""")
 box=pg.locator("#hmiCanvas").bounding_box()
 pg.mouse.click(box["x"]+box["width"]*.4,box["y"]+box["height"]*.4)
 def change(key,value):
  pg.evaluate("""([id,value])=>{
   const c=document.getElementById(id);
   if(c.type==='checkbox')c.checked=value;else c.value=value;
   c.dispatchEvent(new Event(c.type==='text'&&!id.startsWith('vessel-')?'input':'change',{bubbles:true}));
  }""",[key,value])
 def tank():
  return pg.evaluate('testTank.read()')
 assert tank()['type']=='tank'
 assert pg.locator('#vesselKind option[value="analog-tank"]').evaluate("o=>o.disabled")
 assert pg.locator('[data-hmi-add="tank"],[data-hmi-add="analog-tank"]').count()==0
 change('digitalLevel',36)
 assert tank()['analogValue']==36
 area=pg.locator('#hmiCanvas [data-vessel]').bounding_box()
 x,y=area['x']+area['width']/2,area['y']+area['height']/2
 for pinned in [True,False]:
  pg.locator('#hmiPinned').set_checked(pinned)
  start=tank()['x']
  pg.mouse.move(x,y)
  pg.mouse.down()
  pg.mouse.move(x+45,y,steps=4)
  pg.mouse.up()
  assert (tank()['x']==start)==pinned
  assert pg.locator('.hmi-selection-frame').count()==1
 pg.evaluate('window.isFull=true;SimuPLCHMIPlan.refresh()')
 saved=pg.evaluate('SimuPLCHMI.getProject()')
 # Legacy files: map sensor slots, physical dimensions and only unique drives.
 pg.evaluate('SimuPLCHMI.applyTankTemplate()')
 digital=tank()
 assert digital['lowInput']=='I2' and digital['highInput']=='I6'
 assert digital['lowSensorContactType']=='nc'
 assert digital['w']==330 and digital['h']==425
 assert set(digital['liquidPorts'])=={'supply','outlet'}
 assert pg.locator('[data-probe="low"] [data-bit]').text_content()=='1'
 assert pg.locator('[data-probe="high"] [data-bit]').text_content()=='0'
 pg.evaluate("""SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',elements:[
 {id:'vintage',type:'tank',tag:'I2',tag2:'I1',level:90,lowSensorContactType:'nc',tag3:'Q1',tag4:'Q2',x:40,y:75,w:265,h:400},
 {id:'a',type:'pump',tag:'Q1'},{id:'b',type:'pump',tag:'Q1'},{id:'c',type:'valve',tag:'Q2'}]})""")
 assert tank()['liquidPorts']=={'outlet':'c'} and tank()['tag3']=='Q1'
 assert tank()['lowInput']=='I2' and tank()['highInput']=='I1'
 assert pg.locator('[data-probe="low"] [data-bit]').text_content()=='0'
 assert pg.locator('[data-probe="high"] [data-bit]').text_content()=='1'
 pg.evaluate("SimuPLCHMI.loadProject(SimuPLCHMI.getProject())")
 assert tank()['w']==265 and tank()['h']==400 and tank()['lowInput']=='I2'
 pg.evaluate('SimuPLCHMI.applyPidLevelTemplate()')
 assert tank()['transmitter']=='AI1' and tank()['liquidPorts']['supply']
 pg.evaluate("""()=>{
   clearAll();createNode('analog_input',160,160);nodes[0].name='AI1';
   testTank.tick();
 }""")
 assert abs(pg.evaluate('nodes[0].analogValue')-tank()['analogValue'])<.001
 pg.evaluate("""SimuPLCHMI.loadProject({type:'simuplc-hmi-v1',elements:[
 {id:'analog',type:'analog-tank',analogMode:'process',analogValue:35,analogMin:10,analogMax:110,tag:'AI2',tag3:'AO1',tag4:'AO2',x:30,y:50,w:310,h:410},
 {id:'drive',type:'analog-pump',tag:'AO1',commandScaleMode:'percent'},
 {id:'gate',type:'analog-valve',tag:'AO2',commandScaleMode:'percent'}]})""")
 assert tank()['liquidPorts']=={'supply':'drive','outlet':'gate'}
 assert tank()['level']==25 and tank()['transmitter']=='AI2'
 pg.evaluate("SimuPLCHMI.newProject()")
 pg.evaluate('data=>SimuPLCHMI.loadProject(data)',saved)
 area=pg.locator('#hmiCanvas [data-vessel]').bounding_box()
 pg.mouse.click(area['x']+area['width']/2,area['y']+area['height']/2)
 change('vesselKind','analog-tank')
 assert tank()['analogMode']=='process'
 change('vesselSource','read')
 assert tank()['analogMode']=='read'
 change('hmiPropAnalogMin',10)
 change('hmiPropAnalogMax',90)
 for raw,expected in [(0,0),(50,50),(110,100)]:
  pg.evaluate('v=>testTank.link(v)',raw)
  assert pg.locator('[data-percent]').first.text_content()==f'{expected} %'
 change('vesselPercent',False)
 assert pg.locator('[data-percent]').count()==0
 change('vesselPercent',True)
 change('vessel-liquid','#04adab')
 change('hmiPropW',300)
 change('hmiPropX',220)
 change('hmiPropLabel','TK-101')
 change('vesselSource','process')
 change('hmiPropAnalogValue',58)
 change('hmiPropFillSpeed',20)
 change('hmiPropDrainSpeed',12)
 change('hmiPropTag3','Q1')
 change('hmiPropTag4','Q2')
 change('vessel-lowInput','I1')
 change('vessel-highInput','I2')
 assert tank()['liquid']=='#04adab' and tank()['x']==220 and tank()['w']==300
 assert tank()['label']=='TK-101' and tank()['analogMode']=='process'
 pg.wait_for_timeout(450)
 pg.screenshot(path='/tmp/scene.png')
 pg.evaluate('document.getElementById("hmiDuplicateBtn").click()')
 assert pg.locator('#hmiCanvas [data-vessel]').count()==2
 pg.evaluate('document.getElementById("hmiDeleteSelectedBtn").click()')
 assert pg.locator('#hmiCanvas [data-vessel]').count()==1
 before=tank()
 pg.evaluate('SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))')
 for key in ['liquid','percentVisible','analogMode','analogMin','analogMax','analogValue','lowInput','highInput','fillSpeed','drainSpeed','label','tag3','tag4']:
  assert before[key]==tank()[key],key
 pg.evaluate('testTank.devices()')
 change('vesselSource','read')
 assert pg.locator('#flow-inlet').is_visible()
 change('flow-inlet','v')
 assert tank()['analogMode']=='process'

 # Replace dropdown links with a pump-first graphical connection.
 pg.evaluate("testTank.read().liquidPorts={};SimuPLCHMI.loadProject(SimuPLCHMI.getProject())")
 pg.locator('#hmiPipes').click(timeout=3000)
 def port(index):
  pg.locator('#hmiCanvas circle[data-pipe-edit]').nth(index).click(timeout=2500)
 # Tank in/out, pump out, inlet valve in/out, discharge valve in/out.
 for i in (2,3,4,0,1,5):port(i)
 assert tank()['liquidPorts']==dict(supply='p',inlet='v',outlet='d'),tank()['liquidPorts']
 def tube():
  path=pg.locator('[data-pipe-edit=route]').first
  return path.evaluate("""p=>{
    const q=p.getPointAtLength(p.getTotalLength()*.5).matrixTransform(p.getScreenCTM());
    return [q.x,q.y]}""")
 x,y=tube()
 pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+26,y+24,steps=5);pg.mouse.up()
 pg.evaluate('SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))')
 assert pg.evaluate("SimuPLCHMI.getProject().elements.find(e=>e.id==='p').pipeBend.to")== 'v'
 pg.mouse.click(*tube())
 pg.locator('#pipeTools button').nth(1).click(timeout=2500)
 assert not tank()['liquidPorts'].get('supply')
 port(2);port(3)
 pg.locator('#hmiPipes').click()
 pg.evaluate('testTank.devicesSelect()')
 for key,value in [('supply','p'),('inlet','v'),('outlet','d')]:
  change('flow-'+key,value)
 assert tank()['liquidPorts']==dict(supply='p',inlet='v',outlet='d')
 pg.wait_for_timeout(350)
 pg.screenshot(path='/tmp/connected.png')
 pg.evaluate('window.savedHMI=SimuPLCHMI.getProject();SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(savedHMI)))')
 assert tank()['liquidPorts']['supply']=='p'
 assert pg.evaluate('testTank.trial(false,100,false)')==50
 assert pg.evaluate('testTank.trial(true,0,false)')==50
 assert pg.locator('[data-id=v] .valve-section').get_attribute('data-rate')=='0'
 assert pg.locator('#hmiCanvas path[stroke-dasharray="14 10"]').evaluate_all('paths=>paths.length===3&&paths.every(p=>p.style.opacity==="0")')
 assert 52.49<=pg.evaluate('testTank.trial(true,50,false)')<=53.01
 assert pg.locator('[data-id=v] .valve-section').get_attribute('data-rate')=='0.5'
 assert pg.locator('#hmiCanvas path[stroke-dasharray="14 10"]').evaluate_all('paths=>paths.map(p=>p.style.opacity)')==['1','1','0']
 assert 54.99<=pg.evaluate('testTank.trial(true,100,false)')<=56.01
 assert 46.39<=pg.evaluate('testTank.trial(false,0,true)')<=47.01
 assert pg.locator('[data-id=d] .hmi-valve-state').text_content()=='ABIERTA'
 pg.evaluate("""()=>{
   const copy=JSON.parse(JSON.stringify(savedHMI));
   Object.assign(copy.elements.find(e=>e.id==='p'),{type:'analog-pump',tag:'AO2',tag2:'Q3',commandScaleMode:'percent'});
   SimuPLCHMI.loadProject(copy);
 }""")
 pg.locator('[data-id=p] .pump-section').click(timeout=3000)
 assert pg.locator('#driveHz').is_visible()
 assert pg.locator('#hmiPropTag2').is_visible()
 change('driveHz','60')
 pg.evaluate('SimuPLCHMI.loadProject(JSON.parse(JSON.stringify(SimuPLCHMI.getProject())))')
 for run,pct,hz in [(False,100,'0.0'),(True,0,'0.0'),(True,50,'30.0'),(True,100,'60.0')]:
  level=pg.evaluate("args=>testTank.drive(...args)",[run,pct])
  assert pg.locator('[data-hz]').text_content()==hz+' Hz',(run,pct,level)
  assert abs(level-50-(pct*.05 if run else 0))<1.1,level
 pg.screenshot(path='/tmp/drive.png')
 pg.evaluate('savedHMI.elements=savedHMI.elements.filter(e=>e.id!=="p");SimuPLCHMI.loadProject(savedHMI)')
 assert pg.evaluate('testTank.trial(true,100,false)')==50
 pg.evaluate('testTank.read().liquidPorts={};testTank.read().analogValue=58')
 pg.set_viewport_size({'width':412,'height':846})
 pg.wait_for_timeout(400)
 pg.screenshot(path='/tmp/mobile.png')
 pg.evaluate('testTank.simulate();testTank.tick()')
 assert 62.9<=tank()['analogValue']<=64,tank()['analogValue']
 assert pg.evaluate('contacts()')=={'I1':True,'I2':False}
 pg.evaluate('testTank.read().tag3="Q2";testTank.read().tag4="Q1";testTank.tick()')
 assert 59<=tank()['analogValue']<=61
 pg.evaluate('testTank.read().analogValue=90;testTank.tick()')
 assert pg.evaluate('contacts()')=={'I1':True,'I2':True}
 pg.evaluate('testTank.read().analogValue=10;testTank.tick()')
 assert pg.evaluate('contacts()')=={'I1':False,'I2':False}
 pg.evaluate("""()=>{
   window.sent=[];
   window.SimuPLCExternalIO={isConnected:()=>true,getState:()=>({}),
      sendInput:(...args)=>sent.push(args),sendAnalogInput:(...args)=>sent.push(args)};
   testTank.read().analogValue=90;
   testTank.tick();
 }""")
 assert pg.evaluate('contacts()')=={'I1':False,'I2':False}
 assert pg.evaluate('sent')==[]
 assert all("Failed to execute 'write' on 'Document': Invalid or unexpected token"==e for e in errs),errs
 print('OK HMI 4.3',errs)
 b.close()
