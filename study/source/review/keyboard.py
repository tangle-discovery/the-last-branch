from pathlib import Path
from playwright.sync_api import sync_playwright
import time
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('shutil').which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1100,'height':720},offline=True)
 p.on('pageerror',lambda e:print('ERROR',e,flush=True))
 p.set_default_timeout(60000)
 t=time.monotonic()
 p.goto(Path('index.html').resolve().as_uri());p.wait_for_selector('#start')
 print('ready',time.monotonic()-t,flush=True)
 p.click('#method');p.click('#p1');assert '117 K' in p.locator('#answer').inner_text();p.screenshot(path='review/replay.png');p.keyboard.press('Escape');p.focus('#touch')
 p.keyboard.press('Enter');p.click('#pair');p.wait_for_timeout(900)
 p.screenshot(path='review/tips.png')
 print('frames',p.evaluate('''async()=>{let t=[];for(let i=0;i<8;i++)t.push(await new Promise(requestAnimationFrame));return 7000/(t.at(-1)-t[0])}'''),flush=True)
 p.keyboard.press('Space');p.wait_for_selector('#dive');p.keyboard.press('Enter')
 for _ in range(7):p.keyboard.press('ArrowUp')
 p.keyboard.press('Enter');print('open',p.locator('#paper').is_visible(),p.locator('#details').inner_text()[:250],flush=True);assert p.locator('#paper').is_visible()
 b.close()
