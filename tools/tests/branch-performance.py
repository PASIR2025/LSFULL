"""Frame intervals while changing one FBD wire in emulated mobile Chromium."""
from pathlib import Path
import runpy,subprocess,statistics
from playwright.sync_api import sync_playwright
s=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
url=s['url']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [390,820]:
        for ref in ['cb0752f','work']:
            p=b.new_page(viewport=dict(width=width,height=844),has_touch=True,is_mobile=True,service_workers='block')
            p.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
            if ref!='work':
                for f in ['index.html','assets/js/fbd/fbd-segments.js']:
                    data=subprocess.check_output(['git','show',ref+':'+f],cwd=s['ROOT'])
                    p.route(url+f+'*',lambda r,*,data=data:r.fulfill(body=data,content_type='text/html' if 'html' in r.request.url else 'text/javascript'))
            p.goto(url+'index.html',wait_until='domcontentloaded')
            p.wait_for_timeout(2800)
            p.evaluate('modeFBDBtn.click()')
            p.wait_for_timeout(950)
            for count in [3,21,60]:
                p.evaluate("""count=>{
                  while(connections.length<count){
                    let y=100+connections.length*90;
                    createNode('input',100,y);
                    for(let i=0;i<3;i++)createNode('output',650,y+240*i);
                    for(let i of [-3,-2,-1])SimuPLCFBDWiring.create(nodes.at(-4).output,nodes.at(i).inputs[0]);
                  }
                  updateConnections()
                }""",count)
                p.wait_for_timeout(350)
                times=p.evaluate("""async()=>{
                  let times=[],last=performance.now();
                  for(let i=0;i<36;i++){
                    const c=connections[0];
                    c.bends=[{x:320+i,y:160}];renderConnection(c);
                    await new Promise(requestAnimationFrame);
                    const t=performance.now();times.push(t-last);last=t;
                  }
                  return times.slice(6);
                }""")
                print(width,ref,count,round(statistics.median(times),1),round(sorted(times)[28],1),flush=True)
            p.close()
    b.close()
s['server'].shutdown()
