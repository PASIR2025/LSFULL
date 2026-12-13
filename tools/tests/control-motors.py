"""Control motor presentation and direct start, isolated browser profiles."""
import runpy,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
suite=runpy.run_path(str(Path(__file__).with_name('control-conductors.py')))
url='https://pasir2025.github.io/LSFULL/' if '--live' in sys.argv else suite['url']
def motors():
    data=suite['project']()
    data['elements']=[dict(id='s',type='supply_3ppe',x=400,y=200,tag='L',rotation=0)]
    data['wires']=[]
    for i,t in enumerate(['UVW','VUW']):
        data['elements'].append(dict(id=str(i),type='motor_3p_3wire',x=350+310*i,y=570,tag='M'+str(i+1),rotation=0))
        for j,pin in enumerate(t):
            data['wires'].append(dict(id=str(i)+pin,a=dict(e='s',t='L'+str(j+1)),b=dict(e=str(i),t=pin)))
    return data
def star_delta():
    data=motors()
    for e in data['elements'][1:]:
        e['type']='motor_3p_6wire'
    for wire in data['wires']:
        wire['b']['t']+='1'
    for i,pairs in enumerate([['U2 V2','V2 W2'],['U1 W2','V1 U2','W1 V2']]):
        for pair in pairs:
            a,b=pair.split()
            data['wires'].append(dict(id=str(i)+a+b,a=dict(e=str(i),t=a),b=dict(e=str(i),t=b)))
    return data

def check(b,width):
    p=b.new_page(viewport=dict(width=width,height=850),has_touch=width<1000,is_mobile=width<1000,service_workers='block')
    p.context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url+'control.html')
    ev=p.evaluate
    assert ev('motorAnimation.value')=='balanced'
    for key in ['fast','slow','balanced']:
        suite['setpref'](p,'motorAnimation',key)
        assert ev('__simuplcEditorPrefs.motorAnimation')==key
        if key=='slow':
            p.reload()
            assert ev('motorAnimation.value')=='slow'
    suite['load'](p,motors())
    ev('runBtn.click()')
    p.wait_for_timeout(1250)
    print(width,ev("[...document.querySelectorAll('.motor-device')].map(n=>[n.className,n.querySelector('.motor-rotor').style.transform])"),errors)
    assert p.locator('.motor-running.motor-left .motor-direction:visible').count()==1
    assert p.locator('.motor-running.motor-right .motor-direction:visible').count()==1
    r=p.locator('.motor-rotor').first
    a=r.get_attribute('style')
    p.wait_for_timeout(110)
    assert a!=r.get_attribute('style')
    ev('runBtn.click()')
    assert not p.locator('.motor-direction:visible').count()
    assert not errors
    single=motors()
    single['elements']=[dict(id=str(i),type=t,x=400+i*180,y=300 if i<2 else 650,tag='M' if i==2 else 'LN'[i],rotation=0) for i,t in enumerate(['line_l','neutral_n','motor_1p_2wire'])]
    single['wires']=[dict(id=str(i),a=dict(e=str(i),t='1'),b=dict(e='2',t='U'+str(i+1))) for i in range(2)]
    suite['load'](p,single)
    ev('runBtn.click()')
    p.wait_for_selector('.motor-running .motor-direction',timeout=3500)
    assert not errors
    print(width,'single phase OK')
    ev('runBtn.click()')
    suite['load'](p,star_delta())
    ev('runBtn.click()')
    p.wait_for_timeout(900)
    for mode in ['star','delta']:
        assert p.locator(f'.motor-connection-symbol[data-mode={mode}]:visible').count()==1,ev("SimuPLCControlEditor.getState().elements.map(e=>[e.motorConnection,e.motorRunning])")
    assert p.locator('.inner-arc:visible').count()==2
    if width==1366:
        for theme in ['light','deep']:
            suite['theme'](p,theme)
            p.wait_for_timeout(300)
            for i in range(2):
                p.locator('.motor-device').nth(i).screenshot(path=f'/tmp/{theme}{i}.png')
    for key,sel in [('motorDirectionVisible','.motor-direction'),('motorConnectionVisible','.motor-connection-symbol')]:
        suite['setpref'](p,key,False)
        assert not p.locator(sel+':visible').count()
        suite['setpref'](p,key,True)
        assert p.locator(sel+':visible').count()==2
    assert not errors
    print(width,'star, delta and preferences OK')
    p.close()
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width in [1366,390,820]:check(b,width)
        b.close()
    suite['server'].shutdown()
