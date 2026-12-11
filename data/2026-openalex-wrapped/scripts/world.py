"""World baselines the cards compare against. Run this first (about ten minutes the first time; every answer is cached).

  python3 world.py

Writes results/world/:
  subfields.json                  the OpenAlex subfields with their fields (the order of the "spectrum" charts)
  totals.json                     world papers in 2026, and the pull date
  topics_2026.csv                 world papers by topic (papers = articles and reviews in CWTS core journals)
  topics_all_journals_2026.csv    world articles and reviews by topic, in any journal, core list or not (publishers are compared against this)
  universities_2026.csv           universities with at least 500 papers in 2026: the pool a research twin is drawn from
  university_subfields_2026.csv   each of those universities' papers by subfield
  small_team_papers_2026.csv      every institution's 2026 papers with 15 or fewer institutions on them (the fan cards' denominators)
  publishers_2026.csv             publishers with at least 500 articles and reviews in 2026: the pool for a publisher's twin
  publisher_subfields_2026.csv    each of those publishers' articles and reviews by subfield
  funders_2022_2026.csv           funders with at least 500 research awards starting 2022 to 2026 in their own grant data that carry a topic
  funder_subfields_2022_2026.csv  each of those funders' awards by subfield
"""
import datetime, sys
from concurrent.futures import ThreadPoolExecutor
from common import *
import settings as S

MIN_PAPERS = S.MIN_PAPERS


def is_system(i, m):
    """A grouping of universities: a federation, a state system, a governing board (settings.SYSTEMS, or a name ending in "System")."""
    return i in S.SYSTEMS or m['name'].endswith(' System')


def with_parents(meta):
    """meta ({id: record} from institutions()) with the record of every parent added, so that is_university can look at them."""
    tried = set()
    while True:
        missing = {p for m in meta.values() for p in m['lineage']} - set(meta) - tried
        if not missing: return meta
        tried |= missing; meta.update(institutions(sorted(missing)))


def is_university(i, m, meta):
    """An organization OpenAlex types as education that is not a grouping of universities, not a record set aside by hand
    (settings.LOOKALIKES, settings.NOT_UNIVERSITIES), and not a part of another university.

    A record with a parent still counts when no parent is a university itself: University College London (its parent, the
    University of London, is a federation), ETH Zurich (a government board), the University of Science and Technology of China
    (an academy). A campus, a college or a medical school of a university does not count: its papers are the university's.
    meta must hold the parents' records (with_parents)."""
    if m['type'] != 'education' or is_system(i, m) or i in S.LOOKALIKES or i in S.NOT_UNIVERSITIES: return False
    parents = [dict(meta[p], id=p) for p in m['lineage'] if p != i and p in meta]
    return not any(p['type'] == 'education' and not is_system(p['id'], p) for p in parents)


def subfields():
    out = []
    for page in (1, 2):
        d = get('/subfields', per_page=200, page=page, select='id,display_name,field')
        out += [dict(id=short(x['id']), name=x['display_name'], field=short(x['field']['id']), field_name=x['field']['display_name']) for x in d['results']]
    out.sort(key=lambda s: s['id'])
    save('world/subfields', out); return out


def topics():
    g = group(f'publication_year:{YEAR},{PAPERS}', 'primary_topic.id')
    save_csv('world/topics_2026', ['topic_id', 'topic', 'papers'], [[short(x['key']), x['key_display_name'], x['count']] for x in g])
    return g


def universities():
    rows = oql_rows(f'get the count of works from {YEAR} where {PAPERS_OQL} by institution. Only institutions with at least {MIN_PAPERS} works.')
    cnt = {short(r['institution id']): int(r['count']) for r in rows}
    meta = with_parents(institutions(list(cnt)))
    uni = [(i, m['name'], m['country'], cnt[i]) for i, m in meta.items() if i in cnt and is_university(i, m, meta)]
    uni.sort(key=lambda r: (r[1], r[0]))         # by name: this is a pool, not a ranking
    save_csv('world/universities_2026', ['institution_id', 'institution', 'country', 'papers'], uni)
    return uni, len(cnt)


def university_subfields(uni):
    def one(u):
        g = group(f'authorships.institutions.lineage:{u[0]},publication_year:{YEAR},{PAPERS}', 'primary_topic.subfield.id')
        return [(u[0], short(x['key']), x['count']) for x in g]
    rows = []
    with ThreadPoolExecutor(8) as ex:
        for k, r in enumerate(ex.map(one, uni)):
            rows += r
            if k % 250 == 0: print('  subfields for', k, 'of', len(uni), 'universities', flush=True)
    save_csv('world/university_subfields_2026', ['institution_id', 'subfield_id', 'papers'], rows)


def small_team_papers():
    rows = oql_rows(f'get the count of works from {YEAR} where {PAPERS_OQL} and institutions count is at most {S.SMALL_TEAM} by institution. Only institutions with at least {S.FAN_MIN_PAPERS} works.')
    save_csv('world/small_team_papers_2026', ['institution_id', 'institution', 'papers'], [[short(r['institution id']), r['institution'], int(r['count'])] for r in rows])
    return len(rows)


def topics_all_journals():
    g = group(f'publication_year:{YEAR},{IN_JOURNALS}', 'primary_topic.id')
    save_csv('world/topics_all_journals_2026', ['topic_id', 'topic', 'papers'], [[short(x['key']), x['key_display_name'], x['count']] for x in g])
    return count(f'publication_year:{YEAR},{IN_JOURNALS}')


def pool(label, ids, one, header, workers=8):
    rows = []
    with ThreadPoolExecutor(workers) as ex:
        for k, r in enumerate(ex.map(one, ids)):
            rows += r
            if k % 250 == 0: print(f'  subfields for {k} of {len(ids)} {label}', flush=True)
    save_csv(f'world/{header}', [f'{label[:-1]}_id', 'subfield_id', 'count'], rows)


def publishers():
    """Publishers (OpenAlex publisher records, P ids) with at least MIN_PAPERS articles and reviews this year, and their mix of subfields."""
    rows = oql_rows(f'get the count of works from {YEAR} where {ARTREV_OQL} by publisher. Only publishers with at least {MIN_PAPERS} works.')
    pubs = sorted(((r['publisher id'], r['publisher'], int(r['count'])) for r in rows if r['publisher id'].startswith('P')), key=lambda r: (r[1], r[0]))
    save_csv('world/publishers_2026', ['publisher_id', 'publisher', 'papers'], pubs)
    def one(p):
        g = group(f'primary_location.source.publisher_lineage:{p[0]},publication_year:{YEAR},{ARTREV}', 'primary_topic.subfield.id')
        return [(p[0], short(x['key']), x['count']) for x in g]
    pool('publishers', pubs, one, 'publisher_subfields_2026')
    return len(pubs)


# Award records that OpenAlex inferred from publications or DOI registries rather than from the funder's own grant data.
NOT_OWN_DATA = ['crossref_work_funders', 'europepmc_work_funders', 'crossref_work.grants', 'crossref_work', 'datacite_work_funders', 'pubmed_work_funders', 'datacite']
AWARD_YEARS = f'{YEAR - 4}-{YEAR}'
OWN_AWARDS = ','.join('provenance:!' + p for p in NOT_OWN_DATA) + f',start_year:{AWARD_YEARS},research_scope.is_research:true'


def funders():
    """Funders with at least MIN_PAPERS research awards starting in the last five years, in their own grant data and with a topic on them,
    and their mix of subfields. (A funder whose awards carry no topic has no mix to compare.) Returns (how many, how many before the topic rule)."""
    g = sorted((x for x in group(OWN_AWARDS, 'funder.id', entity='awards') if x['count'] >= MIN_PAPERS), key=lambda x: (x['key_display_name'], x['key']))
    def one(f):
        sub = group(f'{OWN_AWARDS},funder.id:{short(f["key"])}', 'primary_topic.subfield.id', entity='awards')
        return [(short(f['key']), short(x['key']), x['count']) for x in sub]
    with ThreadPoolExecutor(8) as ex: mixes = list(ex.map(one, g))
    keep = [(short(f['key']), f['key_display_name'], f['count'], sum(r[2] for r in mix)) for f, mix in zip(g, mixes) if sum(r[2] for r in mix) >= MIN_PAPERS]
    ids = {f[0] for f in keep}; tag = AWARD_YEARS.replace('-', '_')
    save_csv(f'world/funder_subfields_{tag}', ['funder_id', 'subfield_id', 'count'], [r for mix in mixes for r in mix if r[0] in ids])
    save_csv(f'world/funders_{tag}', ['funder_id', 'funder', 'research_awards', 'of_which_with_a_topic'], keep)
    return len(keep), len(g)


if __name__ == '__main__':
    subs = subfields(); print('subfields', len(subs))
    tp = topics(); print('topics', len(tp))
    world = count(f'publication_year:{YEAR},{PAPERS}'); world_all = topics_all_journals()
    uni, n_inst = universities(); print('institutions with', MIN_PAPERS, '+ papers:', n_inst, '| universities among them:', len(uni), '| countries:', len({u[2] for u in uni}))
    n_small = small_team_papers(); print('institutions with', S.FAN_MIN_PAPERS, '+ small-team papers:', n_small)
    university_subfields(uni)
    n_pub = publishers(); print('publishers with', MIN_PAPERS, '+ articles and reviews:', n_pub)
    n_fund, n_fund_any = funders(); print('funders with', MIN_PAPERS, '+ research awards in their own data:', n_fund_any, '| with that many carrying a topic:', n_fund)
    save('world/totals', dict(pulled=pulled().isoformat(), year=YEAR, world_papers=world, world_papers_all_journals=world_all, min_papers=MIN_PAPERS,
                              institutions_over_min=n_inst, universities_over_min=len(uni), university_countries=len({u[2] for u in uni}), small_team_cap=S.SMALL_TEAM,
                              publishers_over_min=n_pub, funders_over_min=n_fund, funders_over_min_before_the_topic_rule=n_fund_any, award_years=AWARD_YEARS))
    print('done')
