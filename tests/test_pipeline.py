import copy, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from pipeline import main as m
class PipelineTests(unittest.TestCase):
 def setUp(self):self.rows=m.read(m.DATA/'incidents.json');self.stamp='2026-12-10T18:08:00Z'
 def test_seed(self):self.assertEqual(len(m.validate(self.rows)),len(self.rows));self.assertEqual(m.stats(self.rows)['total'],sum(r['verification']!='retracted' for r in self.rows))
 def test_duplicate_id(self):
  with self.assertRaises(ValueError):m.validate(self.rows+[self.rows[0]])
 def test_bad_url(self):
  r=copy.deepcopy(self.rows);r[0]['sources'][0]['url']='javascript:alert(1)'
  with self.assertRaises(ValueError):m.validate(r)
 def test_gov_cross_language(self):self.assertEqual(m.candidate_key('https://www.info.gov.hk/gia/general/202612/05/P2026120500705p.htm'),m.candidate_key('https://www.info.gov.hk/gia/general/202612/05/P2026120500705.htm'))
 def test_canonical(self):self.assertEqual(m.canonical('https://example.com/a?utm_source=x&b=2&a=1'),'https://example.com/a?a=1&b=2')
 def test_rss(self):
  feed=b'<rss><channel><item><title>Cybersecurity incident at test organisation</title><link>https://example.com/one</link><pubDate>Tue, 08 Dec 2026 12:00:00 GMT</pubDate></item><item><title>Weather forecast</title><link>https://example.com/two</link></item></channel></rss>'
  items=list(m.rss(feed,{'id':'test','language':'en'},self.stamp));self.assertEqual(len(items),1);self.assertEqual(items[0]['classification'],'candidate_only');self.assertEqual(items[0]['publication_date'],'2026-12-08')
 def test_xml_entity(self):
  with self.assertRaises(ValueError):list(m.rss(b'<!DOCTYPE x [<!ENTITY y "z">]><rss/>',{},self.stamp))
 def test_kev(self):
  raw=json.dumps({'count':1,'vulnerabilities':[{'cveID':'CVE-2020-0001','dateAdded':'2026-12-01','vendorProject':'Fixture','product':'Fixture'}]}); self.assertEqual(m.kev(raw)[0]['cvss'],None)
 def test_empty_kev(self):
  with self.assertRaises(ValueError):m.kev('{"count":0,"vulnerabilities":[]}')
 def test_review_history(self):
  r=copy.deepcopy(self.rows[0]);r['summary_en']='Updated summary';
  with self.assertRaises(ValueError):m.merge_review(self.rows,[r],[])
  r['history'].append({'timestamp':self.stamp,'action':'reviewed'}); self.assertEqual(next(x for x in m.merge_review(self.rows,[r],[]) if x['id']==r['id'])['summary_en'],'Updated summary')
 def test_remove(self):self.assertEqual(len(m.merge_review(self.rows,[],[{'id':self.rows[0]['id'],'action':'remove','reason':'test fixture'}])),len(self.rows)-1)
 def test_failure_preserves(self):
  import shutil
  with tempfile.TemporaryDirectory() as p:
   d=Path(p)/'data';c=Path(p)/'config';shutil.copytree(m.DATA,d);shutil.copytree(m.CONFIG,c)
   old=m.read(d/'incidents.json')
   m.write(d/'vulnerabilities.json',[{'fixture':'preserve me'}])
   # Isolate the test from live cooldown timestamps and editorial changes.
   m.write(c/'review.json',[]);m.write(c/'corrections.json',[])
   sources=[{'id':'fixture-source','enabled':True,'method':'rss',
             'endpoint':'https://example.com/feed','language':'en',
             'minimum_interval_seconds':3600}]
   m.write(c/'sources.json',sources)
   previous_success='2026-12-10T16:00:00Z'
   m.write(d/'status.json',{'mode':'collected','sources':{},'last_success':previous_success})
   with patch.object(m,'DATA',d),patch.object(m,'CONFIG',c),patch.object(m,'now',return_value=self.stamp),patch.object(m,'fetch',side_effect=OSError('offline')) as mock_fetch:
    m.run()
   mock_fetch.assert_called_once_with(sources[0]['endpoint'],{})
   self.assertEqual(sorted(m.read(d/'incidents.json'),key=lambda r:r['id']),sorted(old,key=lambda r:r['id']))
   self.assertEqual(m.read(d/'vulnerabilities.json'),[{'fixture':'preserve me'}])
   status=m.read(d/'status.json')
   self.assertEqual(status['mode'],'failed_preserved')
   self.assertEqual(status['last_success'],previous_success)
   self.assertEqual(status['sources']['fixture-source']['last_error'],'OSError')
 def test_cooldown_skips_recent_sources(self):
  import shutil
  with tempfile.TemporaryDirectory() as p:
   d=Path(p)/'data';c=Path(p)/'config';shutil.copytree(m.DATA,d);shutil.copytree(m.CONFIG,c)
   m.write(c/'review.json',[]);m.write(c/'corrections.json',[])
   m.write(c/'sources.json',[{'id':'fixture-source','enabled':True,'method':'rss',
                             'endpoint':'https://example.com/feed','language':'en',
                             'minimum_interval_seconds':3600}])
   recent='2026-12-10T18:00:00Z'
   previous={'last_attempt':recent,'last_success':recent,'last_error':None}
   m.write(d/'status.json',{'mode':'collected','sources':{'fixture-source':previous},'last_success':recent})
   with patch.object(m,'DATA',d),patch.object(m,'CONFIG',c),patch.object(m,'now',return_value=self.stamp),patch.object(m,'fetch') as mock_fetch:
    m.run()
   mock_fetch.assert_not_called()
   status=m.read(d/'status.json')
   self.assertEqual(status['mode'],'collected')
   self.assertEqual(status['last_success'],recent)
   self.assertEqual(status['sources']['fixture-source'],previous)
 def test_nullable_types(self):
  r=copy.deepcopy(self.rows);r[0]['affected_individuals']=-1
  with self.assertRaises(ValueError):m.validate(r)
if __name__=='__main__':unittest.main()
