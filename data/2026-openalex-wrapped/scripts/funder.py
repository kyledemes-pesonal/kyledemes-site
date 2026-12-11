"""One funder's year: every number on its cards. Run world.py first.

  python3 funder.py wellcome            (a key from settings.EDITIONS)

Writes results/<name>/: summary.json (the numbers the cards print) and one CSV per card with the full table behind it.
"Publications" are works of any type published in the year that acknowledge the funder: journal articles, and also preprints,
datasets and theses (types.csv has the split). Awards come from the funder's own grant data, as OpenAlex holds it. Nothing about the people on an award is read or saved.
"""
import collections, datetime, sys
from common import *
import settings as S
from world import OWN_AWARDS, AWARD_YEARS
from university import day_of_year


def grant_number(text):
    """'220540/Z/20/A' -> '220540': several award records can share one grant number."""
    return (text or '').replace(' ', '').split('/')[0].upper()


def award_links(F):
    """([for each of this year's publications that names an award of the funder: {award id: grant number}], {award id: start year}).
    Only the award's id, number and start year are read: nothing about the people on it."""
    work_awards, cur = [], '*'
    while cur:
        d = get('/works', filter=f'awards.funder_id:{F},publication_year:{YEAR}', select='id,awards', per_page=100, cursor=cur)
        for w in d['results']:
            aw = {short(a['id']): grant_number(a.get('funder_award_id')) or short(a['id']) for a in (w.get('awards') or []) if a.get('id') and short(a.get('funder_id') or '') == F}
            if aw: work_awards.append(aw)
        cur = d['meta'].get('next_cursor') if d['results'] else None
    ids = sorted({i for s in work_awards for i in s}); start = {}
    for k in range(0, len(ids), 50):
        d = get('/awards', filter='id:' + '|'.join(ids[k:k + 50]), per_page=50, select='id,start_year')
        start.update({short(x['id']): x.get('start_year') for x in d['results']})
    return work_awards, start


def by_start_year(work_awards, start):
    """(publications by award start year, {year: Counter of grant numbers}, publications with a dated award).
    A publication that names awards from two years counts in both; one that names a grant twice counts once."""
    by_year = collections.Counter(); grants = collections.defaultdict(collections.Counter); dated = 0
    for s in work_awards:
        years = collections.defaultdict(set)
        for i, g in s.items():
            if start.get(i): years[start[i]].add(g)
        dated += bool(years)
        for y, gs in years.items():
            by_year[y] += 1
            for g in gs: grants[y][g] += 1
    return by_year, grants, dated


def vintage(F, out):
    """This year's publications linked to one of the funder's awards, by the year the award started. The start year comes from the award
    records that carry one: the funder's own grant data and the grant records it registers at Crossref.
    One large grant can carry a year, so each year also gets the count without its biggest grant (the one named by the most publications)."""
    work_awards, start = award_links(F); ids = {i for s in work_awards for i in s}
    by_year, grants, dated = by_start_year(work_awards, start)
    if not by_year:                                                              # no publication names an award with a start year: no card
        return dict(linked_to_an_award=len(work_awards), with_a_dated_award=0, awards=len(ids), best_year=None, best_count=0, by_year={})
    top = {y: grants[y].most_common(1)[0] for y in by_year}                      # (grant number, publications naming it)
    without = {y: sum(1 for s in work_awards if {g for i, g in s.items() if start.get(i) == y} - {top[y][0]}) for y in by_year}
    rows = sorted([y, by_year[y], top[y][1], without[y]] for y in by_year)
    save_csv(f'{out}/vintage', ['award_start_year', f'publications_{YEAR}', 'of_which_name_the_years_biggest_grant', 'publications_without_that_grant'], rows)
    best = max(rows, key=lambda r: r[1]); number, named = top[best[0]]; label = S.GRANT_LABELS.get(F, {}).get(number)
    others = sorted(((c, y) for y, c in by_year.items() if y != best[0]), reverse=True)       # the other years as they stand, each with its own biggest grant
    alone = without[best[0]]
    return dict(linked_to_an_award=len(work_awards), with_a_dated_award=dated, awards=len(ids), best_year=best[0], best_count=best[1], by_year={r[0]: r[1] for r in rows},
                biggest_grant=dict(publications=named, share=named / best[1], label=label, number=number if label else None, best_year_without_it=alone,
                                   rank_without_it=1 + sum(1 for c, y in others if c > alone),
                                   next_year=dict(year=others[0][1], publications=others[0][0]) if others else None,
                                   best_year_when_every_year_loses_its_biggest=max(without, key=lambda y: without[y])))


def run(slug):
    ed = S.EDITIONS[slug]; F = ed['id']; code = ed['home_code']; name = get(f'/funders/{F}', select='id,display_name')['display_name']
    tag = AWARD_YEARS.replace('-', '_')
    funders = {r['funder_id']: r for r in load_csv(f'world/funders_{tag}')}
    if F not in funders: raise SystemExit(f"{ed['name']} has fewer than {S.MIN_PAPERS} research awards starting {AWARD_YEARS} in its own grant data with a topic on them; a set needs {S.MIN_PAPERS}.")
    base = f'funders.id:{F},publication_year:{YEAR}'; pubs = count(base); days = day_of_year()
    out = dict(id=F, name=ed['name'], openalex_name=name, year=YEAR, pulled=pulled().isoformat(), publications=pubs, days_so_far=days, per_day=pubs / days, award_years=AWARD_YEARS)
    step = lambda label: print(' ', label, flush=True)

    step('vintage'); out['vintage'] = vintage(F, slug)

    step('co-funders')
    g = [x for x in group(base, 'funders.id', top_only=True) if short(x['key']) != F]
    save_csv(f'{slug}/cofunders', ['funder', 'publications_together', 'funder_id'], [[x['key_display_name'], x['count'], short(x['key'])] for x in g])
    out['cofunders'] = [dict(name=x['key_display_name'], id=short(x['key']), publications=x['count'], share=x['count'] / pubs) for x in g[:8]]

    step('open access')
    oa = {x['key']: x['count'] for x in group(base, 'open_access.oa_status')}; n = sum(oa.values())
    save_csv(f'{slug}/open_access', ['status', f'publications_{YEAR}', 'share'], [[k, oa.get(k, 0), round(oa.get(k, 0) / n, 5)] for k in ('diamond', 'gold', 'hybrid', 'green', 'bronze', 'closed')])
    out['open'] = dict(shares={k: oa.get(k, 0) / n for k in ('diamond', 'gold', 'hybrid', 'green', 'bronze', 'closed')}, free_to_read=1 - oa.get('closed', 0) / n)
    # What kind of work the publications are. A preprint, a dataset or a thesis lives in a repository, so "green" means something else for it
    # than for a journal article: the card says that most of the green share is preprints, and summary.json gives the split for articles and reviews alone.
    kinds = {short(x['key']): x['count'] for x in group(base, 'type')}
    green = {short(x['key']): x['count'] for x in group(base + ',open_access.oa_status:green', 'type')}
    save_csv(f'{slug}/types', ['type', f'publications_{YEAR}', 'of_which_green'], sorted(([k, v, green.get(k, 0)] for k, v in kinds.items()), key=lambda r: (-r[1], r[0])))
    ar = {x['key']: x['count'] for x in group(f'{base},{ARTREV}', 'open_access.oa_status')}; m = sum(ar.values())
    out['types'] = dict(articles_and_reviews=kinds.get('article', 0) + kinds.get('review', 0), preprints=kinds.get('preprint', 0), all=kinds)
    out['open'].update(green=oa.get('green', 0), green_preprints=green.get('preprint', 0), green_articles_and_reviews=green.get('article', 0) + green.get('review', 0),
                       articles_and_reviews=dict(n=m, shares={k: ar.get(k, 0) / m for k in ('diamond', 'gold', 'hybrid', 'green', 'bronze', 'closed')}, free_to_read=1 - ar.get('closed', 0) / m))

    step('reach')
    rows = sorted(([short(x['key']).upper(), x['key_display_name'], x['count']] for x in group(base, 'authorships.countries')), key=lambda r: -r[2])
    save_csv(f'{slug}/author_countries', ['country_code', 'country', 'publications'], rows)
    home_n = next((r[2] for r in rows if r[0] == code), 0); blank = count(f'{base},countries_distinct_count:0')       # publications with no country for any author
    out['reach'] = dict(countries=len(rows), home=home_n, home_share=home_n / pubs, no_country=blank, home_share_of_those_with_a_country=home_n / (pubs - blank),
                        top=[dict(code=r[0], country=r[1], publications=r[2]) for r in rows[:6]])

    step('twin')
    comp = collections.defaultdict(dict)
    for r in load_csv(f'world/funder_subfields_{tag}'): comp[r['funder_id']][r['subfield_id']] = int(r['count'])
    own = {short(x['key']): x['count'] for x in group(f'{OWN_AWARDS},funder.id:{F}', 'primary_topic.subfield.id', entity='awards')}
    scores = sorted(((overlap(own, c), f) for f, c in comp.items() if f != F), reverse=True)
    save_csv(f'{slug}/twins', ['overlap', 'funder', 'research_awards', 'funder_id'], [[round(s, 5), funders[f]['funder'], funders[f]['research_awards'], f] for s, f in scores])
    row = lambda s, f: dict(overlap=s, name=funders[f]['funder'], awards=int(funders[f]['research_awards']), id=f)
    best = scores[0][1]; back = max((overlap(comp[best], c), f) for f, c in comp.items() if f != best)
    out['twin'] = dict(pool=len(comp), others=len(scores), awards_with_a_subfield=sum(own.values()), twin=row(*scores[0]), next=[row(s, f) for s, f in scores[1:6]], mutual=back[1] == F,
                       twins_own_twin=row(*back) if back[1] != F else dict(name='you', overlap=back[0], id=F), subfields=own, twin_subfields=comp[best])
    names = {s['id']: s['name'] for s in load('world/subfields')}
    save_csv(f'{slug}/subfields', ['subfield_id', 'subfield', f'awards_{tag}'], sorted([k, names.get(k, ''), v] for k, v in own.items()))
    save(f'{slug}/summary', out)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    for a in sys.argv[1:]:
        print(a, flush=True); o = run(a)
        print(f"  {o['name']}: {o['publications']:,} publications | best vintage {o['vintage']['best_year']} | twin {o['twin']['twin']['name']} {o['twin']['twin']['overlap']:.0%}")
