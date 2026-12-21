"""In-memory offline preview smoke test; no network or local server required."""
import os, json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True); errors=[];page.on('pageerror',lambda x:errors.append(str(x)));page.on('console',lambda x:errors.append(x.text) if x.type=='error' else None)
 page.set_content((ROOT/'offline-preview.html').read_text());page.wait_for_selector('h1');assert page.locator('h1').inner_text()=='Overview';assert page.locator('.kpi .value').first.inner_text()==str(sum(r['region']=='HK' and r['verification']!='retracted' for r in json.loads((ROOT/'site/data/incidents.json').read_text())));assert page.locator('.kpi .value').nth(1).inner_text()==str(sum(r['region']!='HK' and r['verification']!='retracted' for r in json.loads((ROOT/'site/data/incidents.json').read_text())))
 page.locator('a[href="#hk"]').click();page.wait_for_selector('.filters');assert page.locator('.incident').count()==sum(r['region']=='HK' for r in json.loads((ROOT/'site/data/incidents.json').read_text()));page.locator('[data-filter="q"]').fill('Baptist');assert page.locator('.incident').count()==1
 with page.expect_download() as info:page.locator('#json').click()
 assert len(json.loads(Path(info.value.path()).read_text()))==1
 with page.expect_download() as info:page.locator('#csv').click()
 assert 'Hong Kong Baptist Hospital' in Path(info.value.path()).read_text(encoding='utf-8-sig')
 page.locator('.incident h3 a').click();page.wait_for_selector('dl.facts');assert page.locator('a[href*="info.gov.hk/gia/general/202612/06"]').count()==1
 page.locator('#zh').click();assert '香港浸信會醫院' in page.locator('h1').inner_text()
 for r,label in [('global','全球網絡安全事故'),('analytics','威脅情報分析'),('vulnerabilities','漏洞威脅情報'),('briefing','威脅情報簡報'),('methodology','情報來源及研究方法'),('overview','威脅情報總覽')]:
  page.locator('nav a[href="#'+r+'"]').click();expect(page.locator('h1')).to_have_text(label);assert page.locator('h1').is_visible()
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert not errors,errors;b.close()
print('PASS: in-memory preview; dashboard counts, search, exports, source details, English/Chinese switch, all seven modules, mobile viewport and console')
