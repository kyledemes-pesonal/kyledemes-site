"""Country comparison robust to one-project dataset series: for each country's 10 largest universities (OpenAlex institutions,
type education, by works_count), datasets (type:dataset, include_xpac, machine/facility series set aside as in s11) and
articles+reviews by year; the country figure is the median university's datasets per 1,000 papers. Output: data/s12_country_univ.json"""
from concurrent.futures import ThreadPoolExecutor
from q import *
from s11_datasets_openalex import EXCL
X = dict(include_xpac='true')
NOT_EXCL = ','.join('primary_location.source.id:!' + s for s in EXCL)
Y = 'publication_year:2015-2025'
tasks, meta = [], {}
for c in 'CA US GB NL DE FR SE NO FI CH AT AU JP ES IT KR'.split():
    for inst in get('institutions', filter=f'country_code:{c},type:education', sort='works_count:desc', per_page=10)['results']:
        i = inst['id'].split('/')[-1]; meta[i] = {'country': c, 'name': inst['display_name']}
        g = f'authorships.institutions.lineage:{i}'
        tasks += [(i, 'ds', f'type:dataset,{Y},{g},{NOT_EXCL}', X), (i, 'papers', f'{BASE},{Y},{g}', {})]
def job(t):
    i, m, f, kw = t
    return i, m, by_year(f, **kw)
with ThreadPoolExecutor(3) as ex:
    for i, m, d in ex.map(job, tasks):
        meta[i][m] = d
save('s12_country_univ.json', meta)
print('done', len(meta))
