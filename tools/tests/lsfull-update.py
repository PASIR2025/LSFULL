"""Exercise the 718129b -> working tree Service Worker update on an ephemeral origin."""
import hashlib
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OLD = 'lsfull-v25-5a89c57'
NEW = 'lsfull-storage-v1'
MANAGER = 'assets/js/core/unified-project-manager-v19.js'


class Handler(SimpleHTTPRequestHandler):
    previous = True

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if not path.startswith('/LSFULL/') or '..' in path:
            self.send_error(404)
            return
        name = path[8:] or 'index.html'
        if not (ROOT / name).is_file():
            self.send_error(404)
            return
        if self.previous:
            data = subprocess.check_output(['git', 'show', '718129b:' + name], cwd=ROOT)
        else:
            data = (ROOT / name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', self.guess_type(name))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


with sync_playwright() as pw:
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/LSFULL/'
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    ctx = browser.new_context()
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    page = ctx.new_page()
    ev = page.evaluate
    page.goto(base+'terms.html')
    ev("""async()=>{await navigator.serviceWorker.register('./service-worker.js');
        await navigator.serviceWorker.ready}""")
    page.wait_for_function('!!navigator.serviceWorker.controller')
    assert ev('async k=>!!await (await caches.open(k)).match("./'+MANAGER+'")', OLD)
    ev("""async()=>{
        localStorage.logicsoft_circuits_v1='[{"name":"Commercial"}]';
        sessionStorage.simuplc_current_project_id_v19='production';
        await (await caches.open('lsfull-other')).put('./opaque',new Response('foreign'));
    }""")
    print('Previous cache active', ev('caches.keys()'))
    Handler.previous = False
    # update() returns before installation completes. Wait for the new controller.
    ev("""async()=>{
        const changed=new Promise(resolve=>navigator.serviceWorker.addEventListener(
            'controllerchange',()=>resolve(true),{once:true}));
        await (await navigator.serviceWorker.ready).update();
        return Promise.race([changed,new Promise((_,reject)=>setTimeout(()=>reject(Error('update timeout')),45000))]);
    }""")
    page.wait_for_function("navigator.serviceWorker.controller.state==='activated'")
    keys=ev('caches.keys()')
    assert OLD not in keys and NEW in keys, keys
    for offline in [False,True]:
        ctx.set_offline(offline)
        page.goto(base, wait_until='domcontentloaded')
        page.wait_for_function('!!window.SimuPLCUnifiedProjects && !!window.SimuPLCHMI && !!window.LSFULLStorageReady')
        assert ev('SimuPLCUnifiedProjects.list().length===0 && !SimuPLCUnifiedProjects.getCurrentId()')
        assert ev("""async()=>{SimuPLCSaveChoice.open();const p=await SimuPLCSaveChoice.saveGlobal();
            const ok=!!p.simuplcProject.editors.hmi.elements.length;
            window.confirm=()=>true;SimuPLCUnifiedProjects.delete(p.id);return ok}""")
        for module in [MANAGER,'assets/js/core/lsfull-storage.js','index.html']:
            digest=ev("""async file=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',
                await (await fetch(file)).arrayBuffer())))""", module)
            assert bytes(digest)==hashlib.sha256((ROOT/module).read_bytes()).digest(), module
        print('Current modules OK, offline =',offline)
    ctx.set_offline(False)
    page.goto(base+'terms.html')
    assert ev("""async()=>JSON.parse(localStorage.logicsoft_circuits_v1)[0].name==='Commercial'
        && sessionStorage.simuplc_current_project_id_v19==='production'
        && await (await (await caches.open('lsfull-other')).match('./opaque')).text()==='foreign'""")
    print('Foreign data intact',ev('caches.keys()'))
    browser.close()
    server.shutdown()
