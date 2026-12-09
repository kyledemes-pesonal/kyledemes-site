"""Each focus funder's known-real grant ids: OpenAlex awards that come from the funder's own data or its grant-DOI
records (not ones minted from papers' funding notes), plus the award numbers and DOI suffixes in the raw
Crossref/DataCite grant-DOI records. Writes data/registry_ids/<funder>.json.gz"""
import sys, os, json, gzip, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, oa, HERE
from concurrent.futures import ThreadPoolExecutor
MINTED = {'crossref_work_funders','europepmc_work_funders','datacite_work_funders','crossref_work.grants'}
os.makedirs(f'{HERE}/data/registry_ids', exist_ok=True)
def pull(s):
    f = FUNDERS[s]; out = []; cursor = '*'
    while cursor:
        r = oa('awards?' + urllib.parse.urlencode({'filter': 'funder.id:' + '|'.join(f['oa']), 'per_page': 200, 'cursor': cursor,
               'select': 'id,funder_award_id,alternate_funder_award_ids,provenance,doi,start_year'}))
        if not r: print('FAIL', s, len(out)); break
        out += r['results']; cursor = r['meta'].get('next_cursor')
        if not r['results']: break
    reg = [a for a in out if a.get('provenance') not in MINTED]
    json.dump({'all': len(out), 'registry': reg}, gzip.open(f'{HERE}/data/registry_ids/{s}.json.gz', 'wt'))
    return s, len(out), len(reg)
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(pull, FUNDERS): print(*r, flush=True)
