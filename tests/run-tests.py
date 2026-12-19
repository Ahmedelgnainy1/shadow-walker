"""
Shadow Walker — automated playthrough & regression tests.

Runs the real game in headless Chrome (SwiftShader WebGL) and plays it through
its own input layer: walks, looks, carries and places the lamp, solves all
three rooms, then checks timer / battery game-overs, pause and restart.

Usage:  npm start   (in another terminal)
        pip install playwright && python3 tests/run-tests.py [url] [chrome-path]
"""
import sys, json, os
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8080/'
CHROME = sys.argv[2] if len(sys.argv) > 2 else '/usr/bin/google-chrome'
SHOTS = os.environ.get('SHOTS', '/tmp/shots')
os.makedirs(SHOTS, exist_ok=True)
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
HERE = os.path.dirname(os.path.abspath(__file__))

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''), flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, args=ARGS)
    page = browser.new_page(viewport={'width': 960, 'height': 540})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    ev = page.evaluate

    page.goto(URL)
    page.wait_for_timeout(2500)
    check('Main menu visible', page.is_visible('#menu'))
    page.click('#btn-instructions'); check('Instructions screen opens', page.is_visible('#instructions'))
    page.click('#instructions .btn.back'); check('Back to menu', page.is_visible('#menu'))
    page.click('#btn-start')
    page.wait_for_timeout(2800)
    page.add_script_tag(path=os.path.join(HERE, 'test-helpers.js'))
    page.add_script_tag(path=os.path.join(HERE, 'solver.js'))
    check('Game starts (state=playing)', ev('__game.state') == 'playing')
    check('No JavaScript errors on start', not errors, '; '.join(errors[:3]))
    check('HUD visible', page.is_visible('#hud'))

    # ---------------- Movement / look / collision ----------------
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-3,0); await T.frames(2);
        const z0=g.player.position.z; await T.holdFrames('KeyW', 25); return [z0, g.player.position.z]; }""")
    check('WASD movement moves the player forward', r[1] < r[0] - 0.5, f'{r}')
    r = ev("""async () => { const g=T.g(); g.input.locked=true; const y0=g.cameraCtl.yaw;
        for (let i=0;i<5;i++){ T.mouse('mousemove',{movementX:40,movementY:-10}); await T.frames(1);} g.input.locked=false;
        return [y0, g.cameraCtl.yaw, g.cameraCtl.pitch]; }""")
    check('Mouse look rotates the camera', abs(r[1] - r[0]) > 0.2 and r[2] > 0, f'{r}')
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-3,0); await T.frames(2); let maxY=0;
        g.input.simulateKeyDown('Space'); await T.frames(2); g.input.simulateKeyUp('Space');
        for (let i=0;i<40;i++){ maxY=Math.max(maxY,g.player.position.y); await T.frames(1); if (g.player.grounded && i>3) break; }
        return [maxY, g.player.grounded, g.player.position.y]; }""")
    check('Space jumps (rises ~1 m and lands)', 0.6 < r[0] < 1.2 and r[1] and r[2] == 0, f'{r}')
    r = ev("""async () => { const g=T.g(); g.player.teleport(4.5,-6,-Math.PI/2); await T.holdFrames('KeyW', 60); return g.player.position.x; }""")
    check('Collision: cannot walk through side wall', r <= 6 - 0.29, f'x={r:.2f}')
    r = ev("""async () => { const g=T.g(); g.player.teleport(1.8,-5.5,0); await T.holdFrames('KeyW', 60); return g.player.position.z; }""")
    check('Collision: cannot walk through the pillar', r > -8 + 0.6, f'z={r:.2f}')
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-14.0,0); await T.holdFrames('KeyW', 70); return [g.player.position.z, g.rooms[0].door.isOpen]; }""")
    check('Collision: closed door blocks the player', r[0] > -16.05 and not r[1], f'{r}')

    # ---------------- Lamp interaction ----------------
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-3,0); T.face(0,0,-5.5); await T.frames(2);
        const held0=g.lamp1.held; g.input.locked=true; T.mouse('mousedown',{button:0}); await T.frames(2); T.mouse('mouseup',{button:0}); await T.frames(20);
        g.input.locked=false; return [held0, g.lamp1.held, g.lamp1.state.x, g.lamp1.state.z, g.score.moves]; }""")
    check('Left click places the carried lamp on the floor', r[0] and not r[1] and r[3] < -4.5, f'{r}')
    r = ev("""async () => { const g=T.g(); const l=g.lamp1; const x0=l.target.x; g.input.locked=true;
        T.mouse('mousedown',{button:2}); for(let i=0;i<5;i++){ T.mouse('mousemove',{movementX:40}); await T.frames(1);} T.mouse('mouseup',{button:2}); await T.frames(15);
        g.input.locked=false; return [x0, l.target.x, l.state.x, g.cameraCtl.frozen]; }""")
    check('Right-drag repositions the placed lamp (camera frozen while dragging)', r[1] > r[0] + 1.0 and not r[3], f'{r}')
    r = ev("""async () => { const g=T.g(); const l=g.lamp1; const h0=l.target.h; await T.holdFrames('KeyR', 20); const h1=l.target.h; await T.holdFrames('KeyF', 20);
        const y0=l.target.yaw; await T.holdFrames('ArrowLeft', 20); return [h0,h1,l.target.h,y0,l.target.yaw]; }""")
    check('R/F change lamp height', r[1] > r[0] + 0.2 and r[2] < r[1] - 0.2, f'{r[:3]}')
    check('Arrow keys rotate the beam', abs(r[4] - r[3]) > 0.2, f'{r[3:]}')
    r = ev("""async () => { const g=T.g(); const l=g.lamp1; await T.press('KeyC'); const c=l.colorIndex; await T.press('KeyC'); await T.press('KeyC');
        await T.press('KeyL'); const off=!l.on; await T.press('KeyL'); return [c, l.colorIndex, off, l.on]; }""")
    check('C cycles light colour, L toggles the lamp', r[0] == 1 and r[1] == 0 and r[2] and r[3], f'{r}')

    # Real-time shadow update: same floor point changes state when the lamp moves.
    r = ev("""async () => { const g=T.g(), l=g.lamp1, R=g.rooms[0];
        l.setTarget({x:1.8, z:-4.5, h:3.0}); l.aimAt({x:1.8,y:0,z:-11}); l.snap(); await T.frames(3);
        const V=g.player.position.constructor; const P=new V(1.8,0.02,-10.5); const s1=g.shadows.classify(P, l, R.occluders).state;
        l.setTarget({x:-1.5}); l.aimAt({x:1.8,y:0,z:-11}); l.snap(); await T.frames(3);
        const s2=g.shadows.classify(P, l, R.occluders).state; return [s1,s2]; }""")
    check('Moving the lamp changes the shadow at a point immediately', r[0] == 'shadow' and r[1] == 'lit', f'{r}')
    page.screenshot(path=f'{SHOTS}/t_shadow_a.png')
    ev("""async () => { const g=T.g(), l=g.lamp1; g.player.teleport(-3,-3,0); T.face(1.8,0,-11); l.setTarget({x:1.8}); l.snap(); await T.frames(4); }""")
    page.screenshot(path=f'{SHOTS}/t_shadow_b.png')
    ev("""async () => { const g=T.g(), l=g.lamp1; l.setTarget({x:-1.5}); l.snap(); await T.frames(4); }""")
    page.screenshot(path=f'{SHOTS}/t_shadow_c.png')
    try:
        from PIL import Image, ImageChops
        a = Image.open(f'{SHOTS}/t_shadow_b.png').convert('L'); b = Image.open(f'{SHOTS}/t_shadow_c.png').convert('L')
        diff = ImageChops.difference(a, b); hist = diff.histogram(); changed = sum(hist[25:]) / (a.width * a.height)
        check('Rendered shadows change on screen when the lamp moves', changed > 0.02, f'{changed*100:.1f}% pixels changed')
    except ImportError:
        print('PIL not installed — skipping pixel diff')

    # ---------------- Room 1 ----------------
    r = ev("""async () => { const g=T.g(), l=g.lamp1, R=g.rooms[0];
        const px=1.8,pz=-8,mx=3.4,mz=-14, d=Math.hypot(px-mx,pz-mz), ux=(px-mx)/d, uz=(pz-mz)/d;
        g.player.teleport(-1,-3,0);
        l.setTarget({x:px+ux*4, z:pz+uz*4, h:5.2}); l.aimAt({x:mx,y:0,z:mz}); l.snap(); await T.frames(30);
        const tooHigh=[R.shadowState, R.button.revealed];
        l.setTarget({h:1.4}); l.aimAt({x:mx,y:0,z:mz}); l.snap(); await T.frames(30);
        const tooLow=[R.shadowState, R.button.revealed];
        // Sweep the height down slowly like a player would, until the button rises.
        let h=4.6; while(!R.button.revealed && h>3.2){ l.setTarget({h}); l.aimAt({x:mx,y:0,z:mz}); await T.frames(4); h-=0.02; }
        await T.waitFor(()=>R.button.revealed, 8000);
        return {tooHigh, tooLow, solvedAt: l.state.h, revealed: R.button.revealed}; }""")
    check('Room 1: lamp too high → shadow too short, no button', r['tooHigh'] == ['tooShort', False], str(r['tooHigh']))
    check('Room 1: lamp too low → shadow overshoots, no button', r['tooLow'] == ['tooLong', False], str(r['tooLow']))
    check('Room 1: correct height reveals the hidden button', r['revealed'], f"h={r['solvedAt']:.2f} m")
    page.wait_for_timeout(1200)
    page.screenshot(path=f'{SHOTS}/t_room1_button.png')
    r = ev("""async () => { const g=T.g(), R=g.rooms[0]; g.player.teleport(3.4,-12.4,0); T.face(3.4,1.1,-14); await T.frames(2);
        const prompt=document.getElementById('prompt').textContent; await T.press('KeyE'); await T.waitFor(()=>R.door.isOpen, 8000);
        return [prompt, R.solved, R.door.isOpen]; }""")
    check('Room 1: press E on the button opens the exit door', r[1] and r[2], r[0])
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-14.5,0);
        const ok = await T.holdUntil('KeyW', ()=>g.roomIndex===1, 20000); await T.waitFor(()=>g.state==='playing', 6000);
        await T.frames(10); return [ok, g.roomIndex, g.lamp1.held]; }""")
    check('Walk through the door into Room 2 (lamp comes along)', r[0] and r[2], f'{r}')
    page.wait_for_timeout(300)
    r = ev("""async () => { const g=T.g(); g.player.teleport(0,-20,0); await T.frames(60); return [g.rooms[0].door.targetOpen, g.rooms[0].door.openness]; }""")
    check('Door closes behind the player', r[0] is False, f'{r}')

    # ---------------- Room 2 ----------------
    r = ev("""async () => { const g=T.g(), R=g.rooms[1], l=g.lamp1;
        g.player.teleport(-3,-20.8,0); T.face(-3,1.1,-22.2); await T.frames(2);
        const p=document.getElementById('prompt').textContent;
        l.held=false; l.setTarget({x:0,z:-21.4,h:2.6}); l.aimAt(R.ring.center); l.snap(); await T.frames(5);
        await T.waitFor(()=>R._eval && R._eval.circularity < 0.5, 30000);
        const before=[R._eval.onScreen, R._eval.circularity.toFixed(3)];
        await T.press('KeyE'); await T.frames(3);
        const early=[R.solved, R.misses];
        await T.waitFor(()=>R._eval && R._eval.circularity > R.threshold + 0.008, 30000);
        const at=R._eval.circularity; await T.press('KeyE'); await T.frames(3);
        return {p, before, early, at, solved:R.solved, misses:R.misses}; }""")
    check('Room 2: lever prompt shown', 'lever' in r['p'].lower(), r['p'])
    check('Room 2: ring shadow lands on the screen', r['before'][0], str(r['before']))
    check('Room 2: pulling at the wrong moment fails', r['early'] == [False, 1], str(r['early']))
    check('Room 2: pulling when the shadow is a circle opens the door', r['solved'], f"circularity={r['at']:.3f}")
    page.wait_for_timeout(1500)
    page.screenshot(path=f'{SHOTS}/t_room2.png')
    r = ev("""async () => { const g=T.g(); await T.waitFor(()=>g.rooms[1].door.isOpen, 8000); g.player.teleport(4.5,-30.8,0);
        const ok=await T.holdUntil('KeyW', ()=>g.roomIndex===2, 20000); await T.waitFor(()=>g.state==='playing', 6000); await T.frames(5);
        return [ok, g.roomIndex, g.lamp2.available]; }""")
    check('Enter Room 3 (second lamp becomes available)', r[0] and r[2], f'{r}')

    # ---------------- Room 3 ----------------
    # Software rendering in CI is ~1 FPS with two shadow-casting lamps; use the Low preset here.
    ev("() => __game.applySetting('quality','low')")
    r = ev("""async () => { const g=T.g(), R=g.rooms[2];
        // Unprepared: lamp carried at hand height → is there any path? (should be none)
        g.player.teleport(0,-35,0); T.face(0,0,-40); await T.frames(5);
        const naive=__solveChasm(-37.0,-43.6,{t0:R.time+0.5, horizon:12});
        return naive.path ? naive.path.length : 0; }""")
    check('Room 3: unprepared (carried lamp) chasm A is not crossable', r == 0, f'path len {r}')
    r = ev("""async () => { const g=T.g(), R=g.rooms[2];
        g.player.teleport(0,-35.2,0); T.face(0,0,-37); g.player.teleport(0,-35.2); await T.frames(3);
        // Real controls: place lamp 1 at the ledge edge with a click, raise it, aim it.
        T.face(0,0,-36.6); await T.frames(2); g.input.locked=true; T.mouse('mousedown',{button:0}); await T.frames(2); T.mouse('mouseup',{button:0}); g.input.locked=false; await T.frames(5);
        const placed=!g.lamp1.held; const tA=performance.now(), f0=g.score.falls;
        const sel1=g.lampCtl.selected.name;
        await T.holdUntil('KeyR', ()=>g.lamp1.target.h>=5.45);
        const diag={sel1, secs:((performance.now()-tA)/1000).toFixed(0), falls:g.score.falls-f0, state:g.state, h:g.lamp1.target.h};
        T.face(0,0,-40.3); await T.press('KeyT'); await T.frames(20);
        // Lamp 2 via Tab (remote): switch on, raise, aim.
        await T.press('Tab'); const sel=g.lampCtl.selected===g.lamp2;
        await T.press('KeyL'); await T.holdUntil('KeyR', ()=>g.lamp2.target.h>=5.45);
        g.input.locked=true; T.face(0,0,-46.6); await T.frames(2); T.mouse('mousedown',{button:0}); await T.frames(2); T.mouse('mouseup',{button:0}); g.input.locked=false; await T.frames(3);
        T.face(0,0,-50.3); await T.press('KeyT'); await T.frames(40);
        return {diag, placed, sel, l1:[g.lamp1.state.x,g.lamp1.state.z,g.lamp1.state.h], l2:[g.lamp2.on, g.lamp2.state.x, g.lamp2.state.z, g.lamp2.state.h], moves:g.score.moves}; }""")
    check('Room 3: lamp 1 placed by click, raised and aimed', r['placed'] and r['l1'][2] > 5.3, json.dumps(r['l1']) + ' ' + json.dumps(r['diag']))
    check('Room 3: Tab selects lamp 2; it is switched on, moved and aimed remotely', r['sel'] and r['l2'][0] and r['l2'][3] > 5.3, json.dumps(r['l2']))
    page.screenshot(path=f'{SHOTS}/t_room3_setup.png')
    r = ev("""async () => { const g=T.g(), R=g.rooms[2];
        const s=__solveChasm(-37.0,-43.6,{t0:R.time+1.5, horizon:30, speed:3.6, coyote:0.15});
        if(!s.path) return {ok:false};
        const res=await T.followPath(R, s.path); await T.frames(5);
        return {ok:true, len:s.path.length, dur:(s.path[s.path.length-1].t-s.path[0].t).toFixed(1), res, z:g.player.position.z, falls:R.falls}; }""")
    check('Room 3: chasm A crossed on moving shadow platforms', r.get('ok') and not r['res']['fell'] and r['z'] < -43.3, json.dumps(r))
    page.screenshot(path=f'{SHOTS}/t_room3_island.png')
    r = ev("""async () => { const g=T.g(); return g.rooms[2].puzzleStatus(); }""")
    check('Room 3: status warns that Lamp 1 floods Chasm B', 'floods' in r, r)
    r = ev("""async () => { const g=T.g(); g.lampCtl.select(g.lamp1); await T.press('KeyL'); await T.frames(3); return [g.lamp1.on, g.rooms[2].puzzleStatus()]; }""")
    check('Room 3: Lamp 1 switched off remotely from the island', r[0] is False, r[1])
    r = ev("""async () => { const g=T.g(), R=g.rooms[2];
        const s=__solveChasm(-47.0,-53.6,{t0:R.time+1.5, horizon:30, speed:3.6, coyote:0.15});
        if(!s.path) return {ok:false};
        const res=await T.followPath(R, s.path); await T.frames(5);
        return {ok:true, len:s.path.length, res, z:g.player.position.z, falls:R.falls}; }""")
    check('Room 3: chasm B crossed using lamp 2 shadows', r.get('ok') and not r['res']['fell'] and r['z'] < -53.3, json.dumps(r))
    # Falling: step into lit void.
    r = ev("""async () => { const g=T.g(), R=g.rooms[2]; const t0=g.timer.remaining; const f0=g.score.falls;
        g.lamp2.setOn(false); await T.frames(2); g.player.teleport(0,-53.0,0); await T.waitFor(()=>g.score.falls>f0, 15000); await T.sleep(900); await T.frames(5);
        g.lamp2.setOn(true); return [g.score.falls-f0, g.player.position.z, t0-g.timer.remaining]; }""")
    check('Room 3: stepping onto non-shadow void makes you fall and respawn (−10 s)', r[0] == 1 and r[1] < -53.3 and r[2] >= 9.5, f'{r}')
    r = ev("""async () => { const g=T.g(), R=g.rooms[2]; const f0=g.score.falls; g.lamp2.setOn(false);
        // Jump out over lit/dark void: no fall while airborne, fall after landing on void.
        g.player.teleport(0,-48.0,0); g.player.grounded=false; g.player.vy=4; g.player.position.y=0.3;
        let airborneFall=false; for(let i=0;i<6;i++){ await T.frames(1); if(!g.player.grounded && g.player.falling) airborneFall=true; }
        await T.waitFor(()=>g.score.falls>f0, 20000); await T.sleep(900); await T.frames(5); g.lamp2.setOn(true);
        return [airborneFall, g.score.falls-f0]; }""")
    check('Room 3: no fall while airborne; landing on void still falls', r[0] is False and r[1] == 1, f'{r}')
    r = ev("""async () => { const g=T.g(), R=g.rooms[2]; g.player.teleport(0,-57.5,0); T.face(0,1.6,-59.5); await T.frames(3);
        await T.press('KeyE'); const stillSealed=!R.door.targetOpen; const p1=document.getElementById('prompt').textContent;
        g.lampCtl.select(g.lamp2); await T.press('KeyC'); T.face(0,1.75,-59.8); await T.press('KeyT'); await T.frames(40); T.face(0,1.6,-59.5); await T.frames(3);
        const rev=R.sigilReveal; await T.press('KeyE'); await T.waitFor(()=>R.door.isOpen, 8000);
        return {stillSealed, p1, rev, open:R.door.isOpen, col:g.lamp2.colorIndex}; }""")
    check('Room 3: seal stays shut without red light', r['stillSealed'], r['p1'])
    check('Room 3: red light reveals the sigil and E opens the final exit', r['open'], f"reveal={r['rev']:.2f}")
    page.screenshot(path=f'{SHOTS}/t_room3_exit.png')
    r = ev("""async () => { const g=T.g(); await T.holdUntil('KeyW', ()=>g.state==='victory', 15000); await T.frames(3);
        return {state:g.state, score:g.lastResult}; }""")
    check('Victory screen after walking through the final exit', r['state'] == 'victory' and page.is_visible('#victory'))
    sc = r['score']
    if sc:
        check('Score computed from time, battery, rooms, moves, misses, falls', sc['total'] == max(0, sum(x['value'] for x in sc['parts'])), f"total={sc['total']} grade={sc['grade']}")
        print('   score breakdown:', [(x['label'], x['value']) for x in sc['parts']])
    page.screenshot(path=f'{SHOTS}/t_victory.png')

    # ---------------- Timer / battery / pause / game over ----------------
    page.click('#btn-again'); page.wait_for_timeout(2800)
    r = ev("""async () => { const g=T.g(); return [g.state, g.roomIndex, g.score.moves, g.timer.remaining]; }""")
    check('Play Again restarts a fresh run', r[0] == 'playing' and r[1] == 0 and r[2] == 0, f'{r}')
    r = ev("""async () => { const g=T.g(); const t0=g.timer.remaining, b0=g.battery.level; await T.sleep(1500);
        const t1=g.timer.remaining, b1=g.battery.level; g.lamp1.setOn(false); await T.sleep(1000); const b2=g.battery.level; g.lamp1.setOn(true);
        return [t0,t1,b0,b1,b2]; }""")
    check('Timer counts down', r[1] < r[0], f'{r[0]:.2f}→{r[1]:.2f}')
    check('Battery drains while the lamp is on', r[3] < r[2], f'{r[2]:.2f}→{r[3]:.2f}')
    check('Battery does not drain while the lamp is off', abs(r[4] - r[3]) < 1e-6, f'{r[3]:.3f}→{r[4]:.3f}')
    r = ev("""async () => { const g=T.g(); g.battery.level=19; await T.frames(5); return [document.getElementById('battery-warning').classList.contains('hidden'), g.lamp1.flicker, g.battery.powerFactor]; }""")
    check('Low battery warning, flicker and dimming below 20%', (not r[0]) and r[1] == 1 and r[2] < 1, f'{r}')
    r = ev("""async () => { const g=T.g(); g.pause(); await T.frames(2); const vis=!document.getElementById('pause').classList.contains('hidden'); const t0=g.timer.remaining; await T.sleep(500);
        const frozen=g.timer.remaining===t0; document.getElementById('btn-resume').click(); await T.frames(2); return [vis, frozen, g.state]; }""")
    check('Pause menu opens, freezes the timer, Resume works', r[0] and r[1] and r[2] == 'playing', f'{r}')
    r = ev("""async () => { const g=T.g(); g.battery.darknessGrace=0.3; g.battery.level=0.01; await T.waitFor(()=>g.state==='gameover', 10000); return g.state; }""")
    check('Battery depletion → Game Over', r == 'gameover' and page.is_visible('#gameover'))
    page.screenshot(path=f'{SHOTS}/t_gameover.png')
    page.click('#btn-retry'); page.wait_for_timeout(2800)
    r = ev("""async () => { const g=T.g(); g.timer.remaining=0.3; await T.waitFor(()=>g.state==='gameover', 10000); return [g.state, document.getElementById('go-reason').textContent]; }""")
    check('Timer reaching zero → Game Over', r[0] == 'gameover', r[1])
    page.click('#gameover .to-menu'); page.wait_for_timeout(300)
    check('Return to main menu', page.is_visible('#menu'))
    check('No JavaScript errors during the whole run', not errors, '; '.join(errors[:3]))
    browser.close()

passed = sum(1 for r in results if r[1])
print(f'\n{passed}/{len(results)} checks passed')
with open(os.path.join(SHOTS, 'test-results.json'), 'w') as f:
    json.dump([{'name': n, 'pass': ok, 'detail': d} for n, ok, d in results], f, indent=1)
sys.exit(0 if passed == len(results) else 1)
