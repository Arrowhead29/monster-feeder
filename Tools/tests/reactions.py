"""Pictures of every reaction at its key moments. Name foods to do only those.

  python3 Tools/tests/reactions.py [pepper rocket ...]
"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
from common import GAME,OUT
only=sys.argv[1:]
T={'rocket':[.7,1.3,3.2],'gum':[.7,1.35,1.8],'disco':[1,2.2],'pepper':[.6,1.6,2.4],'egg':[.7,1.9,2.6],'cheese':[.9,1.5],'magnet':[1.1,1.9],'flower':[1.0,1.5],'peas':[1.2,2.3],'banana':[.6,1.2],'sock':[.5,1.4],'duck':[.3,1.2],'milk':[.6,1.2],'burger':[.75,1.3,2.15,3.2],'hotdog':[.25,1.2],'corn':[.6,1.25,1.95],'cupcake':[1,1.8,2.15],'spaghetti':[.6,1.4,2.3]}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':402,'height':700}); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.goto((GAME/'game.html').as_uri()); pg.wait_for_timeout(300); pg.click('#goFree'); pg.wait_for_timeout(2600)
    kinds=only or pg.evaluate('monsterFeeder.kinds'); shots=[]
    for k in kinds:
        if pg.evaluate('monsterFeeder.state.asleep'): pg.click('#goFree'); pg.wait_for_timeout(2600)
        pg.wait_for_function('!monsterFeeder.state.act',timeout=20000)
        pg.evaluate(f"monsterFeeder.jump('{k}')"); 
        for t in T.get(k,[.45,1.1]):
            for _ in range(400):
                st=pg.evaluate('(()=>{const s=monsterFeeder.state;return [s.act,s.t]})()')
                if st[0]!=k or st[1]>=t: break
                pg.wait_for_timeout(15)
            f=OUT/f'{k}_{t}.png'; pg.screenshot(path=f); shots.append((k,t,f))
        pg.wait_for_function('!monsterFeeder.state.act',timeout=20000); pg.wait_for_timeout(250)
    print('errors',e); b.close()
w,h=201,350; cols=9; rows=-(-len(shots)//cols); o=Image.new('RGB',(cols*w,rows*h)); d=ImageDraw.Draw(o)
for i,(k,t,f) in enumerate(shots):
    o.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h)); d.text((i%cols*w+4,i//cols*h+h-12),f'{k} {t}',fill='black')
o.save(OUT/'reactions.png'); print('pictures in',OUT)
