"""Browser check in the unpacked study. Use an installed Chromium with Playwright."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
(root/'review').mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 for width,height in [(390,844),(1280,800)]:
  p=b.new_page(viewport={'width':width,'height':height},offline=True,has_touch=True)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(120000)
  p.goto((root/'index.html').as_uri())
  p.wait_for_selector('#start')
  p.click('#start')
  p.click('#pair')
  p.keyboard.press('Space')
  assert '1,145' in p.inner_text('#temp')
  p.click('#dive')
  p.wait_for_timeout(1400)
  for _ in range(4):p.keyboard.press('ArrowUp')
  assert '906' in p.inner_text('#temp')
  for name in ('cool','compare','weak'):
   if name=='compare':p.click('#compareNow')
   if name=='weak':p.click('#weak')
   p.screenshot(path=str(root/'review'/f'{name}{width}.png'))
  for k,a,b1 in [('weak','−43.1','+37.1'),('strong','−70.9','+3.7'),('delta','−61.9','+14.7')]:
   p.click('#'+k)
   t=p.inner_text('#deltas')
   assert a in t and b1 in t and '*' in t,t
   assert dict(weak="102.3",strong="109.2",delta="106.8")[k] in t,t
  p.click('#backEvidence')
  p.click('#compare')
  p.keyboard.press('Escape')
  assert not p.locator('#paper').is_visible()
  assert not errors,errors
  print(width,'all three laws, both scales, return passed',flush=True)
  p.close()
 b.close()
