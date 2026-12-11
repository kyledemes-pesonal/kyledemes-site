"""The numbers behind the traps listed in MANIFEST.md. Run after the four sets are built.

  python3 checks/traps.py

Prints, for a person to read:
  1. look-alike names: how many of a record's works this year also carry the university it is confused with
  2. big teams: papers on a topic, and how many of them come from teams of SMALL_TEAM or fewer institutions
  3. friendships by count alone: the run for UVic and UBC counting any kind of work, and the one work that holds 1972 together
  4. fans that are not universities: the biggest "fans" of UBC before the university rule is applied, and how much of a neighbour's
     score is joint work
  5. a publisher's early records: papers a year, how many carry any address text, and the early years with a paper from the organization
     with the longest run
  6. a list that is a sample: what the API says when asked for everything a year of UBC's papers cite
  7. a topic that rises everywhere: each university's rising topic in the whole world's papers
  8. a journal with no record: this year's works under a publisher's DOI prefix that OpenAlex has not tied to a journal
Nothing is written to results/.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S
from world import is_university, with_parents

UVIC, UBC = S.EDITIONS['uvic']['id'], S.EDITIONS['ubc']['id']
at = lambda i: f'authorships.institutions.lineage:{i}'

print('1. Look-alike names')
for a, other, label in (('I71270174', UVIC, 'the University of Victoria'), ('I4210096394', 'I204722609', "Queen's University (Kingston)")):
    m = institutions([a])[a]; n = count(f'{at(a)},publication_year:{YEAR}'); both = count(f'{at(a)},{at(other)},publication_year:{YEAR}')
    print(f"   {m['name']} ({a}, {m['country']}): {n:,} works in {YEAR}; {both:,} of them also carry {label}")

print('2. Big teams')
for inst, label, topic in ((UVIC, 'UVic', 'Particle physics theoretical and experimental studies'), (UBC, 'UBC', 'Galaxies: Formation, Evolution, Phenomena')):
    for y in (YEAR - 1, YEAR):
        t = next(x for x in group(f'{at(inst)},publication_year:{y},{PAPERS}', 'primary_topic.id') if x['key_display_name'] == topic)
        small = count(f"{at(inst)},publication_year:{y},{PAPERS},primary_topic.id:{short(t['key'])},institutions_distinct_count:<{S.SMALL_TEAM + 1}")
        print(f"   {label}, {topic}, {y}: {t['count']} papers, {small} from teams of {S.SMALL_TEAM} or fewer institutions")

print('3. Friendships by count alone (any kind of work)')
yc = {int(r['key']): r['count'] for r in group(f'{at(UVIC)},{at(UBC)}', 'publication_year') if str(r['key']).isdigit()}
y = YEAR
while yc.get(y - 1, 0) > 0: y -= 1
print(f'   UVic and UBC share a work every year since {y}. Works in 1972: {yc.get(1972, 0)}')
for w in get('/works', filter=f'{at(UVIC)},{at(UBC)},publication_year:1972', select='id,title,type,authorships,institutions_distinct_count', per_page=5)['results']:
    print(f"      {short(w['id'])}: \"{w['title']}\", type {w['type']}, {len(w['authorships'])} people listed as authors, {w['institutions_distinct_count']} institutions")

print('4. The biggest "fans" of UBC among every kind of institution (papers with no UBC author that cite UBC work; joint work still counted)')
o = load('ubc/summary')['fans']; citing = {short(r['institution id']): int(r['count']) for r in oql_rows(o['query'])}
denom = {r['institution_id']: int(r['papers']) for r in load_csv('world/small_team_papers_2026')}
rows = sorted(((c / denom[k], k, c) for k, c in citing.items() if denom.get(k, 0) >= S.FAN_MIN_PAPERS and k != UBC), reverse=True)[:8]
meta = with_parents(institutions([k for _, k, _ in rows]))
for s, k, c in rows:
    m = meta[k]; print(f"   {s:.1%}  {c} of {denom[k]}  {m['name']} ({m['country']}, type {m['type']}, {'a university by the rule' if is_university(k, m, meta) else 'not a university by the rule'})")
print('   How much of a score is joint work (fans.csv: the share on the card, and the ceiling before work the two wrote together is left out):')
for slug in ('uvic', 'ubc'):
    for r in load_csv(f'{slug}/fans')[:400]:
        if r['share_of_its_papers_citing_you'] and r['university'] in ('University of Northern British Columbia', 'Simon Fraser University', 'University of Victoria', 'University of British Columbia'):
            print(f"      {slug}: {r['university']}: {r['papers_citing_you']} of {r['its_papers']} = {float(r['share_of_its_papers_citing_you']):.1%}; "
                  f"with joint work counted {r['ceiling_before_joint_work_you_wrote_is_left_out']} = {int(r['ceiling_before_joint_work_you_wrote_is_left_out']) / int(r['its_papers']):.1%}")

print("5. Canadian Science Publishing's papers by year, and those with any address text")
mine = f"primary_location.source.publisher_lineage:{S.EDITIONS['csp']['id']},{ARTREV}"
every = {int(r['key']): r['count'] for r in group(mine, 'publication_year') if str(r['key']).isdigit()}
addr = {int(r['key']): r['count'] for r in group(mine + ',has_raw_affiliation_strings:true', 'publication_year') if str(r['key']).isdigit()}
print('   ' + '  '.join(f'{y}: {addr.get(y, 0)}/{every.get(y, 0)}' for y in range(1944, 1958)))
early = [y for y in every if y < 1951]
print(f"   before 1951: {sum(addr.get(y, 0) for y in early):,} of {sum(every[y] for y in early):,} papers carry address text. Years with any: "
      + ', '.join(f'{y} ({addr[y]})' for y in sorted(addr) if y < 1951))
ubc = {int(r['key']): r['count'] for r in group(f'{mine},{at(UBC)}', 'publication_year') if str(r['key']).isdigit()}
print('   papers with a UBC author in its journals, by year, before 1956: ' + ', '.join(f'{y} ({ubc[y]})' for y in sorted(ubc) if y < 1956))

print('6. A list that is a sample')
q = (f"get works before {S.DEEP_BEFORE} where it's cited by a work in the set (works where institution is [University of British Columbia]({UBC}) "
     f"and published from {YEAR}-01-01 through {YEAR}-12-31 and {PAPERS_OQL}), oldest first")
try:
    d = oql(q, tries=2, per_page=5, page=1); m = d['meta']
    print(f"   approximate: {m.get('approximate')}; count {m.get('count')}; {(m.get('estimate') or {}).get('message', '')}")
    print('   oldest in this answer:', [w.get('publication_year') for w in d['results']])
except RuntimeError as e:
    print('   the API refused the whole-year query:', str(e)[:200])

print('7. A topic that rises everywhere')
for slug in ('uvic', 'ubc'):
    o = load(f'{slug}/summary'); r = o['rising'].get('top')
    if not r or not r.get('world_series'): continue
    mine = {int(y): v for y, v in r['series'].items()}; world = {int(y): v for y, v in r['world_series'].items()}
    print(f"   {S.EDITIONS[slug]['short']}, {r['topic']}:")
    print('      ' + '  '.join(f'{y}: {mine[y]} of {world[y]:,} ({mine[y] / world[y]:.1%})' for y in sorted(mine)))

print('8. A journal with no record')
P = S.EDITIONS['csp']['id']; prefix = '10.1139/ces-'       # Contaminants, Environment, and Society: the publisher's 24th journal, new in 2026
try:
    ws = get('/works', filter=f'doi_starts_with:{prefix},publication_year:{YEAR}', per_page=50, select='id,type,primary_location')['results']
    src = [((w.get('primary_location') or {}).get('source') or {}).get('display_name') for w in ws]
    print(f"   {len(ws)} works in {YEAR} with a DOI starting {prefix}; {sum(1 for x in src if x)} are tied to a journal record. "
          f"The publisher's set counts papers by journal record, so the others are outside it.")
except RuntimeError as e:
    print('   the DOI-prefix filter was refused:', str(e)[:160])
