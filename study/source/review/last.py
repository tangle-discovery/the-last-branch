from playwright.sync_api import sync_playwright
from pathlib import Path
import time
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('shutil').which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':390,'height':844},offline=True,has_touch=True)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(90000)
 p.goto(Path('index.html').resolve().as_uri())
 p.wait_for_selector('#start'); p.click('#start')
 def check(id,value):
  t=p.locator('#'+id).inner_text()
  assert value in t,(t,value)
  print(id,t[:87],flush=True)
 check('warn','assumes')
 p.click('#adj');check('temp','986');p.screenshot(path='review/adj8.png')
 p.click('#pair');check('temp','968')
 p.keyboard.press('Space');check('temp','1,145')
 p.click('#next');check('eyebrow','32');p.wait_for_timeout(1800)
 for i in range(4):
  p.mouse.move(156,510);p.mouse.down();p.mouse.move(142,325);p.mouse.up()
 check('temp','906');check('warn','1,103')
 p.keyboard.press('Enter');assert p.locator('#paper').is_visible()
 p.keyboard.press('Escape');p.click('#home');check('title','branch')
 print('Finished, errors',errors,flush=True)
 assert not errors
 b.close()
