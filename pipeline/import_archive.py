"""Import already lawfully downloaded RSS snapshots into candidate review queue."""
import argparse, datetime as dt
from pathlib import Path
from pipeline.main import CONFIG,DATA,read,write,rss,now,candidate_key,MAX_BYTES

def main():
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--start',required=True);p.add_argument('--end',required=True);p.add_argument('files',nargs='+');a=p.parse_args();start=dt.date.fromisoformat(a.start);end=dt.date.fromisoformat(a.end)
 if start>end:p.error('start must not follow end')
 source=next((s for s in read(CONFIG/'sources.json') if s['id']==a.source and s['method']=='rss' and s['enabled']),None)
 if not source:p.error('choose an enabled RSS source from the registry')
 queue=read(CONFIG/'candidates.json',{});published={candidate_key(s['url']) for r in read(DATA/'incidents.json') for s in r['sources']};added=0
 for path in a.files:
  with Path(path).open('rb') as f:raw=f.read(MAX_BYTES+1)
  if len(raw)>MAX_BYTES:raise ValueError('RSS snapshot too large')
  for c in rss(raw,source,now()):
   if not c['publication_date'] or not start<=dt.date.fromisoformat(c['publication_date'])<=end or c['key'] in published:continue
   group=queue.setdefault(c['key'],[])
   if not any(x['url']==c['url'] for x in group):group.append(c);added+=1
 write(CONFIG/'candidates.json',queue);print(f'Added {added} unreviewed candidates; no incident records published')
if __name__=='__main__':main()
