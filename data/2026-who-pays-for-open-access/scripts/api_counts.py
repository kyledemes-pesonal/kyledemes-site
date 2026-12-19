"""Headline counts straight from the OpenAlex API (count and group_by calls), each saved with its filter and a
keyless browser-checkable URL. These are the numbers the paged records (analyze.py) are validated against.
Output: api_counts.json, urls.txt     Run: python3 api_counts.py"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get, url
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {'run_at': datetime.datetime.now().isoformat(timespec='seconds'), 'checks': {}}


def count(name, f):
    try:
        n = get('works', filter=f, per_page=1)['meta']['count']
    except Exception as e:
        OUT['checks'][name] = {'filter': f, 'error': str(e)[:200], 'url': url('works', filter=f)}
        print(name, 'ERROR', e, flush=True)
        return None
    OUT['checks'][name] = {'filter': f, 'count': n, 'url': url('works', filter=f)}
    print(f'{name:60s} {n:>9,}', flush=True)
    return n


def group(name, f, g):
    try:
        d = get('works', filter=f, group_by=g)
    except Exception as e:
        OUT['checks'][name] = {'filter': f, 'group_by': g, 'error': str(e)[:200], 'url': url('works', filter=f, group_by=g)}
        print(name, 'ERROR', e, flush=True)
        return []
    rows = [[str(x['key']).split('/')[-1], x.get('key_display_name'), x['count']] for x in d['group_by']]
    OUT['checks'][name] = {'filter': f, 'group_by': g, 'groups': rows, 'url': url('works', filter=f, group_by=g),
                           'meta_count': d['meta'].get('count'), 'groups_count': d['meta'].get('groups_count')}
    print(name, rows[:12], flush=True)
    return rows


DOM = {'1': 'Life Sciences', '2': 'Social Sciences', '3': 'Physical Sciences', '4': 'Health Sciences', 'null': 'no domain'}
for y in (2024, 2025):
    CA = f'type:article|review,authorships.countries:CA,publication_year:{y}'
    # Q1 counts by domain
    count(f'Q1_{y}_total', CA)
    group(f'Q1_{y}_by_domain', CA, 'primary_topic.domain.id')
    count(f'Q1_{y}_no_domain', CA + ',primary_topic.domain.id:null')
    count(f'Q1_{y}_with_corresponding_flag', CA + ',authorships.is_corresponding:true')
    # Q2 oa_status by domain
    group(f'Q2_{y}_oa_status_all', CA, 'open_access.oa_status')
    for d in DOM:
        group(f'Q2_{y}_oa_status_domain_{d}', CA + f',primary_topic.domain.id:{d}', 'open_access.oa_status')
    for d in DOM:
        count(f'Q2_{y}_diamond_in_doaj_domain_{d}', CA + f',primary_topic.domain.id:{d},open_access.oa_status:diamond,primary_location.source.is_in_doaj:true')
    # Q3 support: works with a list price / paid value, by domain (any Canadian author)
    for d in DOM:
        count(f'Q3_{y}_gold_hybrid_domain_{d}', CA + f',primary_topic.domain.id:{d},open_access.oa_status:gold|hybrid')
        count(f'Q3_{y}_gold_hybrid_with_apc_list_domain_{d}', CA + f',primary_topic.domain.id:{d},open_access.oa_status:gold|hybrid,apc_list.value:>0')
    count(f'Q3_{y}_any_with_apc_list', CA + ',apc_list.value:>0')
    count(f'Q3_{y}_any_with_apc_paid', CA + ',apc_paid.value:>0')
    # Q4 Canadian-based venues
    CAS = CA + ',primary_location.source.country_code:CA'
    count(f'Q4_{y}_in_CA_sources', CAS)
    count(f'Q4_{y}_in_CA_journals', CAS + ',primary_location.source.type:journal')
    group(f'Q4_{y}_in_CA_journals_by_domain', CAS + ',primary_location.source.type:journal', 'primary_topic.domain.id')
    group(f'Q4_{y}_in_CA_sources_by_source_type', CAS, 'primary_location.source.type')
    group(f'Q4_{y}_in_CA_sources_by_domain', CAS, 'primary_topic.domain.id')
    group(f'Q4_{y}_in_CA_sources_oa_status', CAS, 'open_access.oa_status')
    for d in DOM:
        group(f'Q4_{y}_in_CA_sources_domain_{d}_by_publisher_lineage', CAS + f',primary_topic.domain.id:{d}',
              'primary_location.source.publisher_lineage')
        count(f'Q4_{y}_in_CA_sources_domain_{d}_erudit_doi', CAS + f',primary_topic.domain.id:{d},doi_starts_with:10.7202')
    count(f'Q4_{y}_erudit_doi_all_CA_authored', CA + ',doi_starts_with:10.7202')
    count(f'Q4_{y}_erudit_doi_CA_authored_in_CA_sources', CA + ',doi_starts_with:10.7202,primary_location.source.country_code:CA')
    # (group_by=primary_location.source.country_code is not supported by the API: HTTP 400)
    # all 2024 works (any author country) in CA-based sources
    count(f'Q5_{y}_all_works_in_CA_sources', f'type:article|review,publication_year:{y},primary_location.source.country_code:CA')
    group(f'Q5_{y}_all_works_in_CA_sources_by_domain', f'type:article|review,publication_year:{y},primary_location.source.country_code:CA', 'primary_topic.domain.id')
    group(f'Q5_{y}_all_works_in_CA_sources_oa_status', f'type:article|review,publication_year:{y},primary_location.source.country_code:CA', 'open_access.oa_status')

# Q6 CSP
for y in (2024, 2025):
    C = f'type:article|review,publication_year:{y},primary_location.source.publisher_lineage:P4310312929'
    count(f'Q6_csp_{y}_all', C)
    group(f'Q6_csp_{y}_by_domain', C, 'primary_topic.domain.id')
    group(f'Q6_csp_{y}_by_source', C, 'primary_location.source.id')
    count(f'Q6_csp_{y}_CA_authored', C + ',authorships.countries:CA')
    group(f'Q6_csp_{y}_CA_authored_by_domain', C + ',authorships.countries:CA', 'primary_topic.domain.id')
    group(f'Q6_csp_{y}_health_by_source', C + ',primary_topic.domain.id:4', 'primary_location.source.id')
# merged id check
count('Q6_csp_2025_P4310313060_only', 'type:article|review,publication_year:2025,primary_location.source.publisher_lineage:P4310313060')

# Q7 Erudit
E = 'type:article|review,publication_year:2024,doi_starts_with:10.7202'
count('Q7_erudit_2024_all', E)
group('Q7_erudit_2024_all_by_domain', E, 'primary_topic.domain.id')
count('Q7_erudit_2024_CA', E + ',authorships.countries:CA')
group('Q7_erudit_2024_CA_by_domain', E + ',authorships.countries:CA', 'primary_topic.domain.id')
group('Q7_erudit_2024_CA_oa_status', E + ',authorships.countries:CA', 'open_access.oa_status')
group('Q7_erudit_2024_all_by_publisher_lineage', E, 'primary_location.source.publisher_lineage')

json.dump(OUT, open(os.path.join(HERE, 'api_counts.json'), 'w'), indent=1)
with open(os.path.join(HERE, 'urls.txt'), 'w') as fh:
    for k, v in OUT['checks'].items():
        fh.write(f"{k}\t{v.get('count', '')}\t{v['url']}\n")
print('wrote api_counts.json and urls.txt')
