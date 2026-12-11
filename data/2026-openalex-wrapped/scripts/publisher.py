"""One publisher's year: every number on its cards. Run world.py first.

  python3 publisher.py csp              (a key from settings.EDITIONS)

Writes results/<name>/: summary.json (the numbers the cards print) and one CSV per card with the full table behind it.
"Papers" are articles and reviews published in the year in the publisher's journals (any journal it publishes, core list or not).
The home turf and world stage cards compare them with articles and reviews in any journal (common.IN_JOURNALS).
"""
import collections, datetime, sys
from common import *
import settings as S
from world import is_system, is_university, with_parents
from university import day_of_year, exact_or_stop, open_access, run_back, travelled


def shares_by(level, home_filter, mine_filter, floor):
    """The publisher's share of a set of papers, by topic or subfield: rows [share, id, name, in its journals, all]."""
    by = 'primary_topic.id' if level == 'topic' else 'primary_topic.subfield.id'
    everyone = {short(x['key']): (x['key_display_name'], x['count']) for x in group(home_filter, by)}
    mine = {short(x['key']): x['count'] for x in group(mine_filter, by)}
    rows = [[round(c / everyone[k][1], 5), k, everyone[k][0], c, everyone[k][1]] for k, c in mine.items() if k in everyone]
    return sorted(rows, reverse=True), [r for r in sorted(rows, reverse=True) if r[3] >= floor]


def home_turf(base, out, code):
    home = f'authorships.institutions.country_code:{code},{IN_JOURNALS},publication_year:{YEAR}'
    res = dict(country=code, min_papers=S.HOME_MIN, all_home_papers=count(home), in_your_journals=count(f'{home},{base}'))
    for level in ('topic', 'subfield'):
        every, kept = shares_by(level, home, f'{home},{base}', S.HOME_MIN)
        save_csv(f'{out}/home_turf_{level}s', ['share_of_home_papers', f'{level}_id', level, 'in_your_journals', 'all_home_papers'], every)
        res[level + 's'] = [dict(id=r[1], name=r[2], papers=r[3], all=r[4], share=r[0]) for r in kept[:6]]
    return res


def world_stage(base, out, papers):
    world = {r['topic_id']: (r['topic'], int(r['papers'])) for r in load_csv('world/topics_all_journals_2026')}
    usual = papers / load('world/totals')['world_papers_all_journals']
    mine = {short(x['key']): x['count'] for x in group(f'{base},{ARTREV},publication_year:{YEAR}', 'primary_topic.id')}
    rows = sorted(([round(c / world[t][1], 5), t, world[t][0], c, world[t][1]] for t, c in mine.items() if t in world), reverse=True)
    save_csv(f'{out}/world_stage_topics', ['share_of_world_papers', 'topic_id', 'topic', 'in_your_journals', 'world_papers'], rows)
    kept = [r for r in rows if r[3] >= S.WORLD_STAGE_MIN]
    return dict(min_papers=S.WORLD_STAGE_MIN, usual_share=usual, rows=[dict(topic_id=r[1], topic=r[2], papers=r[3], world=r[4], share=r[0], times_usual=r[0] / usual) for r in kept[:8]])


def authors(mine, out, papers, code):
    g = group(f'{mine},publication_year:{YEAR}', 'authorships.countries')
    rows = sorted(([short(x['key']).upper(), x['key_display_name'], x['count']] for x in g), key=lambda r: -r[2])
    save_csv(f'{out}/author_countries', ['country_code', 'country', 'papers'], rows)
    home = next((r[2] for r in rows if r[0] == code), 0)
    blank = count(f'{mine},publication_year:{YEAR},countries_distinct_count:0')        # papers with no country for any author: on no row
    return dict(countries=len(rows), home_share=home / papers, no_country=blank, top=[dict(code=r[0], country=r[1], papers=r[2], share=r[2] / papers) for r in rows[:6]])


def addresses(mine, out):
    """By year, how many of the publisher's papers carry any author address in OpenAlex.
    A run of years on the contributor card can only go back as far as the addresses do."""
    every = {int(r['key']): r['count'] for r in group(mine, 'publication_year') if str(r['key']).isdigit()}
    has = {int(r['key']): r['count'] for r in group(f'{mine},has_raw_affiliation_strings:true', 'publication_year') if str(r['key']).isdigit()}
    rows = [[y, every[y], has.get(y, 0), round(has.get(y, 0) / every[y], 5)] for y in sorted(every) if y <= YEAR]
    save_csv(f'{out}/addresses_by_year', ['year', 'papers', 'with_an_author_address', 'share'], rows)
    return rows


def contributors(P, base, mine, out):
    """Organizations with a paper in the publisher's journals every calendar year, counting back from this year.
    A year counts when OpenAlex has a paper with an address at the organization. Few old papers carry any address (addresses()),
    so a run is the run on record: the real one may be longer."""
    g = group(f'{mine},publication_year:{YEAR}', 'authorships.institutions.lineage', top_only=True)[:S.FRIEND_POOL]
    meta = with_parents(institutions([short(x['key']) for x in g])); rows = []
    for x in g:
        k = short(x['key']); m = meta.get(k)
        if not m or k in S.LOOKALIKES: continue
        # a university by the rule the university cards use; any other kind of organization when it is nobody's part and not a grouping
        if not (is_university(k, m, meta) if m['type'] == 'education' else (m['lineage'] == [k] and not is_system(k, m))): continue
        if len(rows) >= S.FRIEND_CHECKED: break
        yc = {int(r['key']): r['count'] for r in group(f'{mine},authorships.institutions.lineage:{k}', 'publication_year') if str(r['key']).isdigit()}
        rows.append([max(run_back(yc), S.RUN_BREAKS.get(f'{P}+{k}', 0) + 1), m['name'], m['type'], m['country'], x['count'], k])
    most = max(rows, key=lambda r: r[4])
    rows.sort(key=lambda r: (r[0], -r[4]))
    save_csv(f'{out}/contributors', ['a_paper_every_year_since', 'organization', 'type', 'country', f'papers_{YEAR}', 'institution_id'], rows)
    ad = addresses(mine, out); first = rows[0][0]; decade = [r for r in ad if first <= r[0] < first + 10]
    half = next((r[0] for k, r in enumerate(ad) if all(x[3] >= .5 for x in ad[k:])), None)       # from this year on, at least half of each year's papers carry an address
    return dict(checked=len(rows), rows=[dict(since=r[0], name=r[1], type=r[2], country=r[3], papers=r[4], id=r[5]) for r in rows[:12]],
                most_this_year=dict(name=most[1], papers=most[4], id=most[5]),
                addresses=dict(half_from=half, first_decade=f'{first}-{first + 9}', first_decade_papers=sum(r[1] for r in decade),
                               first_decade_with_address=sum(r[2] for r in decade)))


def twin(P, mine, out):
    pubs = {r['publisher_id']: r for r in load_csv('world/publishers_2026')}
    comp = collections.defaultdict(dict)
    for r in load_csv('world/publisher_subfields_2026'): comp[r['publisher_id']][r['subfield_id']] = int(r['count'])
    own = {short(x['key']): x['count'] for x in group(f'{mine},publication_year:{YEAR}', 'primary_topic.subfield.id')}
    scores = sorted(((overlap(own, c), p) for p, c in comp.items() if p != P), reverse=True)
    save_csv(f'{out}/twins', ['overlap', 'publisher', f'papers_{YEAR}', 'publisher_id'], [[round(s, 5), pubs[p]['publisher'], pubs[p]['papers'], p] for s, p in scores])
    row = lambda s, p: dict(overlap=s, name=pubs[p]['publisher'], papers=int(pubs[p]['papers']), id=p)
    return dict(pool=len(comp), others=len(scores), twin=row(*scores[0]), next=[row(s, p) for s, p in scores[1:6]], subfields=own, twin_subfields=comp[scores[0][1]])


def archive(base, out, slug):
    """The oldest works in the publisher's journals that were cited at least once this year."""
    rows, cur, seen = [], '*', 0
    while cur and len(rows) < 40 and seen < 12000:
        d = get('/works', filter=f'{base},cited_by_count:>0', sort='publication_date:asc', per_page=200, cursor=cur,
                select='id,title,publication_year,counts_by_year,cited_by_count,primary_location,doi')
        for w in d['results']:
            seen += 1
            this_year = next((c['cited_by_count'] for c in (w.get('counts_by_year') or []) if c['year'] == YEAR), 0)
            if this_year:
                k = short(w['id']); src = ((w.get('primary_location') or {}).get('source') or {}).get('display_name') or ''
                note = S.DEEP_NOTES.get(k, '' if (w.get('title') or '').strip() else 'skip: no title')
                rows.append([S.YEAR_PRINTED.get(k, w['publication_year']), (w.get('title') or '').strip(), src, this_year, w['cited_by_count'], w.get('doi') or '', k, note,
                             'yes' if k in S.DEEP_PICKS.get(slug, []) else '', w['publication_year']])
        cur = d['meta'].get('next_cursor') if d['results'] else None
    rows.sort(key=lambda r: r[0])        # by the year printed (settings.YEAR_PRINTED); the sort keeps the API's date order within a year
    save_csv(f'{out}/archive_cited', ['year', 'title', 'journal', f'citations_in_{YEAR}', 'citations_all_time', 'doi', 'openalex_id', 'editor_note', 'on_card', 'year_in_openalex'], rows)
    good = [r for r in rows if not r[7].startswith('skip')]; picks = S.DEEP_PICKS.get(slug, [])
    row = lambda r: dict(year=r[0], title=r[1], source=r[2], cited_this_year=r[3], id=r[6], doi=r[5])
    listed = [r for k in picks for r in good if r[6] == k] or good[1:5]
    return dict(looked_at=seen, oldest=row(good[0]) if good else None, more=[row(r) for r in listed])


def run(slug):
    ed = S.EDITIONS[slug]; P = ed['id']; name = ed['name']; code = ed['home_code']
    base = f'primary_location.source.publisher_lineage:{P}'; mine = f'{base},{ARTREV}'
    papers = count(f'{mine},publication_year:{YEAR}'); days = day_of_year()
    if papers < S.MIN_PAPERS: raise SystemExit(f'{name} has {papers} papers in {YEAR}; a set needs {S.MIN_PAPERS}.')
    exact_or_stop(name, base)
    journals = sorted(([x['key_display_name'], x['count'], short(x['key'])] for x in group(f'{mine},publication_year:{YEAR}', 'primary_location.source.id')), key=lambda r: -r[1])
    save_csv(f'{slug}/journals', ['journal', f'papers_{YEAR}', 'source_id'], journals)
    out = dict(id=P, name=name, year=YEAR, pulled=pulled().isoformat(), papers=papers, papers_last_year=count(f'{mine},publication_year:{YEAR - 1}'),
               journals=len(journals), days_so_far=days, minutes_per_paper=days * 1440 / papers)
    step = lambda label: print(' ', label, flush=True)
    step('home turf'); out['home_turf'] = home_turf(base, slug, code)
    step('world stage'); out['world_stage'] = world_stage(base, slug, papers)
    step('open access'); out['open'] = open_access(mine, slug)
    step('authors'); out['authors'] = authors(mine, slug, papers, code)
    step('contributors'); out['contributors'] = contributors(P, base, mine, slug)
    step('twin'); out['twin'] = twin(P, mine, slug)
    names = {s['id']: s['name'] for s in load('world/subfields')}
    save_csv(f'{slug}/subfields', ['subfield_id', 'subfield', f'papers_{YEAR}'], sorted([k, names.get(k, ''), v] for k, v in out['twin']['subfields'].items()))
    step('travelled'); out['travelled'] = travelled(f'publisher is [{name}]({P})', slug, slug)
    step('archive'); out['archive'] = archive(base, slug, slug)
    save(f'{slug}/summary', out)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    for a in sys.argv[1:]:
        print(a, flush=True); o = run(a)
        print(f"  {o['name']}: {o['papers']:,} papers in {o['journals']} journals | twin {o['twin']['twin']['name']} {o['twin']['twin']['overlap']:.0%}")
