"""All Crossref funder-registry ids named in each main registrant's grant DOI records, resolved to OpenAlex funders."""
import gzip, json, collections, os, sys, urllib.request, urllib.parse
from common import RAW, KEY, HERE
members = {'4854':'eu','50067':'frq','31773':'fct','13928':'wellcome','34446':'fwf','960':'doe','47652':'nwo','57361':'anr','272':'jst',
           '14406':'hfsp','14471':'aha','25185':'dff','1849':'acs','24546':'moore','32493':'twcf','24568':'jsmf','13852':'czi','26870':'wwtf'}
ids = collections.defaultdict(collections.Counter)
for line in gzip.open(f'{RAW}/crossref_grants_full.jsonl.gz','rt'):
    d = json.loads(line)
    s = members.get(d['member'])
    if not s: continue
    for p in d.get('project', []):
        for f in p.get('funding', []):
            fu = f.get('funder', {})
            for i in fu.get('id', []) or []:
                ids[s][(i.get('id'), i.get('id-type'), fu.get('name'))] += 1
def oa(path):
    req = urllib.request.Request('https://api.openalex.org/'+path, headers={'Authorization':'Bearer '+KEY} if KEY else {})
    return json.load(urllib.request.urlopen(req, timeout=60))
out = {}
for s, c in ids.items():
    out[s] = []
    for (i, t, nm), n in c.most_common():
        q = f"ids.ror:{i}" if t=='ROR' else f"ids.crossref:{i.split('/')[-1]}"
        try:
            r = oa('funders?filter='+urllib.parse.quote(q)+'&select=id,display_name,works_count')['results']
        except Exception as e:
            r = [{'id':'ERR '+str(e)[:60]}]
        out[s].append({'registry_id':i,'type':t,'name':nm,'grant_dois':n,'openalex':[(x['id'].split('/')[-1], x.get('display_name'), x.get('works_count')) for x in r]})
        print(s, n, i, nm, '->', out[s][-1]['openalex'])
json.dump(out, open(os.path.join(HERE,'data','funder_ids.json'),'w'), indent=1)
