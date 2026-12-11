"""Where a publisher's repository copies sit, and whether OpenAlex has all of them. Run after publisher.py.

  python3 checks/green_copies.py csp

A falling open access chart can mean fewer repository copies, or copies that OpenAlex has not picked up. This prints, for a person to read:
  1. the publisher's green papers by year, and how many of them have their copy in the one repository named in settings.REPOSITORY_CHECK
  2. how many of the publisher's manuscripts that repository itself lists, by the year it gives as issued
  3. for the manuscripts it lists for the last four years: whether OpenAlex shows the repository copy on the paper, by the month the copy was added,
     and what each year's open access share would be if the copies OpenAlex does not show were counted
The repository is asked through its public search API (DSpace), about one call a second, with no key. Only DOIs and dates are read from it:
no names and no titles. Nothing is saved.
"""
import collections, json, os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S

slug = sys.argv[1] if len(sys.argv) > 1 else 'csp'
ed = S.EDITIONS[slug]; rep = S.REPOSITORY_CHECK[slug]; SRC = rep['source']
mine = f"primary_location.source.publisher_lineage:{ed['id']},{ARTREV}"
oa = {int(r['year']): r for r in load_csv(f'{slug}/open_access')}
YEARS = range(YEAR - 3, YEAR + 1)


def listed(year, page=0, size=100):
    """One page of the manuscripts the repository lists for a year: (rows of doi and month added, how many in all, how many pages)."""
    url = rep['api'] + '/search/objects?' + urllib.parse.urlencode({'scope': rep['scope'], 'dsoType': 'item', 'size': size, 'page': page,
                                                                   'sort': 'dc.date.accessioned,ASC', 'f.dateIssued': f'[{year} TO {year}],equals'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'repository-check/1.0', 'Accept': 'application/json'}), timeout=90) as r:
                d = json.loads(r.read())['_embedded']['searchResult']
            break
        except Exception as e:
            err = e; time.sleep(5 * (attempt + 1))
    else:
        raise err
    rows = []
    for o in d.get('_embedded', {}).get('objects', []):
        md = o['_embedded']['indexableObject'].get('metadata', {}); first = lambda k: (md.get(k) or [{}])[0].get('value') or ''
        rows.append(dict(doi=first('dc.identifier.doi').lower().strip().replace('https://doi.org/', ''), added=first('dc.date.accessioned')[:7]))
    time.sleep(1)
    return rows, d['page']['totalElements'], d['page']['totalPages']


print(f"1. {ed['name']}: green papers by year, and those whose copy is in {rep['name']}")
for y in range(YEAR - 10, YEAR + 1):
    there = count(f'{mine},publication_year:{y},open_access.oa_status:green,locations.source.id:{SRC}')
    print(f"   {y}: {int(oa[y]['green']):>5,} green of {int(oa[y]['papers']):>5,} papers; {there:>5,} of the green ones have a copy in the repository")

print(f"2. Manuscripts {rep['name']} lists for the publisher, by the year it gives as issued")
print('   ' + '  '.join(f'{y}: {listed(y, size=1)[1]:,}' for y in range(YEAR - 10, YEAR + 1)))

print('3. Does OpenAlex show the repository copy?')
items = []
for y in YEARS:
    page, pages = 0, 1
    while page < pages:
        rows, total, pages = listed(y, page); items += rows; page += 1
dois = sorted({r['doi'] for r in items if r['doi']}); added = {r['doi']: r['added'] for r in items if r['doi']}; found = {}
for k in range(0, len(dois), 50):
    for w in get('/works', filter='doi:' + '|'.join(dois[k:k + 50]), select='id,doi,publication_year,open_access,locations', per_page=100)['results']:
        doi = (w.get('doi') or '').replace('https://doi.org/', '').lower()
        found[doi] = dict(year=w['publication_year'], status=w['open_access']['oa_status'],
                          shown=any(short(((l.get('source') or {}).get('id')) or '') == SRC for l in w.get('locations') or []))
print(f"   the repository lists {len(items):,} manuscripts for {YEARS[0]} to {YEARS[-1]}, with {len(dois):,} different DOIs; OpenAlex has the paper for {len(found):,} of them")
by_month = collections.defaultdict(lambda: [0, 0])
for doi, f in found.items(): by_month[added[doi]][0] += f['shown']; by_month[added[doi]][1] += 1
print('   by the month the copy was added to the repository (copies OpenAlex shows / copies added):')
months = sorted(by_month)
for k in range(0, len(months), 8): print('     ' + '   '.join(f'{m}: {by_month[m][0]}/{by_month[m][1]}' for m in months[k:k + 8]))
print('   by the year OpenAlex gives the paper:')
for y in YEARS:
    mss = [f for f in found.values() if f['year'] == y]; shown = sum(f['shown'] for f in mss); hidden_closed = sum(1 for f in mss if not f['shown'] and f['status'] == 'closed')
    papers = int(oa[y]['papers']); now = float(oa[y]['open_access'])
    print(f"     {y}: the repository has a manuscript for {len(mss):,} papers and OpenAlex shows {shown:,} of them. {hidden_closed:,} of the rest are closed in OpenAlex. "
          f"Open access on the card: {now:.1%}; with those {hidden_closed:,} counted: {(now * papers + hidden_closed) / papers:.1%}")
