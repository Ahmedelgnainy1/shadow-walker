import sys, time
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8080/'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width':1280,'height':720})
    errs=[]
    pg.on('console', lambda m: errs.append(f'{m.type}: {m.text}') if m.type in ('error','warning') else None)
    pg.on('pageerror', lambda e: errs.append(f'PAGEERROR: {e}'))
    pg.goto(URL); pg.wait_for_timeout(2500)
    pg.screenshot(path='/tmp/shots/menu.png')
    pg.click('#btn-start'); pg.wait_for_timeout(3500)
    pg.screenshot(path='/tmp/shots/start.png')
    print(pg.evaluate("window.__game && window.__game.state"))
    print('\n'.join(errs[:30]))
    b.close()
