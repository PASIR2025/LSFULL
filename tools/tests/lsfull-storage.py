"""Isolation regression. Uses only temporary Chromium profiles and synthetic data."""
import hashlib
import json
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
rows = [line.split('\t') for line in (ROOT/'docs/lsfull-storage.tsv').read_text().splitlines()[1:]]
foreign = {old.removeprefix('lsfull_'): 'PRODUCTION-' + old for kind,old,new in rows
           if kind in ('localStorage','sessionStorage')}
foreign.update(logicsoft_circuits_v1='[{"id":"commercial","name":"Commercial"}]',
               logicsoft_full_v1='1', lsfull_other_app='foreign')
allowed = [new for kind,old,new in rows if kind in ('localStorage','sessionStorage')]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def translate_path(self,path):
        if not path.startswith('/LSFULL/') or '..' in path:
            return str(ROOT/'terms.html')
        return super().translate_path(path[7:])

def fixture(editor):
    return json.loads((ROOT/f'docs/generated-tests/{editor}_pid_pwm_state.json').read_text())

seed = """async data=>{
  for(const s of [localStorage,sessionStorage])for(const [k,v] of Object.entries(data))s.setItem(k,v);
  for(const key of ['commercial','lsfull-unrelated','lsfull-v25-5a89c57']){
    const c=await caches.open(key);await c.put('/marker',new Response('untouched'));
  }
  await new Promise((ok,fail)=>{
    let r=indexedDB.open('simuplc_backup_handle_v1',1);
    r.onupgradeneeded=()=>r.result.createObjectStore('settings').put('commercial','linked');
    r.onerror=fail;r.onsuccess=()=>{r.result.close();ok()};
  });
}"""
monitor = """allowed=>{
  window.rawStores=[localStorage,sessionStorage];
  window.violations=[];
  for(const method of ['getItem','setItem','removeItem','clear']){
    const original=Storage.prototype[method];
    Storage.prototype[method]=function(k,...args){
      if(!allowed.includes(k)) violations.push([method,k]);
      return original.call(this,k,...args)
    }
  }
  for(const method of ['open','deleteDatabase']){
    const original=indexedDB[method].bind(indexedDB);
    indexedDB[method]=(name,...args)=>{
      if(name!=='lsfull:simuplc_backup_handle_v1')violations.push([method,name]);
      return original(name,...args);
    }
  }
  window.calls=0;
  window.PaymentRequest=window.getDigitalGoodsService=function(){calls++;throw Error('billing')};
}"""
def verify(page, session=True):
    for frame in page.frames:
        if frame.url.startswith(url):
            assert frame.evaluate('LSFULLStorageReady && !violations.length && !calls'), frame.evaluate('violations')
    assert page.evaluate("""([data,session])=>{
      return rawStores.slice(0,session?2:1).every(s=>Object.entries(data).every(([k,v])=>s[k]===v))
    }""",[foreign,session])
    assert not blocked, blocked

def launch(directory=None, width=1440, height=900):
    ctx = browser.chromium.launch_persistent_context(directory or profile,executable_path='/usr/bin/chromium',
        headless=True,args=['--no-sandbox'],viewport={'width':width,'height':height},is_mobile=width<1000,has_touch=width<1000)
    def route(r):
        if r.request.url.startswith(origin+'/'):
            r.continue_()
        else:
            blocked.append(r.request.url)
            r.abort()
    ctx.route('**/*',route)
    ctx.on('request',lambda r: blocked.append(r.url) if r.url.startswith(('http:','https:'))
           and not r.url.startswith(origin+'/') else None)
    page=ctx.pages[0]
    page.set_default_timeout(15000)
    return ctx,page

def boot(page):
    page.context.add_init_script('('+monitor+')('+json.dumps(allowed)+')')
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_function('!!window.SimuPLCUnifiedProjects && !!window.SimuPLCRecovery')
    page.wait_for_timeout(2200)
    page.evaluate('navigator.serviceWorker.ready.then(()=>true)')

summary="""p=>[p.fbd.nodes.length,p.fbd.connections.length,p.ladder.rungs[0].elements.length,
 p.ladder.proWires.length,p.control.elements.length,p.hmi.elements.length,p.fbd.nodes[0].x]"""

def open_saved(page, project_id):
    if not page.evaluate('id=>SimuPLCUnifiedProjects.open(id)',project_id):
        page.locator('[data-open-discard]').evaluate("button=>button.click()")
    page.wait_for_function("id=>SimuPLCUnifiedProjects.getCurrentId()===id",arg=project_id)
    page.wait_for_timeout(350)

def assert_hmi(page, expected):
    actual=page.evaluate('SimuPLCHMI.getProject()')
    for x,y in zip(expected['elements'],actual['elements']):
        assert x==y, [(k,x.get(k),y.get(k)) for k in set(x)|set(y) if x.get(k)!=y.get(k)]
    assert expected==actual, [k for k in expected if expected[k]!=actual.get(k)]
    return hashlib.sha256(json.dumps(actual,sort_keys=True).encode()).hexdigest()

def import_file(page, data):
    with page.expect_file_chooser() as fc:
        page.evaluate("document.getElementById('btnImportUnified').click()")
    fc.value.set_files({'name':'Four.json','mimeType':'application/json','buffer':data})
    page.wait_for_function('serializeFBD().nodes.length===4 && SimuPLCHMI.getProject().elements.length===11')

with tempfile.TemporaryDirectory() as profile, sync_playwright() as browser:
    server=ThreadingHTTPServer(('127.0.0.1',0),lambda *a,**kw:Handler(*a,directory=str(ROOT),**kw))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_port}'
    url=origin+'/LSFULL/'
    blocked=[]
    ctx,page=launch()
    page.goto(origin+'/seed')
    page.evaluate(seed,foreign)
    boot(page)
    ev=page.evaluate
    print('Seeded', len(foreign), 'commercial keys per store')
    # Force reads of every logical key, including dormant compatibility paths.
    assert ev('''rows=>rows.every(([kind,key,name])=>{
      if(!['localStorage','sessionStorage'].includes(kind))return true;
      const value=window[kind].getItem(key);
      return !value?.includes("PRODUCTION-")&&!value?.includes("Commercial")
    })''',rows)
    assert ev('''()=>localStorage.getItem('lsfull_logicsoft_full_v1')!=='1'
        && !localStorage.getItem('lsfull_logicsoft_license_info_v1')''')
    verify(page)
    assert ev('SimuPLCUnifiedProjects.list().length===0 && !SimuPLCUnifiedProjects.getCurrentId()')
    assert ev("""async()=>{await validarCodigoDesdeSheet('TEST');await simuplcBuyWithGooglePlay('simuplc_pro_monthly');
      await simuplcRestoreGooglePlayPurchase();const d=await simuplcBillingDiagnostics();
      return !d.billingAvailable&&!d.backendConfigured&&!calls}""")
    ev("""async ([f,l])=>{
      document.getElementById('modeFBDBtn').click();await deserializeFBD(f);
      await SimuPLCSeparateEditors.loadLadderState(l);
      await SimuPLCControlHost.setProject({type:'simuplc-control-v1',version:30,
        elements:[{id:'e1',type:'line_l',x:200,y:100},{id:'e2',type:'pb_no',x:180,y:240},
          {id:'e3',type:'pe_independent',x:400,y:100},{id:'e4',type:'physical_earth',x:393,y:340}],
        wires:[{id:'w1',a:{e:'e1',t:'1'},b:{e:'e2',t:'3'},wireColor:'#8437da'},
          {id:'w2',a:{e:'e3',t:'PE'},b:{e:'e4',t:'PE'}}]});
      SimuPLCHMI.applyTankTemplate();
      const panel=SimuPLCHMI.getProject();
      Object.assign(panel.elements[1],{x:333,y:217,tag:'Q4',label:'Bomba prueba'});
      SimuPLCHMI.loadProject(panel);
      document.dispatchEvent(new Event('change'));
    }""",[fixture('fbd'),fixture('ladder')])
    page.wait_for_timeout(2500)
    ev("SimuPLCSaveChoice.open()")
    page.fill('#simuplcSaveChoiceName','Isolation')
    original=ev('SimuPLCHMI.getProject()')
    page.click('#simuplcSaveGlobal')
    page.wait_for_function("SimuPLCUnifiedProjects.list().length===1")
    item=ev("JSON.parse(localStorage.getItem('logicsoft_circuits_v1'))[0]")
    assert item['simuplcProject']['editors']['hmi']==original
    print('saved HMI',assert_hmi(page,original))
    def check(p,x):
        actual=ev(summary,p['editors'])
        print('combined',actual)
        assert actual==[4,3,4,3,4,11,x]
        wires=p['editors']['control']['wires']
        assert wires[0]['wireColor']=='#8437da' and wires[1]['a']['t']==wires[1]['b']['t']=='PE'
    check(item['simuplcProject'],40)
    check(ev("SimuPLCHMIProject.makeComplete('Test')"),40)
    ev("""()=>{nodes[0].el.style.left='177px';document.body.dispatchEvent(new Event('change',{bubbles:true}))}""")
    page.wait_for_function("""()=>{let a=JSON.parse(localStorage.getItem('simuplc_autosave_project_v1'));
      return a?.project?.editors?.fbd?.nodes?.[0]?.x===177}""")
    ev("SimuPLCSaveChoice.open()")
    edited=ev('SimuPLCSaveChoice.saveGlobal()')
    assert edited['id']==item['id']
    check(edited['simuplcProject'],177)
    assert edited['simuplcProject']['editors']['hmi']==original
    print('autosave',ev("JSON.parse(localStorage.getItem('simuplc_autosave_project_v1')).reason"))
    verify(page)
    ev("window.prompt=()=> 'Four editors'")
    with page.expect_download() as download:
        ev("document.getElementById('btnExportUnified').click()")
    data=download.value.path().read_bytes()
    exported=json.loads(data)
    check(exported,177)
    assert exported['editors']['hmi']==original
    assert b'lsfull:' not in data
    assert ev("SimuPLCHMIProject.saveCompleteToMisCircuitos()")
    check(ev("JSON.parse(localStorage.getItem('simuplc_last_complete_project_v4'))"),177)
    auto=ev("JSON.parse(localStorage.getItem('simuplc_autosave_project_v1')).project")
    ev('clearAll()')
    assert ev('p=>SimuPLCRecovery.restoreProject(p)',auto)
    assert ev('serializeFBD().nodes[0].x')==177
    print('recovery OK')
    ev("clearAll();SimuPLCHMI.newProject()")
    import_file(page,data)
    assert_hmi(page,original)
    check(ev("SimuPLCHMIProject.makeComplete('Import')"),177)
    verify(page)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(2800)
    verify(page)
    # Check storage notifications from a different document on the same origin.
    ev("window.prefsSeen=[];addEventListener('lsfull:storage',e=>prefsSeen.push(e.detail.key))")
    other=ctx.new_page()
    other.goto(origin+'/foreign')
    other.evaluate("rawStores[0]['unrelated-event']='another-app'")
    page.wait_for_timeout(150)
    assert not ev("prefsSeen.includes('unrelated-event')")
    other.evaluate("delete rawStores[0]['unrelated-event']")
    other.goto(url+'cajetin_pro.html',wait_until='domcontentloaded')
    other.evaluate("localStorage.setItem('simuplc_control_editor_preferences_v1','{}')")
    page.wait_for_function("prefsSeen.includes('simuplc_control_editor_preferences_v1')")
    assert ev("localStorage.getItem('simuplc_control_editor_preferences_v1')==='{}'")
    verify(other,False)
    other.close()
    assert ev("(()=>{sessionStorage.clear();return !sessionStorage.length})()")
    verify(page)
    print('reload',ev('SimuPLCUnifiedProjects.list().map(p=>p.name)'))
    assert ev("SimuPLCUnifiedProjects.list().length===2")
    ctx.close()
    ctx,page=launch()
    ev=page.evaluate
    boot(page)
    verify(page,False)
    assert ev("localStorage.getItem('simuplc_control_editor_preferences_v1')==='{}'")
    assert ev("SimuPLCUnifiedProjects.list().length===2")
    ev("SimuPLCHMI.newProject();SimuPLCUnifiedProjects.clearCurrent()")
    open_saved(page,item['id'])
    print('manager restart',assert_hmi(page,original))
    check(ev("SimuPLCHMIProject.makeComplete('Manager')"),177)
    combined=ev("JSON.parse(localStorage.getItem('simuplc_last_complete_project_v4'))")
    assert ev('p=>SimuPLCHMIProject.loadComplete(p)',combined)
    check(ev("SimuPLCHMIProject.makeComplete('Restart')"),177)
    print('restart OK')
    ev("SimuPLCUnifiedProjects.clearCurrent();SimuPLCHMI.applyMotorTemplate();SimuPLCSaveChoice.open()")
    # Normalize template defaults through the existing editor before comparing full snapshots.
    ev("SimuPLCHMI.loadProject(SimuPLCHMI.getProject())")
    second=ev("SimuPLCHMI.getProject()")
    assert second['elements']!=original['elements']
    ev("document.getElementById('simuplcSaveChoiceName').value='Second'")
    other_item=ev('SimuPLCSaveChoice.saveGlobal()')
    assert other_item['id']!=item['id']
    for target,expected in [(item,original),(other_item,second),(item,original)]:
        open_saved(page,target['id'])
        assert_hmi(page,expected)
    print('A/B/A OK')
    for case in ['missing',None,{},[],{'elements':[]}]:
        legacy=json.loads(data)
        if case=='missing':
            del legacy['editors']['hmi']
        else:
            legacy['editors']['hmi']=case
        ev('p=>SimuPLCHMIProject.loadComplete(p)',legacy)
        assert ev('SimuPLCHMI.getProject().elements.length===0 && serializeFBD().nodes.length===4')
        ev('''([base,p])=>{
            SimuPLCHMI.loadProject(base.simuplcProject.editors.hmi);
            base.id='legacy';base.simuplcProject.editors=p.editors;
            const k='logicsoft_circuits_v1',rows=JSON.parse(localStorage.getItem(k)).filter(i=>i.id!=='legacy');
            localStorage.setItem(k,JSON.stringify([...rows,base]));
            SimuPLCUnifiedProjects.clearCurrent()
        }''',[item,legacy])
        open_saved(page,'legacy')
        assert ev('SimuPLCHMI.getProject().elements.length===0 && serializeFBD().nodes.length===4')
    print('legacy import and manager OK')
    ev("""()=>{window.confirm=()=>true;for(const p of SimuPLCUnifiedProjects.list())SimuPLCUnifiedProjects.delete(p.id)}""")
    assert ev("SimuPLCUnifiedProjects.list().length===0")
    assert ev("""()=>{SimuPLCRecovery.clearRecovery();return !localStorage.getItem('simuplc_autosave_project_v1')
      &&!localStorage.getItem('simuplc_recovery_state_v1')}""")
    assert ev("""async()=>{const keys=await caches.keys();return keys.includes('lsfull-storage-v1')
      && !keys.includes('lsfull-v25-5a89c57') && (await Promise.all(['commercial','lsfull-unrelated'].map(
      async k=>(await(await caches.open(k)).match('/marker')).text()))).every(x=>x==='untouched')}""")
    print('cache OK',ev("indexedDB.databases()"))
    assert ev("""async()=> (await indexedDB.databases()).some(x=>x.name==='lsfull:simuplc_backup_handle_v1')""")
    assert ev("""()=>{localStorage.clear();sessionStorage.clear();return !localStorage.length&&!sessionStorage.length}""")
    verify(page,False)
    page.goto(origin+'/check')
    assert page.evaluate("""()=>new Promise(ok=>{let r=indexedDB.open('simuplc_backup_handle_v1');
        r.onsuccess=()=>{let q=r.result.transaction('settings').objectStore('settings').get('linked');
        q.onsuccess=()=>ok(q.result==='commercial')}})""")
    print('delete, clear, production markers and billing OK')
    ctx.close()
    for w,h in [(1440,900),(390,844),(820,1180)]:
        with tempfile.TemporaryDirectory() as clean:
            ctx,page=launch(clean,w,h)
            ev=page.evaluate
            page.goto(origin+'/clean')
            assert ev('!localStorage.length && !sessionStorage.length')
            boot(page)
            assert ev('!SimuPLCUnifiedProjects.list().length')
            import_file(page,data)
            check(ev("SimuPLCHMIProject.makeComplete('Clean')"),177)
            print('clean',w,h,assert_hmi(page,original))
            ev("SimuPLCUnifiedProjects.clearCurrent();SimuPLCSaveChoice.open()")
            stored=ev('SimuPLCSaveChoice.saveGlobal()')
            assert stored['simuplcProject']['editors']['hmi']==original
            ev('SimuPLCHMI.newProject();SimuPLCUnifiedProjects.clearCurrent()')
            open_saved(page,stored['id'])
            assert_hmi(page,original)
            assert ev('!violations.length && !calls')
            ctx.close()
    # A missing bootstrap must not expose native storage to cached app scripts.
    isolated = browser.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    test = isolated.new_page(service_workers='block')
    test.route('**/*',lambda r: r.abort() if r.request.url.endswith('lsfull-storage.js')
               or not r.request.url.startswith(origin+'/') else r.continue_())
    test.goto(origin+'/seed')
    test.evaluate(seed,foreign)
    test.add_init_script('('+monitor+')('+json.dumps(allowed)+')')
    for entry in ['', 'control.html', 'ladder_mobile_compact.html', 'cajetin_pro.html']:
        test.goto(url+entry,wait_until='domcontentloaded')
        assert test.evaluate('!window.localStorage && !window.sessionStorage && !window.indexedDB && !violations.length')
    isolated.close()
    print('missing bootstrap blocked on all four pages')
    server.shutdown()
    assert not blocked, blocked
