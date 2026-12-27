from pathlib import Path
from playwright.sync_api import sync_playwright
import time
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('shutil').which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':390,'height':844},offline=True,has_touch=True)
 errors=[]
 p.on("pageerror",lambda e:errors.append(str(e)))
 p.set_default_timeout(60000)
 t=time.monotonic()
 p.goto(Path("index.html").resolve().as_uri())
 p.wait_for_selector("#start");print('ready',time.monotonic()-t,flush=True)
 p.mouse.move(90,470);p.mouse.down();p.mouse.move(360,470);p.mouse.up()
 p.wait_for_timeout(900);p.screenshot(path='review/spread.png')
 p.click('#start')
 p.wait_for_timeout(600);p.screenshot(path='review/front6.png')
 p.touchscreen.tap(205,550);p.wait_for_timeout(1000);p.screenshot(path='review/cut6.png')
 print(p.locator('#title').inner_text(),flush=True)
 p.click('#pair');p.wait_for_timeout(1200);p.screenshot(path='review/pair6.png')
 p.keyboard.press('Space');p.click('#dive');p.wait_for_timeout(1700)
 p.touchscreen.tap(185,642);print('dot',p.locator('#title').inner_text(),flush=True)
 p.screenshot(path='review/slope6.png')
 print('errors',errors)
 b.close()
