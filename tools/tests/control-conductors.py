"""Control conductor regression, visual evidence and CPU comparison against 4d5591d."""
import json, subprocess, threading, statistics
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs'/'conductores-24'
OUT.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if self.path=='/baseline.html':
            data=subprocess.check_output(['git','show','4d5591d:control.html'],cwd=ROOT)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(data)
        else: super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),lambda *a,**kw:Handler(*a,directory=str(ROOT),**kw))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
palette=['#df2435','#e07908','#2169de','#000000','#863dda','#1772bd','#159447','#d02677','#2267d5']
def project(count=3):
    elements,wires=[],[]
    def add(t,x,y,tag):
        id='e'+str(len(elements)+1)
        elements.append(dict(id=id,type=t,x=x,y=y,tag=tag,rotation=0))
        return id
    def wire(a,t,b,u):
        wires.append(dict(id='w'+str(len(wires)+1),a=dict(e=a,t=t),b=dict(e=b,t=u)))
    for i in range(count):
        x=500+260*(i%8)
        y=500+620*(i//8)
        l=add('line_l',x+20.5,y,'L')
        n=add('neutral_n',x+142.5,y,'N')
        pb=i%2==1
        sw=add('pb_no' if pb else 'selector_no',x,y+144,'S'+str(i+1))
        h=add('pilot',x,y+348,'H'+str(i+1))
        wire(l,'1',sw,'3' if pb else '1')
        wire(sw,'4' if pb else '2',h,'X1')
        wire(h,'X2',n,'1')
    x=520+260*min(count,8)
    wire(add('pe_independent',x,500,'PE'),'PE',add('physical_earth',x-6.833,923,'PE'),'PE')
    return dict(type='simuplc-control-v1',version=30,elements=elements,wires=wires,junctions=[])
def load(p,obj):
    p.evaluate('data=>{SimuPLCControlEditor.setProject(data);fitTop.click()}',obj)
def setup(b,before=False,width=1366,height=768):
    p=b.new_page(viewport={'width':width,'height':height},is_mobile=width<1000,has_touch=width<1000)
    p.set_default_timeout(6000)
    p.on('pageerror',lambda e:print('ERROR',e))
    p.goto(url+('baseline.html' if before else 'control.html'))
    p.wait_for_function('!!window.SimuPLCControlEditor')
    load(p,project())
    return p
def setpref(p,id,value):
    p.evaluate("""([id,v])=>{const el=document.getElementById(id);el[typeof v==='boolean'?'checked':'value']=v;el.dispatchEvent(new Event('input',{bubbles:true}))}""",[id,value])
def theme(p,t):
    setpref(p,'editorThemeSelect','light' if t=='light' else 'dark')
    setpref(p,'editorDarkCanvasSelect','deep' if t=='deep' else 'graphite')
def shot(p,name):
    p.mouse.move(3,3)
    p.wait_for_timeout(450)
    p.screenshot(path=OUT/(name+'.png'))
def styles(p):
    return p.evaluate("""()=>[...document.querySelectorAll('#wires .wire')].map(n=>{let c=getComputedStyle(n);return [n.dataset.id,c.stroke,c.strokeWidth,c.opacity,c.strokeDasharray,n.getAttribute('class')]})""")
def choose(p,i,color):
    p.locator('.wire-hit[data-id="w%d"]'%i).evaluate("n=>n.dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))")
    p.locator('#propWireColor').wait_for(state='visible')
    setpref(p,'propWireColor',color)
    p.locator('#propApply').click()
    p.evaluate('propClose.click()')
def saved(p):
    return p.evaluate('SimuPLCControlEditor.getProject()')
def bench(b):
    pages=[]
    for before in [True,False]:
        p=b.new_page(viewport={'width':1366,'height':768})
        source=(subprocess.check_output(['git','show','4d5591d:control.html'],cwd=ROOT).decode()
                if before else (ROOT/'control.html').read_text())
        # Test-only timing hooks in the HTTP response. No instrumentation in production.
        source=source.replace('window.SimuPLCControlEditor={',
            'window.drawTest=renderWires;window.simTest=updateSimulationVisualsNow;window.SimuPLCControlEditor={')
        p.route('**/control.html',lambda r:r.fulfill(body=source,content_type='text/html; charset=utf-8'))
        p.goto(url+'control.html')
        theme(p,'graphite')
        pages.append(p)
    for count in [3,36]:
        data=project(count)
        for i,w in enumerate(data['wires'][:-1]): w['wireColor']=palette[i%len(palette)]
        for p in pages:load(p,data)
        for sim in [False,True]:
            def sample(p):
                p.bring_to_front()
                return p.evaluate("""([sim,n])=>{
                  const draw=sim?simTest:drawTest;
                  const t=performance.now();
                  for(let i=0;i<n;i++){
                    draw();
                    document.getElementById('paper').getBoundingClientRect();
                    getComputedStyle(document.querySelector('.wire')).stroke;
                  }
                  return (performance.now()-t)/n
                }""",[sim,100 if count==3 else 15])
            for p in pages:
                if sim:p.evaluate('runBtn.click()')
                sample(p)
            rows=[[],[]]
            for i in range(21):
                for j in ([0,1] if i%2==0 else [1,0]):rows[j].append(sample(pages[j]))
            old,new=map(statistics.median,rows)
            print('timing',len(data['wires']), 'sim' if sim else 'edit',round(old,3),round(new,3),round(100*(new/old-1),1))
        for p in pages:p.evaluate('runBtn.click()')
    for p in pages:p.close()

def by_id(p):
    return {v[0]:v[1:] for v in styles(p)}

def check_pe(p):
    paths=by_id(p)
    assert paths['w10'][3]=='10px, 7px',paths['w10']
    assert paths['w7'][3]=='none',paths['w7'] # ordinary green wire

def colors(p):
    return [w.get('wireColor') for w in saved(p)['wires']]

def verify_pdf(p,b):
    original=colors(p)
    for mode in ['color','mono']:
        setpref(p,'wirePrintMode',mode)
        src=p.evaluate('SimuPLCControlPDFSourceV25.capture()')
        printpage=b.new_page()
        printpage.set_content(f"""<!doctype html><html><head><base href="{url}">{src['headAssets']}
        <style>@page{{margin:0;size:{src['width']}px {src['height']}px}}
        :root{{--capture-left:{-src['offsetX']}px;--capture-top:{-src['offsetY']}px}}
        html,body{{width:100%;height:100%;overflow:hidden;background:white;print-color-adjust:exact}}
        {src['extraCss']}</style></head><body>{src['html']}</body></html>""")
        check_pe(printpage)
        strokes={row[1] for row in styles(printpage)}
        assert (len(strokes)==1 if mode=='mono' else len(strokes)>4),strokes
        pdf=printpage.pdf(prefer_css_page_size=True,print_background=True,page_ranges="1")
        assert pdf.startswith(b'%PDF')
        (OUT/f'control-{mode}.pdf').write_bytes(pdf)
        print('PDF',mode,len(strokes),'stroke colors',len(pdf),'bytes')
        printpage.close()
        assert colors(p)==original
    setpref(p,'wirePrintMode','color')

def switching(p,capture=False):
    p.evaluate('runBtn.click()')
    p.wait_for_timeout(300)
    off=by_id(p)['w2']
    assert 'live' not in off[-1] and float(off[2])<1,off
    check_pe(p)
    if capture:shot(p,'sim')
    switch=p.locator('.device[data-id="e3"]')
    push=p.locator('.device[data-id="e7"]')
    for i in range(4):
        switch.click()
        p.wait_for_function("document.querySelector('.wire[data-id=w2]').classList.contains('live')")
        live=by_id(p)['w2']
        assert live[0]!=off[0] and live[1]>off[1] and live[2]=='1',(live,off)
        if i==0 and capture:
            shot(p,'on')
            for mode in ['light','graphite','deep']:
                theme(p,mode)
                if mode!='deep':shot(p,'on-'+mode)
        switch.click()
        p.wait_for_function("!document.querySelector('.wire[data-id=w2]').classList.contains('live')")
        assert by_id(p)['w2']==off
        pos=push.bounding_box()
        p.mouse.move(pos['x']+pos['width']/2,pos['y']+pos['height']/2)
        p.mouse.down()
        p.wait_for_function("document.querySelector('.wire[data-id=w5]').classList.contains('live')")
        p.mouse.up()
        p.wait_for_function("!document.querySelector('.wire[data-id=w5]').classList.contains('live')")
    check_pe(p)
    p.evaluate('runBtn.click()')
    print('4 switch and 4 pushbutton cycles OK')

def inspect_device(b,w,h,name):
    p=setup(b,width=w,height=h)
    legacy=project()
    p.set_input_files('#controlFileInput',{'name':'old.json','mimeType':'application/json','buffer':json.dumps(legacy).encode()})
    p.wait_for_function("!!localStorage.getItem('simuplc_control_pro_v19_plc_routing')")
    assert colors(p)==[None]*10
    before=p.evaluate("Array.from(document.querySelectorAll('.wire'),n=>n.getAttribute('d'))")
    for i,color in enumerate(palette,1):choose(p,i,color)
    assert colors(p)==palette+[None]
    p.evaluate('fitTop.click()')
    p.mouse.click(w-50,h-80)
    after=p.evaluate("Array.from(document.querySelectorAll('.wire'),n=>n.getAttribute('d'))")
    assert sorted(before)==sorted(after)
    for t in ['light','graphite','deep']:
        theme(p,t)
        check_pe(p)
        assert colors(p)==palette+[None]
        assert len({x[1] for x in styles(p)})>=8
        if t!='light':assert by_id(p)['w4'][0]!='rgb(0, 0, 0)'
        if name=='pc':shot(p,t)
        elif t=='graphite':shot(p,name)
    setpref(p,'wireDesign','neutral')
    assert len({x[1] for x in styles(p) if x[0]!='w10'})==1
    check_pe(p)
    assert colors(p)==palette+[None]
    p.evaluate('runBtn.click()')
    p.wait_for_timeout(300)
    assert by_id(p)['w1'][1]!=by_id(p)['w2'][1]
    p.evaluate('runBtn.click()')
    setpref(p,'wireDesign','custom')
    old=saved(p)['camera']
    p.evaluate('zoomIn.click()')
    assert saved(p)['camera']['zoom']!=old['zoom']
    check_pe(p)
    p.mouse.move(w-42,h-86)
    p.mouse.down()
    p.mouse.move(w-80,h-134,steps=5)
    p.mouse.up()
    assert saved(p)['camera']['panX']!=old['panX']
    p.evaluate('fitTop.click()')
    assert colors(p)==palette+[None]
    if name=='pc':
        pos=p.locator('.device[data-id=e3]').bounding_box()
        x,y=pos['x']+pos['width']/2,pos['y']+pos['height']/2
        initial=saved(p)['elements'][2]['x']
        p.mouse.move(x,y)
        p.mouse.down()
        p.mouse.move(x+35,y+20,steps=5)
        p.mouse.up()
        assert saved(p)['elements'][2]['x']!=initial
        assert colors(p)==palette+[None]
        p.evaluate('SimuPLCControlEditor.undo();fitTop.click()')
        assert colors(p)==palette+[None]
        p.locator('.wire-hit[data-id=w2]').evaluate("n=>n.dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))")
        shot(p,'selector')
        p.evaluate('propClose.click();editorSettingsBtn.click()')
        shot(p,'preferencias')
        p.evaluate('editorSettingsDone.click()')
    switching(p,name=='pc')
    if name=='pc':verify_pdf(p,b)
    assert colors(p)==palette+[None]
    assert p.evaluate("JSON.parse(localStorage.getItem('simuplc_control_pro_v19_plc_routing')).wires.map(w=>w.wireColor||null)")==palette+[None]
    print(name,'legacy, edit, zoom, pan, settings, PE and persistence OK')
    p.close()

def tools_check(b,w,h,name):
    p=setup(b,False,w,h)
    theme(p,'deep')
    data=project()
    data['wires']=[]
    load(p,data)
    def select(c):
        p.click('#wirePaletteBtn')
        if c=='#dc1717':shot(p,'paleta-'+name)
        p.click('#wireChoices [data-color="'+c+'"]')
    def tap(i):
        pos=p.locator('.wire-hit').nth(i).evaluate('el=>{let pt=el.getPointAtLength(el.getTotalLength()/2).matrixTransform(el.getScreenCTM());return [pt.x,pt.y]}')
        p.mouse.click(*pos)
    red,blue='#dc1717','#1251ed'
    select(red)
    for i in [1,3,5,7,9,11,13,14]:
        p.locator('.device[data-id=e%d] .term'%i).first.click()
    assert colors(p)==[red,red,red,None],colors(p)
    select(blue)
    p.click('#wirePaletteBtn')
    p.click('#wireBrush')
    tap(0)
    tap(1)
    tap(3)
    assert colors(p)==[blue,blue,red,None],colors(p)
    p.evaluate('SimuPLCControlEditor.undo()')
    assert colors(p)==[blue,red,red,None],colors(p)
    p.evaluate('SimuPLCControlEditor.redo()')
    select('')
    if not p.evaluate("document.body.classList.contains('paint-wires')"):
        p.click('#wirePaletteBtn')
        p.click('#wireBrush')
    tap(1)
    p.keyboard.press('Escape')
    assert colors(p)==[blue,None,red,None],colors(p)
    setpref(p,'wireColorL1',red)
    setpref(p,'wireDesign','auto')
    assert p.locator('.wire.auto-tint').count()==1
    assert p.locator('.wire.auto-tint').evaluate("n=>getComputedStyle(n).getPropertyValue('--auto-edit').trim()")==red
    p.evaluate('runBtn.click()')
    p.wait_for_selector('.wire.live+.wire-halo',state='attached')
    halos=p.locator('.wire.live+.wire-halo')
    assert halos.count()==3
    assert halos.nth(0).evaluate('n=>getComputedStyle(n).stroke')!=halos.nth(1).evaluate('n=>getComputedStyle(n).stroke')
    for v in [20,90]:
        setpref(p,'wireIntensity',v)
        assert abs(float(halos.first.evaluate('n=>getComputedStyle(n).opacity'))-v/100)<.001
    setpref(p,'wireLight',False)
    assert not halos.first.evaluate('n=>getComputedStyle(n).display!=="none"')
    setpref(p,'wireLight',True)
    assert halos.first.evaluate('n=>getComputedStyle(n).display!=="none"')
    p.evaluate('runBtn.click()')
    assert p.locator('.wire-halo').count()==0
    for replacement in [project(),data,project(1)]:
        load(p,replacement)
        assert [row[0] for row in styles(p)]==[wire['id'] for wire in replacement['wires']]
        assert p.locator('.wire-hit').count()==len(replacement['wires'])
    print(name,'preset, brush, PE, undo/redo, Auto, halo OK')
    p.close()

if __name__=='__main__':
    import sys
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        if '--bench' in sys.argv:
            bench(b)
        else:
            old=setup(b,True)
            theme(old,'graphite')
            shot(old,'antes')
            data=project()
            for wire,c in zip(data['wires'],palette):wire['wireColor']=c
            load(old,data)
            theme(old,'deep')
            old.evaluate('runBtn.click()')
            old.locator('.device[data-id=e3]').click()
            old.wait_for_selector('.wire.live[data-id=w2]',state='attached')
            shot(old,'antes-simulacion')
            old.close()
            for dim in [(1366,768,'pc'),(390,844,'movil'),(820,1180,'tablet')]:
                tools_check(b,*dim)
                if '--tools' not in sys.argv:inspect_device(b,*dim)
        b.close()
    server.shutdown()
