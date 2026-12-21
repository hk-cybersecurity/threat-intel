"""Optional local browser smoke test. Requires Playwright and Chromium (not runtime dependencies)."""
import http.server, os, pathlib, tempfile, threading, shutil, json
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 base=pathlib.Path(tmp);shutil.copytree(ROOT/'dist',base/'threat-intel')
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(http.server.SimpleHTTPRequestHandler,directory=tmp));threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/threat-intel/'
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda x:errors.append(str(x)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.goto(url);page.wait_for_selector('h1');assert page.locator('h1').inner_text()=='Overview';assert page.locator('.kpi .value').first.inner_text()==str(sum(r['region']=='HK' and r['verification']!='retracted' for r in json.loads((ROOT/'site/data/incidents.json').read_text())));assert page.locator('.kpi .value').nth(1).inner_text()==str(sum(r['region']!='HK' and r['verification']!='retracted' for r in json.loads((ROOT/'site/data/incidents.json').read_text())))
  if os.getenv('CTI_SCREENSHOT'):page.screenshot(path=os.getenv('CTI_SCREENSHOT'),full_page=True)
  page.locator('a[href="#hk"]').click();page.wait_for_function("location.hash === '#hk'");assert page.locator('.incident').count()==sum(r['region']=='HK' for r in json.loads((ROOT/'site/data/incidents.json').read_text()))
  page.locator('[data-filter="q"]').fill('Baptist');assert page.locator('.incident').count()==1
  with page.expect_download() as info:page.locator('#json').click()
  with open(info.value.path()) as f: assert len(json.load(f))==1
  with page.expect_download() as info:page.locator('#csv').click()
  assert 'Hong Kong Baptist Hospital' in pathlib.Path(info.value.path()).read_text(encoding='utf-8-sig')
  page.locator('.incident h3 a').click();page.wait_for_selector('dl.facts');assert page.locator('a[href*="info.gov.hk/gia/general/202612/06"]').count()==1
  page.reload();page.wait_for_selector('dl.facts');page.locator('#zh').click();assert page.locator('html').get_attribute('lang')=='zh-HK';assert '香港浸信會醫院' in page.locator('h1').inner_text();page.reload();page.wait_for_selector('dl.facts');assert page.locator('html').get_attribute('lang')=='zh-HK'
  for r in ['global','analytics','vulnerabilities','briefing','methodology','overview']:
   page.goto(url+'#'+r);page.wait_for_function("document.querySelector('h1') && location.hash === '#'+"+repr(r));assert page.locator('h1').is_visible()
  page.locator('#en').click();page.set_viewport_size({'width':390,'height':844});page.goto(url+'#overview');page.wait_for_selector('.kpi');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  if os.getenv('CTI_MOBILE_SCREENSHOT'):page.screenshot(path=os.getenv('CTI_MOBILE_SCREENSHOT'),full_page=True)
  assert not errors,errors
  browser.close()
 server.shutdown()
print('PASS: project-path loading, KPI counts, search, exports, source details, reload, language persistence, all modules, mobile width, browser console')
