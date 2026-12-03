"""Counts to take out of the publisher totals in publisher_counts.json so both sides of the 'where' comparison leave
out the same imprints and journals (defs.EXCLUDE_IMPRINTS, plus The Lancet journals under Elsevier).
Per population (auth_us, auth_ca) and year, articles+reviews: count per excluded imprint (by its id in the host
organization lineage) and the count in The Lancet journals (LANCET source ids, as found in the download).
-> results/imprint_counts.json {pop: {year: {imprint_id | 'lancet': n}}}"""
import json, os
from oa import get
from defs import EXCLUDE_IMPRINTS
LANCET = ['S49861241', 'S116900674', 'S4210176958', 'S70053155', 'S4210192742', 'S23772524', 'S4210194528',
          'S2531556786', 'S2529869117', 'S2530914053', 'S2898182138', 'S2764808104', 'S2531671668', 'S2898345135',
          'S2531945440', 'S4210237014', 'S4210233594', 'S4210190705', 'S4210210722', 'S4210196034', 'S4210225048',
          'S4393919553', 'S5407047382', 'S5407047385', 'S5407054332', 'S7407064652', 'S7407058418']
POPS = {'auth_us': 'authorships.countries:us', 'auth_ca': 'authorships.countries:ca'}
res = {}
for pop, f in POPS.items():
    for y in range(2014, 2027):
        base = f'type:article|review,publication_year:{y},{f}'
        out = {}
        r = get('works', filter=base + ',primary_location.source.host_organization_lineage:' + '|'.join(EXCLUDE_IMPRINTS),
                group_by='primary_location.source.host_organization_lineage', per_page=200)
        for g in r['group_by']:
            k = g['key'].rsplit('/', 1)[-1]
            if k in EXCLUDE_IMPRINTS:
                out[k] = g['count']
        out['lancet'] = get('works', filter=base + ',primary_location.source.id:' + '|'.join(LANCET), per_page=1)['meta']['count']
        res.setdefault(pop, {})[y] = out
        print(pop, y, out, flush=True)
json.dump(res, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'imprint_counts.json'), 'w'), indent=1)
