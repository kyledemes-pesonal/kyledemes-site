"""Articles + reviews per publisher per year, for several populations: all works, works with a known corresponding
institution, and works co-authored from each comparison country. Publishers: the list in first_look.PUBS
(matched anywhere in the host-organization lineage). Also the all-publisher total per population and year.
-> results/publisher_counts.json  {pop: {year: {publisher_id or '_total': count}}}
Note: group_by pages through keys in id order, so filter to the publishers first (one page each)."""
import json, os
from concurrent.futures import ThreadPoolExecutor
from oa import get
from first_look import PUBS
YEARS = range(2014, 2027)
POPS = {'all': '', 'corr_known': ',corresponding_institution_ids:!null'}
for c in ['ca', 'us', 'gb', 'au', 'de', 'nl', 'se', 'fr', 'ch', 'jp', 'cn', 'in', 'br']:
    POPS['auth_' + c] = f',authorships.countries:{c}'
IDS = list(PUBS)
def run(job):
    pop, y = job
    flt = f'type:article|review,publication_year:{y}' + POPS[pop]
    out = {'_total': get('works', filter=flt, per_page=1)['meta']['count']}
    for i in range(0, len(IDS), 50):
        r = get('works', filter=flt + ',primary_location.source.host_organization_lineage:' + '|'.join(IDS[i:i + 50]),
                group_by='primary_location.source.host_organization_lineage', per_page=200)
        for g in r['group_by']:
            k = g['key'].rsplit('/', 1)[-1]
            if k in PUBS:
                out[k] = g['count']
    return pop, y, out
res = {}
with ThreadPoolExecutor(6) as ex:
    for pop, y, out in ex.map(run, [(p, y) for p in POPS for y in YEARS]):
        res.setdefault(pop, {})[y] = out
json.dump(res, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'publisher_counts.json'), 'w'))
print('ok', sum(len(v) for v in res.values()))
