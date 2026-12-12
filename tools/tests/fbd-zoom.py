"""Check FBD endpoints between gesture delivery and the next painted frame."""
import runpy,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
url='https://pasir2025.github.io/LSFULL/' if '--live' in sys.argv else suite['url']
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,service_workers='block')
    page.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) and r.request.method=='GET' else r.abort())
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_timeout(2700)
    ev=page.evaluate
    ev('modeFBDBtn.click()')
    page.wait_for_timeout(950)
    ev("""()=>{
      document.querySelector('#sidebar').classList.remove('open');
      panX=0;panY=0;scale=.48;updateTransform();
      createNode('input',120,400);
      createNode('output',650,650);
      createNode('input',350,220);
      createNode('and',600,980);
      createConnection(nodes[0].output,nodes[1].inputs[0]);
      createConnection(nodes[0].output,nodes[3].inputs[0]);
    }""")
    page.wait_for_timeout(600)
    ev("""()=>{
      connections[1].bends=[{x:350,y:terminalEdge(nodes[0].output).y},{x:350,y:terminalEdge(nodes[3].inputs[0]).y}];
      updateConnections();
      window.checkPins=()=>Math.max(...connections.flatMap(c=>{
        const p=c.path;
        return [c.from,c.to].map((pin,i)=>{
          const a=p.getPointAtLength(i*p.getTotalLength()).matrixTransform(p.getScreenCTM());
          const b=pin.getBoundingClientRect();
          return Math.hypot(a.x-(i?b.left:b.right),a.y-b.top-b.height/2);
        });
      }));
    }""")
    page.wait_for_timeout(450)
    ev("""()=>{
      window.original=JSON.stringify(serializeFBD().connections);
      window.scales=[];window.errorsZoom=[];
      window.sample=()=>{scales.push(scale);errorsZoom.push(checkPins());window.frame=requestAnimationFrame(sample)};
      sample();
    }""")
    session=page.context.new_cdp_session(page)
    def touch(kind,r):
        session.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[dict(x=195+k*r,y=375,id=k+1) for k in (-1,1)] if r else []))
    touch('touchStart',85)
    for radius in [105,130,155,120,90,65,46,75,85]:
        touch('touchMove',radius)
    touch('touchEnd',0)
    page.wait_for_timeout(350)
    print('pinch',ev('[errorsZoom.length,Math.max(...errorsZoom),Math.min(...scales),Math.max(...scales)]'))
    assert ev("Math.min(...scales)<.4 && Math.max(...scales)>.6")
    peak=ev("""async()=>{
       let worst=0;
       for(const z of [.7,.35,1.2,.48]){
          setZoom(z);
          // A late render from a previous edit before the queued transform.
          connections.forEach(c=>renderConnection(c));
          worst=Math.max(worst,checkPins());
          await new Promise(requestAnimationFrame);
       }
       return worst;
    }""")
    page.wait_for_timeout(400)
    print('pending redraw',peak,'settled',ev('checkPins()'))
    assert ev('cancelAnimationFrame(frame);Math.max(...errorsZoom)<1 && original===JSON.stringify(serializeFBD().connections) && connections.length===2') and peak<1
    browser.close()
suite['server'].shutdown()
