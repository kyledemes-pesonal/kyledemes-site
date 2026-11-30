"""Datasets (OpenAlex type:dataset, include_xpac=true) linked to a country's or a Canadian university's institutions, by year.
Machine-made, facility and agency series set aside (EXCL). GEN = four international general repositories.
Per-1,000-paper rates use articles+reviews (default corpus). Output: data/s11_datasets.json"""
from concurrent.futures import ThreadPoolExecutor
from q import *
X = dict(include_xpac='true')
EXCL = {'S7407051155': 'PNNL repository (DOE)', 'S4306402487': 'OSTI (DOE)', 'S7407052672': 'NIFS (Japan fusion)',
        'S7407053564': 'Straininfo', 'S4398183272': 'GBIF', 'S7407051774': 'Institut Laue-Langevin',
        'S7407051764': 'ESRF', 'S7407051892': 'JPL Data', 'S7407051836': 'NSF SAGE seismology',
        'S7407053212': 'USGS DOI tool', 'S7407052439': 'Austrian survey agency (BEV)'}
GEN = 'S4306400562|S4377196282|S7407051161|S4377196806'   # Zenodo, Figshare, Dryad, Harvard Dataverse
NOT_EXCL = ','.join('primary_location.source.id:!' + s for s in EXCL)
Y = 'publication_year:2015-2025'
if __name__ == '__main__':
    COUNTRIES = 'CA US GB NL DE FR SE NO FI CH AT AU JP ES IT KR'.split()
    if __name__ != "__main__":
        pass
    tasks = []
    for c in COUNTRIES:
        g = f'institutions.country_code:{c}'
        tasks += [('country', c, 'ds', f'type:dataset,{Y},{g},{NOT_EXCL}', X), ('country', c, 'ds_gen', f'type:dataset,{Y},{g},primary_location.source.id:{GEN}', X),
                  ('country', c, 'papers', f'{BASE},{Y},{g}', {})]
    insts = get('institutions', filter='country_code:CA,type:education', sort='works_count:desc', per_page=25)['results']
    names = {}
    for inst in insts:
        i = inst['id'].split('/')[-1]; names[i] = inst['display_name']
        g = f'authorships.institutions.lineage:{i}'
        tasks += [('inst', i, 'ds', f'type:dataset,{Y},{g},{NOT_EXCL}', X), ('inst', i, 'ds_gen', f'type:dataset,{Y},{g},primary_location.source.id:{GEN}', X),
                  ('inst', i, 'ds_borealis', f'type:dataset,{Y},{g},primary_location.source.id:S7407052304', X), ('inst', i, 'papers', f'{BASE},{Y},{g}', {})]
    def job(t):
        kind, k, m, f, kw = t
        return kind, k, m, by_year(f, **kw)
    out = {'country': {}, 'inst': {}, 'names': names, 'excluded_sources': EXCL, 'general': GEN}
    with ThreadPoolExecutor(3) as ex:
        for kind, k, m, d in ex.map(job, tasks):
            out[kind].setdefault(k, {})[m] = d
    # Canada by source, 2021-2025, excluded series kept for transparency
    out['ca_sources_2021_2025'] = group(f'type:dataset,publication_year:2021-2025,institutions.country_code:CA', 'primary_location.source.id', **X)[:25]
    out['ca_no_inst_borealis'] = by_year('type:dataset,publication_year:2015-2025,primary_location.source.id:S7407052304,institutions.id:null', **X)
    save('s11_datasets.json', out)
    print('done')
