"""What a person can read behind a funder's Best vintage card: the grants that carry each year.

  python3 checks/vintage_grants.py wellcome

For the six start years with the most publications this prints the three grants named by the most publications, and for each
grant its award records in OpenAlex: title, start and end year, and where OpenAlex got the record (its provenance).
One grant can carry a year: Wellcome's best year, 2021, is led by the Wellcome Sanger Institute's five-year award.
To name such a grant on the card, put it in settings.GRANT_LABELS and rerun funder.py.

Only an award's title, number, years and provenance are read. Nothing about the people on an award is read, and nothing is saved.
"""
import collections, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S
from funder import award_links, by_start_year


def main(slug):
    ed = S.EDITIONS[slug]; F = ed['id']
    work_awards, start = award_links(F); by_year, grants, dated = by_start_year(work_awards, start)
    records = collections.defaultdict(set)                      # grant number -> its award records
    for s in work_awards:
        for i, g in s.items(): records[g].add(i)
    print(f"{ed['name']}: {len(work_awards):,} publications in {YEAR} name one of its awards; {dated:,} name one with a start year on record\n")
    for y in sorted(by_year, key=lambda y: -by_year[y])[:6]:
        print(f'{y}: {by_year[y]:,} publications')
        for g, k in grants[y].most_common(3):
            label = S.GRANT_LABELS.get(F, {}).get(g)
            print(f'   {k:>5,}  grant {g}' + (f'   [named on the card: {label}]' if label else ''))
            ids = sorted(records[g])
            for k0 in range(0, len(ids), 50):
                d = get('/awards', filter='id:' + '|'.join(ids[k0:k0 + 50]), per_page=50, select='id,display_name,funder_award_id,start_year,end_year,provenance')
                for a in d['results']:
                    print(f"            {short(a['id'])}  {a.get('funder_award_id')}  {a.get('start_year')}-{a.get('end_year')}  [{a.get('provenance')}]  {(a.get('display_name') or '')[:90]}")
    prov = collections.Counter()
    ids = sorted({i for s in work_awards for i in s if start.get(i)})
    for k0 in range(0, len(ids), 50):
        d = get('/awards', filter='id:' + '|'.join(ids[k0:k0 + 50]), per_page=50, select='id,provenance')
        prov.update(a.get('provenance') or 'none' for a in d['results'])
    print('\nAward records with a start year, by where OpenAlex got them: ' + ', '.join(f'{k} {v:,}' for k, v in prov.most_common()))


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    main(sys.argv[1])
