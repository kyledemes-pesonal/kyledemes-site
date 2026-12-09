"""All from OpenAlex. For each focus funder and year: its articles/reviews, how many OpenAlex has full text for, and how
many of those contain the funder's grant-DOI prefix anywhere in the full text (fulltext.search). Complete counts."""
import sys, os, csv, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE, oa
from concurrent.futures import ThreadPoolExecutor
# funder-owned publishing platforms (Wellcome Open Research, Open Research Europe, HRB, Gates Open Research, F1000Research)
PLATFORMS = ['S4210218052', 'S4210238080', 'S4210186582', 'S4210224510', 'S4210239046']
NOPLAT = ''.join(f',primary_location.source.id:!{p}' for p in PLATFORMS)
YEARS = range(2014, 2027)
def count(flt):
    r = oa('works?' + urllib.parse.urlencode({'filter': flt, 'per_page': 1, 'select': 'id'}, safe=':,|"'))
    return r['meta']['count'] if r else None
def row(fy):
    s, y = fy; f = FUNDERS[s]
    base = f"funders.id:{'|'.join(f['oa'])},publication_year:{y},type:article|review"
    return dict(funder=s, year=y, works=count(base), with_fulltext=count(base + ',has_fulltext:true'),
                fulltext_has_grant_doi_prefix=count(base + f',has_fulltext:true,fulltext.search:{f["prefix"]}'),
                with_fulltext_excl_platforms=count(base + NOPLAT + ',has_fulltext:true'),
                grant_doi_excl_platforms=count(base + NOPLAT + f',has_fulltext:true,fulltext.search:{f["prefix"]}'))
with ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(row, [(s, y) for s in FUNDERS for y in YEARS]))
for r in rows:
    r['pct_excl_platforms'] = round(100 * r['grant_doi_excl_platforms'] / r['with_fulltext_excl_platforms'], 2) if r['with_fulltext_excl_platforms'] else None
    r['pct_fulltext_with_grant_doi'] = round(100 * r['fulltext_has_grant_doi_prefix'] / r['with_fulltext'], 2) if r['with_fulltext'] else None
with open(f'{HERE}/results/oa_grant_doi_in_fulltext_by_year.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('funder'.ljust(9), ' '.join(str(y)[2:].rjust(6) for y in YEARS))
for s in FUNDERS:
    print(s.ljust(9), ' '.join(str(r['pct_fulltext_with_grant_doi']).rjust(6) for r in rows if r['funder'] == s))
print('excluding funder platforms')
for s in FUNDERS:
    print(s.ljust(9), ' '.join(str(r['pct_excl_platforms']).rjust(6) for r in rows if r['funder'] == s))
print('fulltext coverage 2025:', {r['funder']: f"{r['with_fulltext']}/{r['works']}" for r in rows if r['year'] == 2025})
