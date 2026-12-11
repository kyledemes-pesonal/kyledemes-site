"""Hand check of every university named on a fan card.

  python3 checks/named_fans.py uvic ubc

For each one this prints, for a person to read:
  - the share on the card, and the same share with joint work counted (the ceiling), so the part that joint work played is plain
  - the address text most often matched to the record on its papers this year: is the record really that university?
  - the subfields of the work it cites: is this a real line of reading, or a handful of papers?

Nothing is written to results/: address text can contain people's names. (The raw API answers behind it sit in cache/ like every other answer, which is why that folder is never shipped.)
"""
import collections, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S

for slug in sys.argv[1:]:
    o = load(f'{slug}/summary'); I = o['id']; f = o['fans']; name = o['name']
    named = f['abroad'][:3] + f['home'][:3] + ([f['secret_admirer']] if f.get('secret_admirer') else [])
    small = f'institutions count is at most {S.SMALL_TEAM}'; you = f'[{name}]({I})'
    print('=' * 10, name)
    for r in named:
        k = r['id']; filt = f"authorships.institutions.lineage:{k},publication_year:{YEAR},{PAPERS},institutions_distinct_count:<{S.SMALL_TEAM + 1}"
        d = get('/works', filter=filt, per_page=50, select='id,authorships')
        strings = collections.Counter()
        for w in d['results']:
            for au in w['authorships']:
                if any(short(i['id']) == k or k in [short(l) for l in i.get('lineage') or []] for i in au.get('institutions') or []):
                    for s in au.get('raw_affiliation_strings') or []: strings[s[:70]] += 1
        print(f"\n{r['name']} ({r['country']}): {r['citing']} of {r['papers']} = {r['share']:.1%} on the card; with joint work counted {r['ceiling']} = {r['ceiling'] / r['papers']:.1%}")
        print(f"   address text on 50 of its papers ({count(filt):,} small-team papers in {YEAR}):")
        for s, n in strings.most_common(4): print('     ', n, '|', s)
        them = f"[{r['name'].translate(str.maketrans('[]()', '    '))}]({k})"
        q = (f"get the count of works where institution is {you} and published since {S.FAN_CITED_SINCE} and {small} and institution is not {them} and it's cited by a work in the set "
             f"(works where year is {YEAR} and {PAPERS_OQL} and {small} and institution is {them} and institution is not {you}) by subfield")
        try:
            rows = sorted(oql_rows(q), key=lambda x: -int(x['count']))
            print(f"   {name} work it cites ({oql(q.rsplit(' by ', 1)[0])['meta'].get('count')} works), by subfield: "
                  + ', '.join(f"{x.get('subfield')} {x['count']}" for x in rows[:5]))
        except (RuntimeError, SystemExit) as e:
            print('   the subfields of the cited work could not be listed:', str(e)[:160])
