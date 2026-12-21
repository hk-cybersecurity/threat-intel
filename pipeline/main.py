"""Conservative public-source collector. Run from repository root with python -m pipeline.main."""
import argparse, datetime as dt, email.utils, hashlib, json, logging, os, re, shutil, tempfile, time, urllib.request, urllib.error, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'site/data'; CONFIG=ROOT/'config'
MAX_BYTES=12_000_000
LOG=logging.getLogger('cti')
CATEGORIES={'data_breach','ransomware','phishing','bec','unauthorised_access','ddos','malware','supply_chain','cloud','credential','insider','website','espionage','fraud','accidental_exposure','other'}
VERIFICATIONS={'confirmed','credibly_reported','unverified','disputed','retracted','under_investigation'}
SEVERITIES={'critical','high','medium','low','unknown'}
KEYWORDS=re.compile(r'cyber.?attack|cyber.?security incident|internet security incident|information security incident|data breach|unauthori[sz]ed access|ransomware|網絡攻擊|網絡安全事故|資訊保安事故|資料外洩|個人資料外洩|勒索軟件|黑客入侵|未經授權存取',re.I)
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def read(path,default=None):
 if not path.exists() and default is not None:return default
 return json.loads(path.read_text(encoding='utf-8'))
def write(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
  json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False); f.write('\n'); name=f.name
 os.replace(name,path)
def safe_url(s):
 try:
  p=urllib.parse.urlsplit(s); return p.scheme=='https' and bool(p.hostname) and not p.username and not p.password and not p.fragment and p.port in (None,443) and not any(ord(c)<33 for c in s)
 except (ValueError,TypeError): return False
def canonical(s):
 if not safe_url(s): raise ValueError('unsafe URL')
 p=urllib.parse.urlsplit(s); q=urllib.parse.parse_qsl(p.query,keep_blank_values=True)
 return urllib.parse.urlunsplit(('https',p.netloc.lower(),p.path,urllib.parse.urlencode(sorted((k,v) for k,v in q if not k.startswith('utm_'))),''))
def candidate_key(url):
 p=urllib.parse.urlsplit(url)
 m=re.search(r'/([Pp]\d{13})[a-z]*\.htm$',p.path)
 if p.hostname=='www.info.gov.hk' and m:return 'isd-'+m.group(1).upper()
 return hashlib.sha256(canonical(url).encode()).hexdigest()[:24]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): return None

def fetch(url,previous):
 if not safe_url(url): raise ValueError('invalid endpoint')
 headers={'User-Agent':'HK-CTI-Observatory/0.1 (+https://github.com/hk-cybersecurity/threat-intel)','Accept':'application/json, application/rss+xml, application/xml, text/xml, */*'}
 if previous.get('etag'):headers['If-None-Match']=previous['etag']
 if previous.get('modified'):headers['If-Modified-Since']=previous['modified']
 opener=urllib.request.build_opener(NoRedirect())
 for n in range(3):
  try:
   with opener.open(urllib.request.Request(url,headers=headers),timeout=20) as r:
    raw=r.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError('response too large')
    return raw,{'etag':r.headers.get('ETag'),'modified':r.headers.get('Last-Modified')}
  except urllib.error.HTTPError as e:
   if e.code==304:return None,previous
   if e.code==429 or e.code==503:raise RuntimeError('rate limited or unavailable; retry next scheduled run') from None
   if e.code<500 or n==2:raise
  except (OSError,TimeoutError):
   if n==2:raise
  time.sleep(2**n)
def rss(raw,source,stamp):
 if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('XML DTD/entity blocked')
 root=ET.fromstring(raw)
 if root.tag!='rss' or root.find('channel') is None:raise ValueError('unsupported feed format')
 for item in root.findall('./channel/item')[:1000]:
  title=' '.join((item.findtext('title') or '').split())[:350]; url=(item.findtext('link') or '').strip()
  if url.startswith('http://www.info.gov.hk/'):url='https://'+url[7:]
  if not KEYWORDS.search(title) or not safe_url(url):continue
  try: date=email.utils.parsedate_to_datetime(item.findtext('pubDate')).date().isoformat()
  except (TypeError,ValueError,AttributeError):date=None
  yield {'key':candidate_key(url),'title':title,'url':canonical(url),'source':source['id'],'language':source['language'],'publication_date':date,'collected_at':stamp,'classification':'candidate_only'}
def kev(raw):
 obj=json.loads(raw); items=obj['vulnerabilities']
 if not items or obj.get('count')!=len(items):raise ValueError('invalid or empty KEV snapshot')
 out=[]; seen=set()
 for x in items:
  c=x['cveID']; date=x['dateAdded']; dt.date.fromisoformat(date)
  if not re.fullmatch(r'CVE-\d{4}-\d{4,19}',c) or c in seen:raise ValueError('invalid CVE or duplicate')
  seen.add(c)
  out.append({'cve':c,'vendor':str(x['vendorProject'])[:180],'product':str(x['product'])[:250],'date_added':date,'exploited':True,'cvss':None,'epss':None,'patch_available':None,'publication_date':None,'source':'https://www.cisa.gov/known-exploited-vulnerabilities-catalog','advisory':'https://nvd.nist.gov/vuln/detail/'+c,'ransomware_use':x.get('knownRansomwareCampaignUse','Unknown')})
 return sorted(out,key=lambda x:(x['date_added'],x['cve']),reverse=True)
def valid_date(v):
 if v is not None:dt.date.fromisoformat(v)
def validate(rows):
 seen=set()
 for r in rows:
  if not re.fullmatch(r'cti-[a-z0-9-]{8,64}',r['id']) or r['id'] in seen:raise ValueError('duplicate or invalid ID')
  seen.add(r['id'])
  for k in ('title_en','title_zh','organisation','organisation_zh','summary_en','summary_zh','region','sector','hk_relevance','confidence','translation'):
   if not isinstance(r[k],str) or not r[k].strip():raise ValueError('missing '+k)
  if r['category'] not in CATEGORIES or r['severity'] not in SEVERITIES or r['verification'] not in VERIFICATIONS:raise ValueError('invalid classification')
  for k in ('report_date','occurrence_date','discovery_date','disclosure_date'):valid_date(r[k])
  if not r['report_date']:raise ValueError('report date required')
  if not r['sources'] or not r['history']:raise ValueError('source/history required')
  for s in r['sources']:
   if not safe_url(s['url']) or not s['publisher'] or not s['title']:raise ValueError('invalid source')
   valid_date(s['publication_date'])
  for k in ('personal_data_exposure','operational_disruption'):
   if r[k] is not None and type(r[k]) is not bool:raise ValueError('invalid nullable boolean')
  if r['affected_individuals'] is not None and (type(r['affected_individuals']) is not int or r['affected_individuals']<0):raise ValueError('invalid affected count')
 return rows
def merge_review(rows,reviews,corrections):
 # Explicit IDs only: no automatic incident merging based on similarity.
 records={r['id']:r for r in validate(rows)}
 for r in validate(reviews):
  if r['id'] in records and r!=records[r['id']]:
   old=records[r['id']]
   if r['first_collected']!=old['first_collected'] or r['history'][:len(old['history'])]!=old['history'] or len(r['history'])<=len(old['history']):raise ValueError('review must preserve history and first collection')
  records[r['id']]=r
 for c in corrections:
  if c['action']!='remove' or not c.get('reason'):raise ValueError('invalid correction')
  records.pop(c['id'],None)
 return validate(sorted(records.values(),key=lambda x:(x['report_date'],x['id']),reverse=True))
def stats(rows):
 active=[r for r in rows if r['verification']!='retracted']
 return {'total':len(active),'hk':sum(r['region']=='HK' for r in active),'global_excluding_hk':sum(r['region']!='HK' for r in active)}
def run(offline=False):
 rows=merge_review(read(DATA/'incidents.json'),read(CONFIG/'review.json'),read(CONFIG/'corrections.json'))
 status=read(DATA/'status.json'); vuln=read(DATA/'vulnerabilities.json'); registry=read(CONFIG/'sources.json'); queue=read(CONFIG/'candidates.json',{}); stamp=now(); success=0; failures=0
 if not offline:
  status['last_attempt']=stamp
  for s in registry:
   if not s['enabled']:continue
   prev=status['sources'].get(s['id'],{})
   if prev.get('last_attempt') and (dt.datetime.fromisoformat(stamp)-dt.datetime.fromisoformat(prev['last_attempt'])).total_seconds()<s['minimum_interval_seconds']:continue
   try:
    raw,meta=fetch(s['endpoint'],prev)
    if raw is not None:
     if s['method']=='rss':
      for candidate in rss(raw,s,stamp):
       group=queue.setdefault(candidate['key'],[])
       if not any(x['url']==candidate['url'] for x in group):group.append(candidate)
     elif s['method']=='kev':vuln=kev(raw)
     else:raise ValueError('unknown adapter')
    status['sources'][s['id']]={**{k:meta.get(k) for k in ('etag','modified')},'last_attempt':stamp,'last_success':stamp,'last_error':None}; success+=1
   except Exception as e:
    # Never store article content or raw exception bodies.
    status['sources'][s['id']]={**prev,'last_attempt':stamp,'last_error':type(e).__name__}; failures+=1; LOG.warning('%s failed: %s',s['id'],type(e).__name__)
  if success:status['last_success']=stamp; status['mode']='partial' if failures else 'collected'
  elif failures:status['mode']='failed_preserved'
 # Drop candidates with sources already attached to records; preserve separate named incidents sharing a source.
 published={candidate_key(s['url']) for r in rows for s in r['sources']}
 queue={k:v for k,v in queue.items() if k not in published}
 validate(rows)
 write(DATA/'incidents.json',rows);write(DATA/'vulnerabilities.json',vuln);write(DATA/'statistics.json',stats(rows));write(CONFIG/'candidates.json',queue);write(DATA/'sources.json',registry);write(DATA/'status.json',status)
 LOG.info('records=%d vulnerabilities=%d candidates=%d success=%d failures=%d',len(rows),len(vuln),len(queue),success,failures)
if __name__=='__main__':
 logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s'); p=argparse.ArgumentParser();p.add_argument('--offline',action='store_true');run(p.parse_args().offline)
