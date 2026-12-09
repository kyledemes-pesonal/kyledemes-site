"""Per focus funder: the set of grant DOIs it registered and the award numbers in those records (raw 4 Dec downloads)."""
import gzip, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE
from common import RAW
pre2s = {f['prefix']: s for s, f in FUNDERS.items()}
out = {s: {'dois': set(), 'awards': set(), 'created': {}} for s in FUNDERS}
for line in gzip.open(f'{RAW}/crossref_grants_full.jsonl.gz', 'rt'):
    d = json.loads(line); s = pre2s.get(d['prefix'])
    if not s: continue
    doi = d['DOI'].lower(); out[s]['dois'].add(doi); out[s]['created'][doi] = d['created']['date-time'][:10]
    if d.get('award'): out[s]['awards'].add(d['award'])
for line in gzip.open(f'{RAW}/datacite_awards_full.jsonl.gz', 'rt'):
    d = json.loads(line); a = d.get('attributes', d); doi = (a.get('doi') or d.get('id')).lower()
    s = pre2s.get(doi.split('/')[0])
    if not s: continue
    out[s]['dois'].add(doi); out[s]['created'][doi] = (a.get('created') or '')[:10]
    for fr in a.get('fundingReferences') or []:
        if fr.get('awardNumber'): out[s]['awards'].add(fr['awardNumber'])
    for i in a.get('alternateIdentifiers') or []:
        if i.get('alternateIdentifier'): out[s]['awards'].add(i['alternateIdentifier'])
json.dump({s: {'dois': sorted(v['dois']), 'awards': sorted(v['awards']), 'created': v['created']} for s, v in out.items()},
          gzip.open(f'{HERE}/data/doi_records.json.gz', 'wt'))
for s, v in out.items(): print(s, len(v['dois']), len(v['awards']), list(v['awards'])[:3])
