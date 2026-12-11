"""One university's year: every number on its cards. Run world.py first.

  python3 university.py uvic            (a key from settings.EDITIONS)
  python3 university.py I212119943      (or any OpenAlex institution id: the numbers are made, but cards.py needs an EDITIONS entry to draw them)

Writes results/<name>/: summary.json (the numbers the cards print) and one CSV per card with the full table behind it.
"Papers" are articles and reviews published in the year in a journal on the CWTS core list, with an author at the university
or one of its sub-units. The university has to be one by the rule in world.is_university, with at least settings.MIN_PAPERS papers
and no more than about 450,000 works since settings.CITED_SINCE (above that the API answers the citation counts from a sample).
"""
import collections, datetime, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from common import *
import settings as S
from world import is_system, is_university, with_parents


def pick(pair, large): return pair[0] if large else pair[1]


def day_of_year():
    """How many days of the year the data covers, from the day the cache was started."""
    d = pulled()
    return (d - datetime.date(YEAR, 1, 1)).days + 1 if d.year == YEAR else 365


SAMPLED_ABOVE = 450_000     # the API counts citations to a set of works exactly up to about this many works in the set


def exact_or_stop(name, filt):
    """Stop before any work is done when the citation cards could not be counted exactly."""
    n = count(f'{filt},publication_year:>{S.CITED_SINCE - 1}')
    if n > SAMPLED_ABOVE:
        raise SystemExit(f'{name} has {n:,} works since {S.CITED_SINCE}. Above about {SAMPLED_ABOVE:,} the API answers "who cites these" from a sample, '
                         'so the travelled and fan cards cannot be counted. Raise settings.CITED_SINCE to make a set for an organization this large.')


# ---------------------------------------------------------------- topics: signature and rising
def topics(base, out, papers, large):
    world = {r['topic_id']: (r['topic'], int(r['papers'])) for r in load_csv('world/topics_2026')}
    world_papers = load('world/totals')['world_papers']
    years = list(range(YEAR - 5, YEAR + 1))
    by_year, names = {}, {}
    for y in years:
        g = group(f'{base},publication_year:{y},{PAPERS}', 'primary_topic.id')
        by_year[y] = {short(x['key']): x['count'] for x in g}
        names.update({short(x['key']): x['key_display_name'] for x in g})
    totals = {y: count(f'{base},publication_year:{y},{PAPERS}') for y in years}
    usual = papers / world_papers

    rows = []
    for t, c in by_year[YEAR].items():
        w = world.get(t, (None, 0))[1]
        rows.append([t, names[t]] + [by_year[y].get(t, 0) for y in years] + [w, round(c / w, 5) if w else ''])
    rows.sort(key=lambda r: -r[2 + len(years) - 1])
    save_csv(f'{out}/topics', ['topic_id', 'topic'] + [f'papers_{y}' for y in years] + [f'world_papers_{YEAR}', 'share_of_world'], rows)

    small_n = lambda t: count(f'{base},publication_year:{YEAR},{PAPERS},primary_topic.id:{t},institutions_distinct_count:<{S.SMALL_TEAM + 1}')
    sig_min = pick(S.SIGNATURE_MIN, large); sig = []; sig_aside = []
    for s, t, c in sorted(([c / world[t][1], t, c] for t, c in by_year[YEAR].items() if c >= sig_min and t in world), reverse=True)[:24]:
        row = dict(topic_id=t, topic=names[t], papers=c, world=world[t][1], share=s, times_usual=s / usual, small_team_papers=small_n(t))
        # a topic carried by a few giant collaborations is the collaborations' signature, not the university's: the same rule as the rising card
        (sig if row['small_team_papers'] >= S.RISING_SMALL_TEAM_SHARE * c else sig_aside).append(row)
    signature = dict(min_papers=sig_min, usual_share=usual, topics_this_year=len(by_year[YEAR]), rows=sig[:8], set_aside=sig_aside)

    rise_min = pick(S.RISING_MIN, large); prior_total = sum(totals[y] for y in years[:-1]); cands = []; set_aside = []
    for t, c in by_year[YEAR].items():
        series = [by_year[y].get(t, 0) for y in years]; prior = sum(series[:-1])
        ups = sum(1 for a, b in zip(series, series[1:]) if b > a)
        if c < rise_min or ups < S.RISING_STEPS or not prior or series[-1] < series[-2]: continue      # a topic that fell this year is not rising
        small = count(f'{base},publication_year:{YEAR},{PAPERS},primary_topic.id:{t},institutions_distinct_count:<{S.SMALL_TEAM + 1}')
        share_now, share_before = c / totals[YEAR], prior / prior_total
        row = dict(topic_id=t, topic=names[t], series=dict(zip(years, series)), steps_up=ups, share_now=share_now, share_before=share_before,
                   ratio=share_now / share_before, breakout=series[-1] >= S.BREAKOUT_JUMP * series[-2], small_team_papers=small)
        (cands if small >= S.RISING_SMALL_TEAM_SHARE * c else set_aside).append(row)
    cands.sort(key=lambda r: -r['ratio'])
    if cands:       # the same topic in the whole world's papers: a topic can rise everywhere at once
        t = cands[0]['topic_id']; cands[0]['world_series'] = {y: count(f'publication_year:{y},{PAPERS},primary_topic.id:{t}') for y in years}
    rising = dict(min_papers=rise_min, steps_needed=S.RISING_STEPS, candidates=len(cands), top=cands[0] if cands else None, runners_up=cands[1:6], set_aside=set_aside)
    return signature, rising


# ---------------------------------------------------------------- open access
def open_access(papers_filter, out):
    """Open access by publication year for a set of papers (a filter without the year), as each paper stands today.
    Open access = any status but closed: gold, hybrid, diamond, green (a repository copy only) or bronze (free to read, no open licence).
    The record does not say when a paper became open, so nothing here is about the day of publication."""
    statuses = ('diamond', 'gold', 'hybrid', 'green', 'bronze', 'closed'); rows = []
    for y in range(2014, YEAR + 1):
        g = {x['key']: x['count'] for x in group(f'{papers_filter},publication_year:{y}', 'open_access.oa_status')}
        n = sum(g.values())
        if n: rows.append([y, n] + [g.get(k, 0) for k in statuses] + [round(1 - g.get('closed', 0) / n, 5)])      # a year with no papers has no share
    save_csv(f'{out}/open_access', ['year', 'papers', *statuses, 'open_access'], rows)
    last = rows[-1]
    return dict(open_access={r[0]: r[-1] for r in rows}, this_year={k: round(last[2 + i] / last[1], 5) for i, k in enumerate(statuses)}, first_year=rows[0][0])


# ---------------------------------------------------------------- longest friendship
def run_back(year_counts, real=lambda year: True):
    """First year of the unbroken run of years with at least one work, counting back from this year.
    `real(year)` can veto a year that has works on record (see friendships)."""
    y = YEAR
    while year_counts.get(y - 1, 0) > 0 and real(y - 1): y -= 1
    return y


SECTION = re.compile(r'^\W*(book reviews?|reviews?( of books)?|reviews? book|books? received|abstracts?|proceedings|index|contents|news( and notes)?|notes( and news)?|'
                     r'announcements?|correspondence|letters( to the editor)?|errata|obituar(y|ies)|short notices|recent publications)\W*$', re.I)


def norm(x):
    """Address text boiled down for matching: lower case, no accents or punctuation, 'Univ.' spelled out."""
    x = unicodedata.normalize('NFKD', x or '').encode('ascii', 'ignore').decode().lower().replace("'", '')
    return ' '.join('university' if w == 'univ' else w for w in re.sub(r'[^a-z]', ' ', x).split())


def university_names(ids):
    """{id: the names a university goes by in an address}: its name in OpenAlex and the alternative names that say "university".
    (Others are left out on purpose: the University of Victoria's include "Victoria College", which is also a college in Toronto.)"""
    out = {}; ids = sorted(set(ids))
    for k in range(0, len(ids), 50):
        d = get('/institutions', filter='openalex:' + '|'.join(ids[k:k + 50]), per_page=50, select='id,display_name,display_name_alternatives')
        for x in d['results']:
            names = {norm(x['display_name'])} | {norm(n) for n in x.get('display_name_alternatives') or [] if 'univ' in norm(n)}
            out[short(x['id'])] = sorted({n[4:] if n.startswith('the ') else n for n in names if n})
    return out


# A joint article: an article or review, in any journal, from a team of SMALL_TEAM or fewer institutions.
# Two universities on a 200-institution collaboration have not written together in the sense the card means.
JOINT = f'{ARTREV},institutions_distinct_count:<{S.SMALL_TEAM + 1}'


def joint_articles(A, a_names, B, b_names, year):
    """The joint articles of two universities in one year, each with the reasons (flags) to doubt that people at the two wrote it together:

      section       the title is a journal section ("Book reviews", "Abstracts"): every contributor is listed as an author
      crowd         more than SMALL_TEAM institutions on the article (the query already leaves these out; kept as a second check)
      one author    a single author, so nobody wrote with anybody
      name          no address on the article names one of the two universities: it was matched from a look-alike name,
                    or from a station or hospital that several universities share
      same address  both universities are only named in one and the same address: a college of one that carries the other's name

    Before the last two tests, address text that is not an address is dropped: a library's stamp on a scanned volume
    (settings.ADDRESS_STAMPS) and any text naming four or more universities (a journal's list of sponsors).
    The address text is read here and never written to results/: it can contain people's names.
    (The raw API answers sit in cache/ like every other answer, which is why that folder is never shipped.)"""
    d = get('/works', filter=f'authorships.institutions.lineage:{A},authorships.institutions.lineage:{B},{JOINT},publication_year:{year}', per_page=50,
            select='id,title,authorships,institutions_distinct_count,primary_location')
    out = []
    for w in d['results']:
        named = {A: set(), B: set()}; shown = {A: [], B: []}
        for au in w['authorships']:
            ids = {short(l) for i in au.get('institutions') or [] for l in (i.get('lineage') or [i['id']])}
            for inst, names in ((A, a_names), (B, b_names)):
                if inst not in ids: continue
                for raw in au.get('raw_affiliation_strings') or []:
                    t = norm(raw)
                    if raw not in shown[inst]: shown[inst].append(raw)
                    if any(norm(p) in t for p in S.ADDRESS_STAMPS) or t.count('univ') >= 4: continue
                    if any(f' {n} ' in f' {t} ' for n in names): named[inst].add(t)       # whole words: "western university" is not in "northwestern university"
        flags = []
        if SECTION.match(w.get('title') or ''): flags.append('section')
        if (w.get('institutions_distinct_count') or 0) > S.SMALL_TEAM: flags.append('crowd')
        if len(w['authorships']) < 2: flags.append('one author')
        if not named[A] or not named[B]: flags.append('name')
        elif not any(x != y for x in named[A] for y in named[B]): flags.append('same address')
        src = ((w.get('primary_location') or {}).get('source') or {}).get('display_name') or ''
        out.append(dict(id=short(w['id']), title=w.get('title') or '', source=src, flags=flags, addresses=shown))
    return out


def friendships(I, base, out):
    """Universities with a joint article (JOINT) every calendar year, counting back from this year.

    Counts alone are not enough. Old records hold "joint" articles that nobody wrote together: a marine station that five universities
    share, a college in another city with the same name, a library's stamp on a scanned journal. So a year with FRIEND_TRUST joint
    articles or fewer only counts when at least one of them passes every test in joint_articles(). Busier years are taken as read.

    Who is looked at: the FRIEND_CHECKED universities with the most joint articles this year, and every university that has a joint
    article this year and had one in each of seven years ending FRIEND_BACK years ago. A run that began before those seven years passes
    through all of them, so no run that old is missed, however few articles it has this year."""
    by = 'authorships.institutions.lineage'; joint = f'{base},{JOINT}'
    now = {short(x['key']): x['count'] for x in group(f'{joint},publication_year:{YEAR}', by)}           # every partner this year
    back = range(YEAR - S.FRIEND_BACK - 6, YEAR - S.FRIEND_BACK + 1)
    lasting = set.intersection(*[{short(x['key']) for x in group(f'{joint},publication_year:{y}', by)} for y in back]) & set(now)
    busiest = sorted(now, key=lambda k: (-now[k], k))[:S.FRIEND_POOL]
    meta = with_parents(institutions(sorted(lasting | set(busiest) | {I})))
    other = lambda k: k != I and k in meta and meta[k]['type'] == 'education' and I not in meta[k]['lineage'] and k not in meta[I]['lineage']   # not you, a part of you, or your parent
    uni = lambda k: other(k) and is_university(k, meta[k], meta)
    skipped = [meta[k]['name'] for k in busiest if other(k) and (is_system(k, meta[k]) or k in S.LOOKALIKES or k in S.NOT_UNIVERSITIES)]
    first = [k for k in busiest if uni(k)][:S.FRIEND_CHECKED]
    more = sorted((k for k in lasting if uni(k) and k not in first), key=lambda k: (-now[k], k))
    names = university_names([I] + first + more)

    def counts(k):
        return {int(r['key']): r['count'] for r in group(f'{joint},{by}:{k}', 'publication_year') if str(r['key']).isdigit()}
    with ThreadPoolExecutor(8) as ex: yc_of = dict(zip(first + more, ex.map(counts, first + more)))

    def one(k):
        yc = yc_of[k]; m = meta[k]; read = []
        def real(y):
            if y <= S.RUN_BREAKS.get(f'{I}+{k}', 0): return False
            if yc.get(y, 0) > S.FRIEND_TRUST: return True
            read.append(y)
            return any(not w['flags'] for w in joint_articles(I, names[I], k, names[k], y))
        since = run_back(yc, real) if real(YEAR) else None
        return [since, m['name'], m['country'], now[k], k, run_back(yc), len(read)]

    with ThreadPoolExecutor(8) as ex: rows = [r for r in ex.map(one, first) if r[0]]
    # The rest in order of their run by count alone. A run cannot start before that, so stop when nobody left could reach the rows that are kept.
    extra = 0
    for k in sorted(more, key=lambda k: (run_back(yc_of[k]), -now[k])):
        kept = sorted(r[0] for r in rows)[:S.FRIEND_ROWS]
        if len(kept) == S.FRIEND_ROWS and run_back(yc_of[k]) > kept[-1]: break
        r = one(k); extra += 1
        if r[0]: rows.append(r)
    rows.sort(key=lambda r: (r[0], -r[3]))
    save_csv(f'{out}/friendships', ['together_every_year_since', 'university', 'country', f'joint_articles_{YEAR}', 'institution_id',
                                    'since_by_count_alone', 'years_read'], rows)
    kept = rows[:S.FRIEND_ROWS]
    return dict(looked_at=len(first) + extra, busiest=len(first), with_a_joint_article_in_each_of=f'{back[0]}-{back[-1]}', of_those_not_among_the_busiest=len(more),
                complete_for_runs_since=back[0], rows_all_older_than_that=bool(kept) and kept[-1][0] <= back[0], left_out=skipped, trust=S.FRIEND_TRUST,
                rows=[dict(since=r[0], name=r[1], country=r[2], joint_articles=r[3], id=r[4], since_by_count_alone=r[5]) for r in kept])


# ---------------------------------------------------------------- where it travelled
def travelled(whose, out, slug):
    """Works of this year that cite something published since CITED_SINCE by `whose` (an OQL phrase), by country of their authors."""
    cited = f'works where {whose} and published since {S.CITED_SINCE}'
    q = f'get the count of works from {YEAR} where it cites a work in the set ({cited})'
    total = oql_exact(q)['count']
    rows = sorted(([r['country id'], r['country'], int(r['count'])] for r in oql_rows(q + ' by country')), key=lambda r: -r[2])
    save_csv(f'{out}/citing_countries', ['country_code', 'country', 'citing_works'], rows)
    far = [r for c in S.FAR_AWAY.get(slug, []) for r in rows if r[0] == c] or sorted(rows, key=lambda r: (r[2], r[1]))[:2]
    blank = oql_exact(f'get the count of works from {YEAR} where country is unknown and it cites a work in the set ({cited})')['count']   # in the total, on no country's row
    return dict(query=q + ' by country', cited_since=S.CITED_SINCE, citing_works=total, no_country=blank, countries=len(rows),
                top=[dict(code=r[0], country=r[1], works=r[2]) for r in rows[:6]], far_away=[dict(code=r[0], country=r[1], works=r[2]) for r in far])


# ---------------------------------------------------------------- biggest fans
def fans(I, name, base, out, home):
    """Other universities, by the share of their small-team papers that cite this university's small-team work, joint work left out on both
    sides: the paper has no author at this university, and it cites at least one work of this university that the other had no part in.

    One query counts, for every institution at once, its papers without an author here that cite any work from here. That count still includes
    work the two wrote together, so it is a ceiling. The count that leaves it out is asked one university at a time, going down the list by
    ceiling, until nobody further down could reach the places a card shows."""
    small = f'institutions count is at most {S.SMALL_TEAM}'; you = f'[{name}]({I})'
    mine = f'institution is {you} and published since {S.FAN_CITED_SINCE} and {small}'
    q0 = f'get the count of works from {YEAR} where {PAPERS_OQL} and {small} and institution is not {you} and it cites a work in the set (works where {mine})'
    oql_exact(q0)
    q = q0 + f' by institution. Only institutions with at least {S.FAN_MIN_CITING} works.'
    ceiling = {short(r['institution id']): int(r['count']) for r in oql_rows(q)}
    denom = {r['institution_id']: int(r['papers']) for r in load_csv('world/small_team_papers_2026')}
    meta = with_parents(institutions([k for k in ceiling if k in denom] + [I])); cands = []
    for k, c in ceiling.items():
        m = meta.get(k)
        if not m or k == I or I in m['lineage'] or k in meta[I]['lineage'] or not is_university(k, m, meta) or denom.get(k, 0) < S.FAN_MIN_PAPERS: continue
        cands.append(dict(id=k, name=m['name'], country=m['country'], papers=denom[k], ceiling=c))
    cands.sort(key=lambda r: (-r['ceiling'] / r['papers'], r['name']))
    asked = []

    def own(r):
        """Fill in r['citing']: its papers, without an author of yours, that cite a work of yours it is not on."""
        if 'citing' not in r:
            them = f"[{r['name'].translate(str.maketrans('[]()', '    '))}]({r['id']})"
            qr = (f'get the count of works from {YEAR} where {PAPERS_OQL} and {small} and institution is {them} and institution is not {you} and it cites a work in the set '
                  f'(works where {mine} and institution is not {them})')
            r['citing'] = oql_exact(qr)['count']; r['share'] = r['citing'] / r['papers']; asked.append(qr)
            if r['citing'] > r['ceiling']: raise SystemExit(f"{r['name']}: {r['citing']} papers cite work it is not on, more than its ceiling of {r['ceiling']}")
        return r

    def top(rows, k):
        """The first k of rows by share. rows come sorted by ceiling, and no share can be above its ceiling."""
        best = []
        for n, r in enumerate(rows):
            if own(r)['citing'] >= S.FAN_MIN_CITING: best = sorted(best + [r], key=lambda x: (-x['share'], x['name']))
            nxt = rows[n + 1]['ceiling'] / rows[n + 1]['papers'] if n + 1 < len(rows) else 0
            if len(best) >= k and best[k - 1]['share'] >= nxt: break
        return best[:k]

    abroad = top([r for r in cands if r['country'] != home], S.FAN_CHECK_JOINT)
    here = top([r for r in cands if r['country'] == home], 5)
    larger = top([r for r in cands if r['country'] != home and r['papers'] >= 2 * S.FAN_MIN_PAPERS], 1)
    admirer = None
    for n, r in enumerate(abroad, 1):
        if count(f"{base},authorships.institutions.lineage:{r['id']}") == 0: admirer = dict(r, rank_abroad=n); break
    done = sorted((r for r in cands if 'citing' in r), key=lambda r: (-r['share'], r['name']))
    save_csv(f'{out}/fans', ['share_of_its_papers_citing_you', 'papers_citing_you', 'its_papers', 'university', 'country', 'institution_id', 'ceiling_before_joint_work_you_wrote_is_left_out'],
             [[round(r['share'], 5), r['citing'], r['papers'], r['name'], r['country'], r['id'], r['ceiling']] for r in done]
             + [['', '', r['papers'], r['name'], r['country'], r['id'], r['ceiling']] for r in cands if 'citing' not in r])
    return dict(query=q, query_one=asked[0] if asked else None, asked=len(asked), min_papers=S.FAN_MIN_PAPERS, min_citing=S.FAN_MIN_CITING, eligible=len(cands),
                abroad=abroad[:5], home=here, top_is_abroad=bool(abroad and (not here or abroad[0]['share'] >= here[0]['share'])), secret_admirer=admirer,
                abroad_larger=dict(larger[0], floor=2 * S.FAN_MIN_PAPERS) if larger else None)


# ---------------------------------------------------------------- research twin
def twin(I, base, out):
    unis = {r['institution_id']: r for r in load_csv('world/universities_2026')}
    comp = collections.defaultdict(dict)
    for r in load_csv('world/university_subfields_2026'): comp[r['institution_id']][r['subfield_id']] = int(r['papers'])
    mine = {short(x['key']): x['count'] for x in group(f'{base},publication_year:{YEAR},{PAPERS}', 'primary_topic.subfield.id')}
    scores = sorted(((overlap(mine, c), u) for u, c in comp.items() if u != I), reverse=True)
    save_csv(f'{out}/twins', ['overlap', 'university', 'country', f'papers_{YEAR}', 'institution_id'],
             [[round(s, 5), unis[u]['institution'], unis[u]['country'], unis[u]['papers'], u] for s, u in scores])
    row = lambda s, u: dict(overlap=s, name=unis[u]['institution'], country=unis[u]['country'], id=u)
    best = scores[0][1]; home = unis[I]['country'] if I in unis else None
    back = max(((overlap(comp[best], c), u) for u, c in comp.items() if u != best))
    theirs = row(*back) if back[1] != I else dict(overlap=back[0], name='you', id=I, country=home)
    return dict(pool=len(comp), others=len(scores), twin=row(*scores[0]), next=[row(s, u) for s, u in scores[1:6]], closest_abroad=next((row(s, u) for s, u in scores if unis[u]['country'] != home), None),
                mutual=back[1] == I, twins_own_twin=theirs, subfields=mine, twin_subfields=comp[best])


# ---------------------------------------------------------------- deep cuts
def cited_before(I, name, start, end):
    """Works published before DEEP_BEFORE that the university's papers of [start, end] cite.
    A long stretch of papers cites too many works for an exact answer (the API then samples, or refuses), so the dates are halved until it is exact."""
    papers = f"works where institution is [{name}]({I}) and published from {start} through {end} and {PAPERS_OQL}"
    try:
        meta, rows = oql_works(f"get works before {S.DEEP_BEFORE} where it's cited by a work in the set ({papers}), oldest first", tries=2)
        if not meta.get('approximate'): return rows
    except RuntimeError as e:
        if any(x in str(e) for x in ('HTTP 401', 'HTTP 403', 'HTTP 429')): raise          # a refused key or a spent budget is not "too many works"
    a, b = datetime.date.fromisoformat(start), datetime.date.fromisoformat(end)
    if a == b: raise SystemExit(f'No exact answer even for one day of papers ({start}).')
    mid = a + (b - a) // 2
    return cited_before(I, name, start, mid.isoformat()) + cited_before(I, name, (mid + datetime.timedelta(days=1)).isoformat(), end)


def months():
    for m in range(1, 13):
        first = datetime.date(YEAR, m, 1); last = (datetime.date(YEAR + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1))
        yield first.isoformat(), last.isoformat()


def deep_cuts(I, name, out, slug):
    seen = {}
    for start, end in months():
        for w in cited_before(I, name, start, end): seen[short(w['id'])] = w
    notes = S.DEEP_NOTES; picks = S.DEEP_PICKS.get(slug, []); rows = []
    for k, w in seen.items():
        src = ((w.get('primary_location') or {}).get('source') or {}).get('display_name') or ''
        note = notes.get(k, '' if (w.get('title') or '').strip() else 'skip: no title')
        rows.append([S.YEAR_PRINTED.get(k, w['publication_year']), (w.get('title') or '').strip(), w.get('type') or '', src, w.get('doi') or '', k, note, 'yes' if k in picks else ''])
    rows.sort(key=lambda r: (r[0], r[1]))
    save_csv(f'{out}/oldest_cited', ['year', 'title', 'type', 'source', 'doi', 'openalex_id', 'editor_note', 'on_card'], rows)
    good = [r for r in rows if not r[6].startswith('skip')]
    row = lambda r: dict(year=r[0], title=r[1], source=r[3], id=r[5], doi=r[4])
    hero = good[0] if good else None
    listed = [r for k in picks for r in good if r[5] == k] or good[1:6]
    return dict(before=S.DEEP_BEFORE, found=len(rows), oldest=row(hero) if hero else None, more=[row(r) for r in listed], skipped=[dict(row(r), why=r[6]) for r in rows if r[6].startswith('skip')][:10])


# ---------------------------------------------------------------- all together
def run(arg):
    ed = S.EDITIONS.get(arg) or next((dict(e, slug=k) for k, e in S.EDITIONS.items() if e['id'] == arg), None) or dict(id=arg)
    slug = arg if arg in S.EDITIONS else ed.get('slug', arg.lower()); I = ed['id']
    meta = with_parents(institutions([I])); me = meta[I]; name = me['name']; base = f'authorships.institutions.lineage:{I}'
    if not is_university(I, me, meta):
        raise SystemExit(f'{name} is not a university by the rule in world.is_university (a grouping, a part of another university, or not typed education), so it has no place in the pool it would be compared with.')
    papers = count(f'{base},publication_year:{YEAR},{PAPERS}')
    if papers < S.MIN_PAPERS: raise SystemExit(f'{name} has {papers} papers in {YEAR}; a set needs {S.MIN_PAPERS}.')
    exact_or_stop(name, base)
    large = papers >= S.LARGE; days = day_of_year()
    out = dict(id=I, name=name, country=me['country'], year=YEAR, pulled=pulled().isoformat(), papers=papers, works=count(f'{base},publication_year:{YEAR}'),
               large=large, days_so_far=days, minutes_per_paper=days * 1440 / papers)
    step = lambda label: print(' ', label, flush=True)
    step('topics'); out['signature'], out['rising'] = topics(base, slug, papers, large)
    step('open access'); out['open'] = open_access(f'{base},{PAPERS}', slug)
    step('friendships'); out['friendship'] = friendships(I, base, slug)
    step('twin'); out['twin'] = twin(I, base, slug)
    names = {s['id']: s['name'] for s in load('world/subfields')}
    save_csv(f'{slug}/subfields', ['subfield_id', 'subfield', f'papers_{YEAR}'], sorted([k, names.get(k, ''), v] for k, v in out['twin']['subfields'].items()))
    step('travelled'); out['travelled'] = travelled(f'institution is [{name}]({I})', slug, slug)
    step('fans'); out['fans'] = fans(I, name, base, slug, me['country'])
    step('deep cuts'); out['deep_cuts'] = deep_cuts(I, name, slug, slug)
    save(f'{slug}/summary', out)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    for a in sys.argv[1:]:
        print(a, flush=True); o = run(a)
        print(f"  {o['name']}: {o['papers']:,} papers | signature {o['signature']['rows'][0]['topic']} | twin {o['twin']['twin']['name']} {o['twin']['twin']['overlap']:.0%}")
