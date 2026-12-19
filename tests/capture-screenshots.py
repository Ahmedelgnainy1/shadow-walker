"""Capture documentation screenshots into docs/images (uses the live game API)."""
import os
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'images')
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
HERE=os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); pg=b.new_page(viewport={'width':1280,'height':720})
    pg.goto('http://localhost:8080/'); pg.wait_for_timeout(2500)
    pg.screenshot(path=f'{OUT}/menu.png')
    pg.click('#btn-start'); pg.wait_for_timeout(2700)
    pg.add_script_tag(path=os.path.join(HERE,'test-helpers.js'))
    shot=lambda n, wait=1500: (pg.wait_for_timeout(wait), pg.screenshot(path=f'{OUT}/{n}.png'))
    # Room 1: lamp placed behind pillar, shadow too long, then on the mark.
    pg.evaluate("""async () => { const g=T.g(), l=g.lamp1; const px=1.8,pz=-8,mx=3.4,mz=-14,d=Math.hypot(px-mx,pz-mz),ux=(px-mx)/d,uz=(pz-mz)/d;
      l.held=false; l.setTarget({x:px+ux*4,z:pz+uz*4,h:2.4}); l.aimAt({x:mx,y:0,z:mz}); l.snap(); g.player.teleport(-1.2,-2.6); T.face(2.6,0.3,-12); await T.frames(4); }""")
    shot('room1_too_long')
    pg.evaluate("""async () => { const g=T.g(), l=g.lamp1; l.setTarget({h:3.9}); l.aimAt({x:3.4,y:0,z:-14}); l.snap(); await T.waitFor(()=>g.rooms[0].button.revealed, 60000); }""")
    shot('room1_solved', 2500)
    pg.evaluate("""async () => { const g=T.g(); g.showDebug=true; g.showDepth=true; g.ui.setDepthLabel(true); await T.frames(3); }""")
    shot('debug_matrices_depth')
    pg.evaluate("""async () => { const g=T.g(); g.showDebug=false; g.showDepth=false; g.ui.setDepthLabel(false);
      g.rooms[0].solved=true; g.rooms[0].door.open(); g.player.teleport(0,-18,0); await T.waitFor(()=>g.state==='playing'&&g.roomIndex===1, 20000);
      const R=g.rooms[1], l=g.lamp1; l.held=false; l.setTarget({x:0,z:-21.4,h:2.6}); l.aimAt(R.ring.center); l.snap();
      g.player.teleport(-2.2,-19.6); T.face(0,2.6,-32.4); await T.waitFor(()=>R._eval && R._eval.circularity<0.35, 60000); }""")
    shot('room2_ellipse', 200)
    pg.evaluate("""async () => { const R=T.g().rooms[1]; await T.waitFor(()=>R._eval && R._eval.circularity>0.985, 60000); }""")
    shot('room2_circle', 100)
    pg.evaluate("""async () => { const g=T.g(), l=g.lamp1; l.colorIndex=1; l.applyColor(); l.setTarget({x:-3,z:-21}); l.aimAt({x:-5.9,y:2.4,z:-24}); l.snap(); g.player.teleport(-2.5,-19.5); T.face(-5.9,2.3,-24); await T.frames(4); }""")
    shot('red_symbol')
    pg.evaluate("""async () => { const g=T.g(), l=g.lamp1; l.colorIndex=0; l.applyColor(); g.rooms[1].solved=true; g.rooms[1].door.open();
      g.player.teleport(0,-34.5,0); await T.waitFor(()=>g.state==='playing'&&g.roomIndex===2, 20000);
      l.held=false; l.setTarget({x:0,z:-36.6,h:5.5}); l.aimAt({x:0,y:0,z:-40.3}); l.snap();
      const l2=g.lamp2; l2.on=true; l2.setTarget({h:5.5}); l2.aimAt({x:0,y:0,z:-50.3}); l2.snap();
      g.player.teleport(1.6,-35.4); T.face(0,0,-41); g.ui.toast('Obsidian tiles = shadow = solid ground', 30); await T.frames(4); }""")
    shot('room3_platforms')
    pg.evaluate("""async () => { const g=T.g(); g.lamp1.on=false; g.player.teleport(-1,-45.6); T.face(0,0,-51); await T.frames(4); }""")
    shot('room3_chasmB')
    pg.evaluate("""async () => { const g=T.g(); const l2=g.lamp2; l2.colorIndex=1; l2.applyColor(); l2.aimAt({x:0,y:1.75,z:-59.8}); l2.snap(); g.player.teleport(-1.5,-55.5); T.face(0,1.7,-59.8); await T.frames(4); }""")
    shot('room3_seal')
    b.close()
print('saved to', OUT)
