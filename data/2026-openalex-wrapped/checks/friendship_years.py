"""What a person can read behind a Longest friendship card: the years the run hangs on.

  python3 checks/friendship_years.py uvic            the universities on the card (the first 8 lines of friendships.csv)
  python3 checks/friendship_years.py uvic 12 -v      more of them, with the address text of every article in those years

A joint article is an article or review from a team of settings.SMALL_TEAM or fewer institutions. university.py counts a year for two
universities when it has more than settings.FRIEND_TRUST joint articles, or when at least one of its joint articles passes every test
in university.joint_articles(). For each university on the card this prints the years
that were read (from the start of the run by count alone up to the first busy year), how many articles each year has, how many
pass, and the flags on the ones that do not. With -v it also prints the address text matched to each university.

If you read a year that passed and find that nothing in it was written together, put it in settings.RUN_BREAKS and rerun
university.py. Nothing here is written to results/: the address text can contain people's names. (The raw API answers behind it sit in cache/ like every other answer, which is why that folder is never shipped.)
"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S
from university import JOINT, joint_articles, university_names


def main(slug, rows=8, verbose=False):
    ed = S.EDITIONS[slug]; A = ed['id']; a_name = ed['name']; joint = f'authorships.institutions.lineage:{A},{JOINT}'
    with open(os.path.join(ROOT, 'results', slug, 'friendships.csv')) as f: table = list(csv.DictReader(f))[:rows]
    names = university_names([A] + [r['institution_id'] for r in table])
    for r in table:
        B = r['institution_id']; since = int(r['together_every_year_since']); raw = int(r['since_by_count_alone'])
        yc = {int(x['key']): x['count'] for x in group(f'{joint},authorships.institutions.lineage:{B}', 'publication_year') if str(x['key']).isdigit()}
        years = [y for y in range(raw, YEAR + 1) if yc.get(y, 0) <= S.FRIEND_TRUST]
        print(f"\n{a_name} + {r['university']}: every year since {since} (by count alone: {raw}); {len(years)} years with {S.FRIEND_TRUST} joint articles or fewer")
        for y in years:
            works = joint_articles(A, names[A], B, names[B], y); good = [w for w in works if not w['flags']]
            mark = '' if good else ('   <-- does not count' if y < since else '   <-- NOTHING PASSES, yet inside the run: check settings.RUN_BREAKS')
            print(f"  {y}: {len(works)} joint articles, {len(good)} pass{mark}")
            for w in works:
                if verbose or (w['flags'] and not good):
                    print(f"      {w['id']} [{', '.join(w['flags']) or 'passes'}] {w['title'][:70]} | {w['source'][:40]}")
                    if verbose:
                        for inst, tag in ((A, 'you '), (B, 'them')):
                            for t in w['addresses'][inst][:4]: print(f"          {tag}: {t[:210]}")


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    nums = [a for a in sys.argv[2:] if a.isdigit()]
    main(sys.argv[1], int(nums[0]) if nums else 8, verbose='-v' in sys.argv)
