from playwright.sync_api import sync_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
    pg = b.new_page(viewport={'width':1280,'height':720})
    pg.goto('http://localhost:8080/'); pg.wait_for_timeout(2000)
    pg.click('#btn-start'); pg.wait_for_timeout(2600)
    pg.evaluate("() => __game.player.teleport(0,-34.5,0)"); pg.wait_for_timeout(2800)
    pg.evaluate("""() => { const g=__game, l1=g.lamp1, l2=g.lamp2;
      l1.held=false; l1.setTarget({x:0,z:-36.6,h:5.5}); l1.aimAt({x:0,y:0,z:-40.3}); l1.snap();
      l2.on=true; l2.setTarget({x:0,z:-46.6,h:5.5}); l2.aimAt({x:0,y:0,z:-50.3}); l2.snap();
      g.player.teleport(1.5,-36.9); g.cameraCtl.setOrientation(0,-1.05); }""")
    pg.wait_for_timeout(1200)
    pg.evaluate("""async () => { const g=__game; g.state='paused';
      const THREE = await import('three');
      const cam = new THREE.OrthographicCamera(-5, 5, 3.2, -3.2, 0.1, 20);
      cam.position.set(0, 8.0, -40.3); cam.up.set(0,0,-1); cam.lookAt(0,0,-40.3); cam.updateMatrixWorld();
      // hide pendulums from the camera only by putting them on layer 1 visibility: render bobs too (fine)
      g.render = () => { g.renderer.setViewport(0,0,innerWidth,innerHeight); g.renderer.render(g.scene, cam); };
      document.getElementById('hud').classList.add('hidden'); }""")
    pg.wait_for_timeout(600)
    pg.screenshot(path='/tmp/shots/r3_down.png')
    m = pg.evaluate("""() => { const r=__game.rooms[2]; const rows=[];
      for (let z=-37.4; z>=-43.2; z-=0.4){ let s=''; for(let x=-4.6;x<=4.61;x+=0.3) s+= r.isPlatform(x,z)?'#':'.'; rows.push(z.toFixed(1)+' '+s);} return rows; }""")
    print('\n'.join(m))
    b.close()
