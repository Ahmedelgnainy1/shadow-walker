import json
from playwright.sync_api import sync_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8080/'); pg.wait_for_timeout(2000)
    pg.click('#btn-start'); pg.wait_for_timeout(2600)
    pg.add_script_tag(path='tests/solver.js')
    pg.evaluate("""() => { const g=__game; g.player.teleport(0,-34.5,0); }""")
    pg.wait_for_timeout(2800)
    print('room', pg.evaluate("__game.roomIndex"), pg.evaluate("__game.state"))
    pg.evaluate("""() => { const g=__game, l1=g.lamp1, l2=g.lamp2;
      l1.held=false; l1.setTarget({x:0,z:-36.6,h:5.5}); l1.aimAt({x:0,y:0,z:-40.3}); l1.snap();
      l2.on=true; l2.setTarget({x:0,z:-46.6,h:5.5}); l2.aimAt({x:0,y:0,z:-50.3}); l2.snap(); }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/shots/r3.png')
    for name,(a,bz) in {'A':(-37.0,-43.6),'B':(-47.0,-53.6)}.items():
        res = pg.evaluate(f"() => {{ const r=__solveChasm({a},{bz},{{t0: __game.rooms[2].time+1, horizon: 30}}); return {{len: r.path? r.path.length:0, t: r.path? (r.path[r.path.length-1].t - r.path[0].t):null, cov:r.avgCoverage}}; }}")
        print(name, res)
    print('errors', errs)
    b.close()
