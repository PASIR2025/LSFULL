"""FBD fast taps and CPU timing, using only the app's own resources."""
import runpy,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
url='https://pasir2025.github.io/LSFULL/' if '--live' in sys.argv else suite['url']
def check(browser,w):
    touch=w!=1366
    page=browser.new_page(viewport=dict(width=w,height=844),is_mobile=touch,has_touch=touch,service_workers='block')
    page.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) and r.request.method=='GET' else r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'index.html',wait_until='domcontentloaded')
    page.wait_for_timeout(2700)
    ev=page.evaluate
    ev('modeFBDBtn.click()')
    page.wait_for_timeout(950)
    ev("""()=>{
      document.querySelector('#sidebar').classList.add('open');
      panX=0;panY=0;scale=.55;updateTransform();
      window.stats=()=>SimuPLCFBDWiring.getDiagnostics().stats.updated;
      window.coords=el=>{let r=el.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]};
      window.times=[];
      document.addEventListener('pointerup',e=>{
        let t=performance.now(), el=e.target.closest('.terminal,.component');
        if(!el)return;
        const ready=()=>el.matches('.pin-selected,.fbd-tap-selected')||el.matches('.input')&&connections.some(c=>c.to===el);
        const mo=new MutationObserver(()=>{if(ready()){times.push([el.matches('.terminal')?'pin':'library',performance.now()-t]);mo.disconnect()}});
        mo.observe(el,{attributes:true,attributeFilter:['class']});
        setTimeout(()=>mo.disconnect(),250);
      },true)
    }""")
    page.wait_for_timeout(400)
    tap=page.touchscreen.tap if touch else page.mouse.click
    def library(kind):
        return ev("t=>coords(document.querySelector('#sidebar .component[data-type='+t+']'))",kind)
    coords=[library('input'),library('output')]
    for i in range(6):
        tap(*coords[i%2])
        tap(166+167*(i%2),185+180*(i//2))
    page.wait_for_timeout(180)
    print(w,'rapid inserts',ev('nodes.map(n=>n.type)'),ev("stats()"),flush=True)
    assert ev('nodes.length')==6
    ev("document.querySelector('#sidebar').classList.remove('open')")
    page.wait_for_timeout(350)
    for i in range(0,6,2):
        tap(*ev('i=>coords(nodes[i].output)',i))
        tap(*ev('i=>coords(nodes[i+1].inputs[0])',i))
    print('connections',ev('connections.length'),ev('times'),flush=True)
    assert ev('connections.length')==3
    # Interrupt click delivery after pointerup. A valid tap must still be committed.
    ev("""()=>{
      document.querySelector('#sidebar').classList.add('open');
      window.drop=e=>{if(e.target.closest('.component,.terminal'))e.stopImmediatePropagation()};
      window.addEventListener('click',drop,true);
    }""")
    page.wait_for_timeout(400)
    before=ev('stats()')
    tap(*library('input'));tap(185,728)
    page.wait_for_timeout(200)
    result=ev('nodes.length')
    print('without click',result,'redraws',ev('stats()')-before,flush=True)
    assert result==7
    tap(*library('output'));tap(333,728)
    ev("document.querySelector('#sidebar').classList.remove('open')")
    page.wait_for_timeout(350)
    tap(*ev('coords(nodes[7].inputs[0])'))
    tap(*ev('coords(nodes[6].output)'))
    assert ev('connections.length===4 && connections.some(c=>c.from===nodes[6].output && c.to===nodes[7].inputs[0])')
    ev("window.removeEventListener('click',drop,true)")
    ev("""()=>{
      for(let j=4;j<45;j++){
        createNode('input',220,1300+250*j);createNode('output',630,1300+250*j);
        createConnection(nodes.at(-2).output,nodes.at(-1).inputs[0]);
      }
    }""")
    page.wait_for_timeout(700)
    print(w,'scan ms',ev("""()=>{
      const sim=SimuPLCFBDSimulation;
      sim.start();
      for(const on of [true,false,true,false]){
        nodes[0].el.classList.toggle('active',on);
        sim.scan();
        if(nodes[1].value!==Number(on)) throw Error('Incorrect Q1');
      }
      const t=[];
      for(let i=0;i<25;i++){
        const begin=performance.now();
        for(let n=0;n<5;n++) sim.scan();
        t.push((performance.now()-begin)/5);
      }
      sim.stop({silent:true});return t.slice(5).sort((a,b)=>a-b)[10];
    }"""),errors,flush=True)
    assert not errors or errors==['Invalid or unexpected token'],errors
    page.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w in [390,820,1366]:check(b,w)
    b.close()
suite['server'].shutdown()
