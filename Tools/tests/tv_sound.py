"""With sound blocked on the TV, checks the phone plays every reaction and his voice for it."""
import time
from playwright.sync_api import sync_playwright
from common import serve
INIT='''const ch=new BroadcastChannel('g');window.GAME_POST=o=>{if(o.t!=='haptic')ch.postMessage(o)};ch.onmessage=e=>window.monsterFeeder&&monsterFeeder.receive(e.data);
const cn=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode&&!(this.context instanceof OfflineAudioContext)){const n=this.context.createAnalyser();n.fftSize=2048;window.__an=n;cn.call(this,n)}return cn.call(this,d,...a)};
window.__peak=ms=>new Promise(r=>{let p=0,t=performance.now();const b=new Float32Array(2048);(function f(){if(window.__an){__an.getFloatTimeDomainData(b);for(const v of b)p=Math.max(p,Math.abs(v))}performance.now()-t<ms?setTimeout(f,15):r(+p.toFixed(2))})()});'''
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(has_touch=True); errs=[]
    serve(c)
    def page(w,h,role=None):
        pg=c.new_page(); pg.set_viewport_size({'width':w,'height':h}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.add_init_script(INIT+("window.GAME_ROLE='tv';window.AudioContext=function(){throw new Error('no sound on the TV')};" if role else '')); pg.goto('http://x.test/game.html'); pg.wait_for_timeout(400); return pg
    st=lambda pg:pg.evaluate('monsterFeeder.state')
    for order in ('wake him, then connect the TV','connect the TV, then wake him'):
        ph=page(402,874)
        if order.startswith('wake'): ph.tap('#goFree'); ph.wait_for_timeout(1800)
        tv=page(1280,720,'tv'); ph.bring_to_front(); ph.wait_for_timeout(400)
        if order.startswith('connect'): ph.tap('#goFree')
        ph.wait_for_timeout(2000); print('==',order,'| roles',ph.evaluate('monsterFeeder.role'),tv.evaluate('monsterFeeder.role'),'| TV asleep',st(tv)['asleep'])
        silent=[]; kinds=ph.evaluate('monsterFeeder.kinds')
        for k in (kinds if order.startswith('wake') else ['beans','apple']):
            e=time.time()+9
            while time.time()<e and (st(tv)['act'] or st(tv)['queue']): ph.wait_for_timeout(40)
            tv.evaluate(f"monsterFeeder.feed('{k}')"); ph.wait_for_timeout(690)
            a=ph.evaluate('__peak(1300)'); t=0
            if max(a,t)<.05: silent.append(k)
        print('   silent reactions:',silent or 'none','| phone audio',st(ph)['sound']['ac'],'| TV audio',st(tv)['sound'].get('ac'))
        ph.evaluate("document.getElementById('home').onkeydown({key:'Enter'})"); ph.wait_for_timeout(300); ph.tap('#goOrder'); ph.wait_for_function('monsterFeeder.order.said.length>2'); print('   his voice from the phone while on TV',ph.evaluate('__peak(900)'),ph.evaluate('monsterFeeder.order.said'))
        # mute on the phone has to silence both
        ph.evaluate("document.getElementById('mute').click()"); ph.wait_for_timeout(1500); tv.evaluate("monsterFeeder.feed('beans')"); ph.wait_for_timeout(700); print('   muted peak',ph.evaluate('__peak(900)'))
        ph.close(); tv.close()
    print('errors',errs); b.close()
