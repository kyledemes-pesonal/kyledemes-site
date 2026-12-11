"""Who counts as "a university": the records a person should look at. Run after world.py.

  python3 checks/pool.py

The friendship, fan and twin cards compare universities, and "a university" is decided by a rule (world.is_university): typed
education in OpenAlex, not a grouping of universities, not a part of another university, not set aside by hand in settings.py.
A rule like that is right for most records and wrong for some. This prints the ones worth reading:

  1. universities in the pool whose name reads like a grouping (a system, a consortium, a federation): candidates for settings.SYSTEMS
  2. universities in the pool that have other universities over the size floor among their parts: a federation whose members
     should count in their own right (then it belongs in settings.SYSTEMS), or one university with big campuses (then leave it)
  3. education records over the floor that are left out as a part of another university, with that parent
  4. universities in the pool whose name reads like a research institute or a hospital: candidates for settings.NOT_UNIVERSITIES
  5. what settings.py sets aside today

Nothing is written to results/. The pool itself is results/world/universities_2026.csv.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *
import settings as S
from world import is_system, is_university, with_parents

GROUPING = re.compile(r'\b(system|consortium|consortia|federation|federal university system|group|alliance|network|trust|corporation|board|'
                      r'institutions of|universities|comue|association)\b', re.I)
NOT_A_UNI = re.compile(r'\b(institute|hospital|clinic|research|centre|center|laborator|academy|agency|foundation|company|museum|observatory|station)', re.I)
UNI_WORD = re.compile(r'universi|college|school|polytechni|institute of technology|hochschule|école|ecole|politecnico|instituto tecnol', re.I)

rows = oql_rows(f'get the count of works from {YEAR} where {PAPERS_OQL} by institution. Only institutions with at least {S.MIN_PAPERS} works.')
cnt = {short(r['institution id']): int(r['count']) for r in rows}
meta = with_parents(institutions(list(cnt)))
pool = {i for i, m in meta.items() if i in cnt and is_university(i, m, meta)}
print(f'{len(cnt):,} institutions with {S.MIN_PAPERS}+ papers in {YEAR}; {sum(1 for i in cnt if meta[i]["type"] == "education"):,} typed education; {len(pool):,} universities by the rule\n')

print('1. In the pool, and the name reads like a grouping')
for i in sorted(pool, key=lambda i: meta[i]['name']):
    if GROUPING.search(meta[i]['name']): print(f"   {i}  {meta[i]['name']} ({meta[i]['country']}), {cnt[i]:,} papers")

print('\n2. In the pool, with other education records over the floor among its parts')
kids = {}
for i in cnt:
    m = meta[i]
    if m['type'] != 'education': continue
    for p in m['lineage']:
        if p != i and p in pool: kids.setdefault(p, []).append(i)
for p in sorted(kids, key=lambda p: -len(kids[p])):
    names = ', '.join(sorted(meta[k]['name'] for k in kids[p])[:6]) + (' ...' if len(kids[p]) > 6 else '')
    print(f"   {p}  {meta[p]['name']} ({meta[p]['country']}): {len(kids[p])} parts over the floor: {names}")

print('\n3. Education records over the floor, left out as a part of another university')
out = []
for i in cnt:
    m = meta[i]
    if m['type'] != 'education' or i in pool or is_system(i, m) or i in S.LOOKALIKES or i in S.NOT_UNIVERSITIES: continue
    parents = [meta[p]['name'] for p in m['lineage'] if p != i and p in meta and meta[p]['type'] == 'education' and not is_system(p, meta[p])]
    out.append((m['name'], m['country'], cnt[i], '; '.join(parents)))
for name, c, k, parents in sorted(out, key=lambda r: -r[2]): print(f'   {name} ({c}), {k:,} papers: part of {parents}')

print('\n4. In the pool, and the name reads like a research institute or a hospital (and has no word for a university in it)')
for i in sorted(pool, key=lambda i: meta[i]['name']):
    nm = meta[i]['name']
    if NOT_A_UNI.search(nm) and not UNI_WORD.search(nm): print(f"   {i}  {nm} ({meta[i]['country']}), {cnt[i]:,} papers")

print('\n5. Set aside in settings.py')
for label, d in (('groupings (SYSTEMS)', S.SYSTEMS), ('not universities (NOT_UNIVERSITIES)', S.NOT_UNIVERSITIES), ('look-alike names (LOOKALIKES)', S.LOOKALIKES)):
    print(f'   {label}:')
    for i, why in d.items(): print(f"      {i}  {why}" + ('' if i in cnt else '   [under the floor this year]'))
also = sorted(meta[i]['name'] for i in cnt if meta[i]['name'].endswith(' System'))
print('   groupings by name (ending in "System"): ' + ', '.join(also))
