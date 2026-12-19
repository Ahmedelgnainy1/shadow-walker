from playwright.sync_api import sync_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8080/'); pg.wait_for_timeout(2000)
    pg.click('#btn-start'); pg.wait_for_timeout(2600)
    print('initial state:', pg.evaluate("__game.rooms[0].shadowState"), 'revealed', pg.evaluate("__game.rooms[0].button.revealed"))
    # place lamp 4 m behind pillar opposite the mark, then sweep heights
    res = pg.evaluate("""async () => {
      const g = __game, r = g.rooms[0], l = g.lamp1;
      const px=1.8,pz=-8, mx=3.4,mz=-14;
      const d=Math.hypot(px-mx,pz-mz), ux=(px-mx)/d, uz=(pz-mz)/d;
      l.held=false; const out=[];
      for (const h of [1.5,2.5,3.2,3.5,3.7,3.85,4.0,4.3,4.8,5.3]) {
        l.setTarget({x:px+ux*4, z:pz+uz*4, h}); l.aimAt(new THREE_V(mx,0,mz)); l.snap();
        r.holdTimer=0; await new Promise(res=>setTimeout(res,300));
        out.push([h, r.shadowState]);
      }
      return out;
    }""".replace('new THREE_V(mx,0,mz)','{x:mx,y:0,z:mz}'))
    for row in res: print(row)
    print('errors', errs)
    b.close()
