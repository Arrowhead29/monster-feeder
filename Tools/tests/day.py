"""Plays a whole Order Up day to The End and checks 400 dealt orders at every step. Takes about two minutes.

  python3 Tools/tests/day.py        one screen
  python3 Tools/tests/day.py tv     phone and TV
"""
import time,io,sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
from common import OUT,serve
INIT='''const ch=new BroadcastChannel('g');window.__h=[];window.GAME_POST=o=>{if(o.t==='haptic'){__h.push(o.k);return}ch.postMessage(o)};ch.onmessage=e=>window.monsterFeeder&&monsterFeeder.receive(e.data);'''
# a pretend child: right picks the wanted food, otherwise a wrong one. Looks only at the plates and the order.
PLAY='''(o,right)=>{const C={red:['apple','pepper','magnet'],orange:['carrot'],yellow:['banana','lemon','cheese','duck'],green:['broccoli','peas'],blue:['clock','beans'],purple:['grapes','flower'],pink:['donut','gum','jelly']},N={gum:'candy',jelly:'jello'};const S={round:['apple','donut','disco','clock'],long:['banana','carrot','pepper','rocket','peas','hotdog','corn']};const c=document.getElementById('game'),ok=(k,z)=>o.type==='color'?C[o.color].includes(k):o.type==='letter'?(N[k]||k)[0].toUpperCase()===o.letter:o.type==='size'?k===o.k&&Math.abs(z-o.z)<.01:o.type==='not'?k!==o.k:o.type==='shape'?S[o.shape].includes(k):k===o.k;const s=monsterFeeder.state.slots.find(s=>s.state==='tray'&&ok(s.k,s.z)===right);if(!s)return null;const e={bubbles:true,pointerId:7,clientX:s.x,clientY:s.y};c.dispatchEvent(new PointerEvent('pointerdown',e));c.dispatchEvent(new PointerEvent('pointerup',e));return s.k}'''
shots=[]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context()
    serve(c)
    def page(w,h,role=None,lone=False):
        pg=c.new_page(); pg.set_viewport_size({'width':w,'height':h}); pg.on('pageerror',lambda e:errs.append(str(e))); pg.add_init_script(('' if lone else INIT)+(f"window.GAME_ROLE='{role}';" if role else '')); pg.goto('http://x.test/game.html'); pg.wait_for_timeout(500); return pg
    snap=lambda pg,n:shots.append((n,Image.open(io.BytesIO(pg.screenshot())).convert('RGB')))
    O=lambda pg:pg.evaluate('monsterFeeder.order'); st=lambda pg:pg.evaluate('monsterFeeder.state')
    def until(pg,f,lim=20):
        e=time.time()+lim
        while time.time()<e:
            if f(): return True
            pg.wait_for_timeout(40)
        return False
    q=page(402,874,lone=True)
    q.evaluate("localStorage.clear();localStorage.setItem('monster-skill','7')"); q.reload(); q.wait_for_timeout(500); print('was at step 7, now starts at',O(q)['skill'])
    # ---- deal thousands of orders and check each has exactly one right kind of answer on the plates
    q.click('#goOrder'); q.wait_for_timeout(500)
    res=q.evaluate("""()=>{const N={gum:'candy',jelly:'jello'},L=k=>(N[k]||k)[0].toUpperCase(),S={round:['apple','donut','disco','clock'],long:['banana','carrot','pepper','rocket','peas','hotdog','corn']},bad=[],n={},letters=new Set;for(let lv=0;lv<monsterFeeder.steps;lv++)for(let i=0;i<400;i++){monsterFeeder.skill=lv;const o=monsterFeeder.deal();n[o.type]=(n[o.type]||0)+1;
      if(o.type!=='size'&&new Set(o.foods).size!==o.foods.length)bad.push(['dupe',o]);
      if(o.type==='size'){const z=o.sizes,lo=Math.min(...z),hi=Math.max(...z);if(o.foods.some(k=>k!==o.k)||z.length!==o.foods.length||new Set(z).size!==z.length||z.filter(v=>v===o.z).length!==1||![lo,hi].includes(o.z)||o.word!==(o.z===hi?z.length>2?'biggest':'big':z.length>2?'littlest':'little'))bad.push(o)}
      if(o.type==='not'&&o.foods.filter(k=>k===o.k).length!==1)bad.push(o);
      if(o.type==='shape'){const other=o.shape==='round'?'long':'round';if(o.foods.filter(k=>S[o.shape].includes(k)).length!==1||!S[o.shape].includes(o.k)||!o.foods.includes(o.k)||o.foods.some(k=>k!==o.k&&!S[other].includes(k)))bad.push(o)}
      if(o.type==='letter'){letters.add(o.letter);const A={clock:'A',duck:'R',pepper:'H',lemon:'S',gum:'G',hotdog:'DS',cupcake:'M',spaghetti:'NP'};if(o.foods.filter(k=>L(k)===o.letter).length!==1||o.foods.includes('cheese')||o.foods.includes('burger')||o.foods.some(k=>k!==o.k&&(A[k]||'').includes(o.letter)))bad.push(o)}
      if(o.type==='pattern'){const s=o.seq,P=[2,3].filter(p=>s.every((x,j)=>j<p||x===s[j-p])).filter(p=>s.length>p);if(P.length!==1||s[s.length-P[0]]!==o.k||!o.foods.includes(o.k)||s.some(x=>!o.foods.includes(x)))bad.push(o)}}
      return{n,letters:[...letters].sort().join(''),bad:bad.slice(0,4),count:bad.length}}"""); print(q.evaluate('monsterFeeder.steps')*400,'orders:',res)
    q.close(); 
    TW=len(sys.argv)>1
    ph=page(402,874) if TW else page(402,874,lone=True); ph.evaluate("localStorage.clear();localStorage.setItem('monster-level','15')"); ph.reload(); ph.wait_for_timeout(400)
    br=page(1920,1080,'tv') if TW else ph; ph.wait_for_timeout(500)
    ready=lambda:until(br,lambda:(lambda o,s:o['order'] and not o['order'].get('done') and s['act'] in(None,'ask'))(O(br),st(br)) or not O(br)['order'] and st(br)['asleep'],25)
    play=lambda right:ph.evaluate(f'([o,r])=>({PLAY})(o,r)',[O(br)['order'],right])
    t0=time.time(); ph.click('#goOrder'); ready(); print('opening lines',O(ph)['said']); seen=set(); log=[]; tag='tv ' if TW else ''; course=0
    while time.time()-t0<330:
        o=O(br)
        if o['course']>=2 and o['meal']>=5 or st(br)['asleep'] or st(br)['act'] in('party','bedtime'): break
        if not ready(): print('stuck',o,st(br)['act']); break
        o=O(br); od=o['order']
        if not od: break
        key=od['type']
        if o['course']!=course: course=o['course']; snap(br,f'{tag}course {course}')
        if key not in seen or len(log) in (12,):
            first=key not in seen; seen.add(key); ph.wait_for_timeout(4600 if key=='pattern' else 500); snap(br,tag+key)
            if TW and first: snap(ph,'phone '+key)
            if key in('letter','pattern','size','not','shape') and first:
                k=play(False); until(br,lambda:st(br)['act']=='nope',6); ph.wait_for_timeout(500); print(key,'wrong:',k,'->',O(ph)['said'][-2:]); ph.wait_for_timeout(1500)
        t1=time.time()
        while time.time()-t1<14 and not (O(br)['order'] or {'done':1}).get('done'): play(True); ph.wait_for_timeout(300)
        if key=='pattern' and 'solved' not in seen: seen.add('solved'); snap(br,tag+'pattern solved')
        log.append({'pattern':lambda:'p'+'-'.join(x[0] for x in od['seq'])+'>'+od['k'][0],'letter':lambda:'l'+od['letter'],'size':lambda:'z'+od['word'],'not':lambda:'!'+od['k'],'shape':lambda:'o'+od['shape']}.get(key,lambda:key[0]+str(od['n']))())
        until(br,lambda:(O(br)['order'] or {'paid':1}).get('paid'),12)
        ph.wait_for_timeout(700)
    print(len(log),'orders in',round(time.time()-t0),'s:',' '.join(log)); print('step now',O(br)['skill'],'hat',st(br)['hat'])
    for t,n in ((2.5,'party'),(6.9,'prize'),(7.9,'flying')): until(br,lambda:st(br)['act']=='party' and st(br)['t']>=t,20); snap(br,tag+n)
    until(br,lambda:st(br)['act']=='bedtime' and st(br)['t']>2.4,10); snap(br,tag+'bedtime'); until(br,lambda:st(br)['asleep'],8); ph.wait_for_timeout(700); snap(br,tag+'the end')
    if TW: snap(ph,'phone the end')
    print('last lines',O(ph)['said'],'| prizes',O(br)['prizes'],O(ph)['prizes'],'| whole game',round(time.time()-t0),'s','| menu',ph.evaluate("getComputedStyle(document.getElementById('menu')).display")); ph.wait_for_timeout(6800); snap(ph,'start again'); print('menu back',ph.evaluate("getComputedStyle(document.getElementById('menu')).display"),ph.evaluate("document.getElementById('title').textContent"))
    if not TW:
        ph.click('#goFree'); ph.wait_for_timeout(1800); snap(ph,'free again'); print('free sky',O(ph)['sky'])
        for w,h in ((951,669),(466,678)):
            q=page(w,h,lone=True); q.evaluate("localStorage.setItem('monster-prizes',6);localStorage.setItem('monster-level',14)"); q.reload(); q.wait_for_timeout(400); snap(q,f'shelf {w}'); q.click('#goOrder'); q.wait_for_timeout(2800)
            for lv,n in ((10,'pattern'),(11,'letter'),(9,'count'),(19,'size'),(20,'not'),(21,'shape')):
                for _ in range(80):
                    q.evaluate(f'monsterFeeder.skill={lv}'); o=q.evaluate('monsterFeeder.deal()')
                    if o['type']==n and (n!='count' or o['n']==5) and (n!='pattern' or len(o['seq'])==5) and (n not in('size','not','shape') or len(o['foods'])>2): break
                q.wait_for_timeout(4700 if n=='pattern' else 700); snap(q,f'{n} {w}')
            q.close()
    print('errors',errs); b.close()
W=Image.new('RGB',(1680,2600),'white'); d=ImageDraw.Draw(W); x=y=0
for n,im in shots:
    im.thumbnail((420,360))
    if x+im.width>1680: x=0; y+=376
    d.text((x,y),n,fill='black'); W.paste(im,(x,y+12)); x+=im.width+6
W.crop((0,0,1680,min(2600,y+380))).save(OUT/('day_tv.png' if TW else 'day.png')); print('pictures in',OUT)
