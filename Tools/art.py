"""Looks at the game's art up close, or redraws the app icon from it.

  python3 Tools/art.py sheets /tmp/art     writes /tmp/art_monster.png, _foods.png, _hats.png and _prizes.png
  python3 Tools/art.py icon                writes both app icons

Needs playwright (with Chromium) and Pillow. The drawing code is the game's own, so nothing can drift.
"""
import base64, io, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
GAME = ROOT / 'MonsterFeeder/Game/game.html'
ICONS = ROOT / 'MonsterFeeder/Assets.xcassets/AppIcon.appiconset'

# Lets a page outside the game call its drawing code. Only ever added to a temporary copy.
HOOK = """
window.ART={food(cv,k,s){g=cv.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.translate(cv.width/2,cv.height/2);g.scale(s,s);FOOD[k]();g=cx},hat(cv,i,s){g=cv.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.translate(cv.width/2,cv.height*.8);g.scale(s,s);HATS[i](.3);g=cx},prize(cv,i,s){g=cv.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.translate(cv.width/2,cv.height*.88);g.scale(s,s);PRIZES[i]();g=cx},kinds:KINDS,hats:HATS.length,prizes:PRIZES.length,
 mon(cv,s,pose,mm){const keep=[g,ms,ground,MX,P,{...m}];g=cv.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);ms=s;MX=cv.width/2;ground=cv.height-26*s;Object.assign(m,{y:0,sq:0,slump:0,lx:0,ly:0,mouth:0,full:.2,blink:2,ta:0,hat:0,poke:0,asleep:false},mm);P={...NOPOSE,...pose};const a=ARMS[P.arms];m.hands=[[-a[0],a[1]],[a[0],a[1]]];if(P.tint){m.tint=P.tint;m.ta=P.ta}else m.ta=0;monster();[g,ms,ground,MX,P]=keep;Object.assign(m,keep[5])}};
"""

# a pose, and what to set on him
MON=[[{'mood':'happy'},{}],[{'mood':'joy','arms':'up'},{}],[{'mood':'happy','mouth':.6},{'mouth':.6,'lx':.6,'ly':.6}],[{'mood':'happy','mouth':1,'arms':'out'},{'mouth':1}],[{'mood':'wow','arms':'mouth'},{}],[{'mood':'proud','arms':'flex','tint':'#3fae4a','ta':.8},{}],
       [{'mood':'yuck','arms':'belly','tint':'#8fb52c','ta':.6},{}],[{'mood':'squeeze','arms':'belly','tint':'#4aa8ff','ta':.7},{}],[{'mood':'pucker','arms':'mouth'},{}],[{'mood':'dazed','arms':'head','bump':1,'stars':1},{}],[{'mood':'sleep'},{'slump':1,'asleep':True}],[{'mood':'flat','arms':'out'},{'hat':2}]]

SHEET = '''([what,list,s,w,h,cols])=>{document.body.innerHTML='';document.documentElement.style.overflow='auto';const d=document.createElement('div');d.id='sheet';d.style.cssText=`display:grid;grid-template-columns:repeat(${cols},${w}px);gap:6px;padding:6px;background:${what==='mon'?'#3fb3b0':'#fff'};position:absolute;left:0;top:0`;document.body.append(d);
for(const it of list){const c=document.createElement('canvas');c.width=w;c.height=h;c.style.cssText='position:static;width:'+w+'px;height:'+h+'px';d.append(c);if(what==='mon')ART.mon(c,s,it[0],it[1]);else ART[what](c,it,s)}}'''

ICON = '''([a,b])=>{const c=document.createElement('canvas');c.width=1024;c.height=1300;ART.mon(c,2.75,{mood:'happy',arms:'down'},{mouth:.72,ly:.05,full:0});
const o=document.createElement('canvas');o.width=o.height=1024;const x=o.getContext('2d'),q=x.createRadialGradient(512,430,60,512,520,760);q.addColorStop(0,a);q.addColorStop(1,b);x.fillStyle=q;x.fillRect(0,0,1024,1024);x.drawImage(c,0,-90);return o.toDataURL('image/png')}'''


def main(job, out=None):
    html = GAME.read_text()
    at = html.index('let last=0;\nfunction loop(t)')
    page_file = pathlib.Path(tempfile.mkdtemp()) / 'art.html'
    page_file.write_text(html[:at] + HOOK + html[at:])
    with sync_playwright() as p:
        browser = p.chromium.launch()

        def page(width=1200):
            pg = browser.new_page(viewport={'width': width, 'height': 900})
            pg.goto(page_file.as_uri())
            pg.wait_for_timeout(300)
            return pg

        if job == 'icon':
            for name, colors in (('AppIcon.png', ['#8fe8de', '#2b9a9d']), ('AppIcon-Dark.png', ['#2a6c78', '#0c2630'])):
                data = page().evaluate(ICON, colors).split(',')[1]
                Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB').save(ICONS / name)
        else:
            for name, what, items, s, w, h, cols in (
                    ('monster', 'mon', MON, .92, 420, 450, 4),
                    ('foods', 'food', 'ART.kinds', 1.8, 240, 240, 7),
                    ('hats', 'hat', '[...Array(ART.hats-1)].map((_,i)=>i+1)', 1.6, 310, 260, 6),
                    ('prizes', 'prize', '[...Array(ART.prizes).keys()]', 3, 220, 240, 8)):
                pg = page(cols * (w + 6) + 8)
                items = pg.evaluate(items) if isinstance(items, str) else items
                pg.evaluate(SHEET, [what, items, s, w, h, cols])
                pg.locator('#sheet').screenshot(path=f'{out}_{name}.png')
        browser.close()


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in ('icon', 'sheets') or (sys.argv[1] == 'sheets' and len(sys.argv) < 3):
        sys.exit(__doc__)
    main(*sys.argv[1:3])
