"""All OpenAlex institutions in Canada with geo.region; writes results/ca_institutions.json and BC list."""
from oa import get
import json, collections
rows=[]; cursor='*'
while cursor:
    r=get('/institutions', filter='country_code:ca', per_page=200, cursor=cursor, select='id,display_name,type,works_count,geo,lineage')
    rows+=r['results']; cursor=r['meta'].get('next_cursor')
    if not r['results']: break
out=[{'id':x['id'].split('/')[-1],'name':x['display_name'],'type':x['type'],'works':x['works_count'],'region':(x.get('geo') or {}).get('region'),'city':(x.get('geo') or {}).get('city'),'lineage':[l.split('/')[-1] for l in (x.get('lineage') or [])]} for x in rows]
json.dump(out,open('../results/ca_institutions.json','w'),indent=0)
c=collections.Counter(o['region'] for o in out); print(len(out), c.most_common(15))
bc=[o for o in out if o['region']=='British Columbia']
bc.sort(key=lambda o:-o['works'])
json.dump(bc,open('../results/bc_institutions.json','w'),indent=0)
print('BC', len(bc)); 
for o in bc[:40]: print(o['id'],o['works'],o['type'],o['name'],o['city'],o['lineage'][:2])
