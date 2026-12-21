"""Generate standalone offline preview; production uses the static site from build.py."""
import base64,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; site=ROOT/'site'
html=(site/'index.html').read_text(); css=(site/'assets/style.css').read_text(); js=(site/'assets/app.js').read_text(); map_uri='data:image/svg+xml;base64,'+base64.b64encode((site/'assets/world.svg').read_bytes()).decode()
js=js.replace('assets/world.svg',map_uri)
# Encode external data as a JSON string, escaping HTML tag delimiters before inclusion.
values=[json.loads((site/'data'/f'{x}.json').read_text()) for x in ['incidents','vulnerabilities','status','sources']]
encoded=json.dumps(values,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
js=js[:js.index("Promise.all(['incidents'")]+f'\n[db,vulns,status,registry]={encoded}; navigate();\n'
assert '</script' not in js.lower()
def h(s):return base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
html=html.replace("script-src 'self'; style-src 'self'",f"script-src 'sha256-{h(js)}'; style-src 'sha256-{h(css)}'").replace('<link rel="stylesheet" href="assets/style.css">','<style>'+css+'</style>').replace('<script defer src="assets/app.js"></script>','')
html=html.replace('</body>','<script>'+js+'</script></body>')
out=ROOT/'offline-preview.html';out.write_text(html,encoding='utf-8'); print(out)
