"""His voice, mute, every clip and every food's sound, under iPhone's rule that sound starts on finger lift."""
from playwright.sync_api import sync_playwright
from common import GAME,serve
INIT="\nconst ok=new Set(['touchend','pointerup','click','keydown']);window.__log=[];\nconst rs=AudioContext.prototype.resume;AudioContext.prototype.resume=function(){const t=window.event?.type;__log.push(t);window.__ac=this;return ok.has(t)?(this.__ok=1,rs.call(this)):Promise.reject(new Error('blocked on '+t))};\nconst C0=AudioContext;window.AudioContext=function(){const c=new C0();window.__ac=c;if(!ok.has(window.event?.type))c.suspend();return c};\nconst cn=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode){const n=this.context.createAnalyser();n.fftSize=2048;window.__an=n;cn.call(this,n)}return cn.call(this,d,...a)};\nwindow.__peak=ms=>new Promise(r=>{let p=0,t=performance.now();const b=new Float32Array(2048);(function f(){if(window.__an){__an.getFloatTimeDomainData(b);for(const v of b)p=Math.max(p,Math.abs(v))}performance.now()-t<ms?setTimeout(f,15):r(+p.toFixed(3))})()});\n"
with sync_playwright() as p:
    b=p.chromium.launch(); V=(GAME/'voice.json').read_text(); c=b.new_context(viewport={'width':402,'height':874},has_touch=True,is_mobile=True); c.add_init_script(INIT+';window.VOICE='+V)
    serve(c, voice=False)
    pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://x.test/game.html'); pg.wait_for_timeout(500)
    pk=lambda ms:pg.evaluate(f'__peak({ms})')
    pg.tap('#goOrder'); print('"Order up!" on the button',pk(700)); print('asking',pg.wait_for_function('monsterFeeder.order.order') and pk(1500),pg.evaluate('monsterFeeder.order.said'))
    pg.wait_for_timeout(1500); quiet=pk(500); pg.evaluate("monsterFeeder.receive({t:'say',ks:['want_banana']})"); print('line alone',pk(900),'(room before it:',quiet,')')
    pg.evaluate("for(const k of ['full','hat','n1','n2'])monsterFeeder.receive({t:'say',ks:[k]})"); pg.wait_for_timeout(1500); print('talking over himself: last line wins, then quiet',pk(400))
    pg.tap('#mute'); pg.evaluate("monsterFeeder.receive({t:'say',ks:['want_banana']})"); print('muted',pk(900)); pg.tap('#mute')
    bad=pg.evaluate("""async()=>{const a=new OfflineAudioContext(1,1,24000),o=[];for(const k in VOICE){try{const d=await a.decodeAudioData(Uint8Array.from(atob(VOICE[k]),c=>c.charCodeAt(0)).buffer);let m=0;for(const v of d.getChannelData(0))m=Math.max(m,Math.abs(v));if(d.duration<.25||d.duration>3||m<.2)o.push([k,d.duration,m])}catch(e){o.push([k,String(e)])}}return o}"""); print('clips that fail to load or are silent:',bad)
    pg.evaluate("document.getElementById('home').onkeydown({key:'Enter'})"); pg.wait_for_timeout(300); pg.tap('#goFree'); pg.wait_for_timeout(2200)
    sil=[]
    for k in pg.evaluate('monsterFeeder.kinds'):
        while pg.evaluate('monsterFeeder.state.act||monsterFeeder.state.queue'): pg.wait_for_timeout(40)
        pg.evaluate(f"monsterFeeder.feed('{k}')"); pg.wait_for_timeout(650); v=pk(1200); v<.05 and sil.append(k)
    print('free play: silent foods',sil,'of',len(pg.evaluate('monsterFeeder.kinds')),'| hat',pg.evaluate('monsterFeeder.state.hat'),errs); b.close()
