"""Does Canada's open (and data-sharing) share lean on its international collaborations? Splits Canadian articles/reviews into
Canadian-only (countries_distinct_count:1) and international papers, and international papers by co-author country (US) and by
foreign funders with strong open access rules (NIH incl. institutes; European Commission/ERC; UKRI and councils; Wellcome; Gates).
Same split for the 16 high-income countries. OA = oa_status by year (group_by publication_year,oa_status); data = share of
papers with searchable full text that name a repository (s1_panel_v3 any_repo). Output: data/s9_domestic.json"""
from concurrent.futures import ThreadPoolExecutor
from q import *
from s1_panel_v3 import MEASURES, FUNDERS, TRI
YEARS = BASE + ',publication_year:2012-2025'
FOREIGN = '|'.join([FUNDERS['NIH'], FUNDERS['European Commission'], FUNDERS['ERC'], FUNDERS['UKRI and councils'], 'F4320311904', 'F4320306137'])
neg = lambda ids: ','.join('funders.id:!' + i for i in ids.split('|'))
CA = 'institutions.country_code:CA'
G = {
 'CA all': CA, 'CA only': CA + ',countries_distinct_count:1', 'CA international': CA + ',countries_distinct_count:>1',
 'CA with US co-author': CA + ',institutions.country_code:US',
 'CA international, no US': CA + ',countries_distinct_count:>1,institutions.country_code:!US',
 'CA with NIH funding': CA + ',funders.id:' + FUNDERS['NIH'],
 'CA with foreign mandate funder': CA + ',funders.id:' + FOREIGN,
 'CA international, no foreign mandate funder': CA + ',countries_distinct_count:>1,' + neg(FOREIGN),
 'CA only, tri-agency': CA + ',countries_distinct_count:1,funders.id:' + TRI,
 'CA international, tri-agency': CA + ',countries_distinct_count:>1,funders.id:' + TRI,
 'CA only, not tri-agency': CA + ',countries_distinct_count:1,' + neg(TRI),
}
for c in 'US GB NL DE FR SE NO FI CH AT AU JP ES IT KR'.split():
    G[c + ' only'] = f'institutions.country_code:{c},countries_distinct_count:1'
    G[c + ' international'] = f'institutions.country_code:{c},countries_distinct_count:>1'
    G[c + ' all'] = f'institutions.country_code:{c}'
def job(a):
    name, kind = a
    f = YEARS + ',' + G[name]
    if kind == 'oa':
        out = {}
        for g in get('works', filter=f, group_by='publication_year,oa_status')['group_by']:
            out[g['key']] = {s['key']: s['count'] for s in g['groups']}
        return name, kind, out
    if kind == 'ft_n': return name, kind, by_year(f + ',has_fulltext:true')
    return name, kind, by_year(f + ',has_fulltext:true,' + MEASURES['any_repo'])
tasks = [(n, k) for n in G for k in ('oa', 'ft_n', 'ft_repo')]
out = {}
with ThreadPoolExecutor(3) as ex:
    for name, kind, d in ex.map(job, tasks):
        out.setdefault(name, {})[kind] = d
save('s9_domestic.json', out)
print('done', len(out))
