"""Funder's own open data vs its grant DOI records: for each funder that has both, a random sample (seed 42, 200) of
OpenAlex awards loaded from the funder's own open data (largest non-DOI registry source), and which fields they carry.
All from the OpenAlex API (key from env OPENALEX_API_KEY). Output: results/own_data_completeness.csv"""
import os, sys, json, csv, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ.get('OPENALEX_API_KEY', '')
MINTED = {'crossref_work_funders', 'europepmc_work_funders', 'datacite_work_funders', 'crossref_work.grants', 'crossref_work'}
FUNDERS = {"wellcome": ["F4320311904"], "eu": ["F4320320300", "F4320332999", "F4320334322", "F4320338335", "F4320334678", "F4320338453", "F4320338337", "F4320338438"], "doe": ["F4320306084", "F4320332359", "F4320337480", "F4320337509"], "jst": ["F4320334789"], "fct": ["F4320334779"], "fwf": ["F4320321181"], "nwo": ["F4320321800"], "frq": ["F4320331165"], "anr": ["F4320320883"], "hfsp": ["F4320320338"], "aha": ["F4320306230"], "acs": ["F4320306095"], "dff": ["F4320322928"], "moore": ["F4320306202"], "twcf": ["F4320327239"], "jsmf": ["F4320306183"], "czi": ["F4320315474"], "wwtf": ["F4320321003"], "cfi": ["F4320319952", "F4320320995"]}
def oa(path):
    req = urllib.request.Request('https://api.openalex.org/' + path, headers={'Authorization': 'Bearer ' + KEY} if KEY else {})
    return json.load(urllib.request.urlopen(req, timeout=60))
out = []
for s, ids in FUNDERS.items():
    if not ids: continue
    f = 'funder.id:' + '|'.join(x.split('/')[-1] for x in ids)
    g = oa('awards?' + urllib.parse.urlencode({'filter': f, 'group_by': 'provenance'}, safe=':|'))['group_by']
    own = [x for x in g if x['key'] not in MINTED]
    if not own: continue
    prov = max(own, key=lambda x: x['count'])
    r = oa('awards?' + urllib.parse.urlencode({'filter': f + ',provenance:' + prov['key'], 'sample': 200, 'seed': 42, 'per_page': 200,
        'select': 'id,amount,currency,start_date,end_date,lead_investigator,investigators,description,institution_awarded'}, safe=':|,'))['results']
    n = len(r)
    if not n: continue
    li = [a.get('lead_investigator') or {} for a in r]
    pct = lambda xs: round(100 * sum(map(bool, xs)) / n, 1)
    out.append(dict(funder=s, provenance=prov['key'], records=prov['count'], sampled=n,
        pct_description=pct(a.get('description') for a in r), pct_amount_with_currency=pct(a.get('amount') and a.get('currency') for a in r),
        pct_start_date=pct(a.get('start_date') for a in r), pct_end_date=pct(a.get('end_date') for a in r),
        pct_investigator=pct(bool(l) or bool(a.get('investigators')) for l, a in zip(li, r)), pct_investigator_orcid=pct(l.get('orcid') for l in li),
        pct_institution=pct(bool((l.get('affiliation') or {}).get('name')) or bool(a.get('institution_awarded')) for l, a in zip(li, r)),
        pct_institution_ror=pct(any(i.get('type') == 'ror' for i in (l.get('affiliation') or {}).get('ids') or []) for l in li)))
    print(out[-1], flush=True)
with open(f'{HERE}/results/own_data_completeness.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
