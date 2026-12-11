"""Turn the results files into cards: one HTML file per card, in two shapes (a phone screen and a 4:5 image).

    python3 cards.py            every set in settings.EDITIONS
    python3 cards.py uvic       one set
    python3 cards.py --house    in the house colours, whatever settings.COLOURS says

Reads results/<slug>/ and results/world/. Writes cards/<slug>/phone/NN-name.html, cards/<slug>/post/NN-name.html,
cards/<slug>/all.html (the whole set on one page) and cards/<slug>/cards.json (the words on every card and the results
file each number came from). Standard library only; render.py turns the HTML into PNGs.

Every number on a card is read from the results files. The words around the numbers are built by rule here; the few
hand-written lines (a short name, the sentence on the deep-cuts card) and each set's colours are in settings.py.
"""
import csv, datetime, json, os, re, sys
import settings as S
import cardlib as C

ROOT = os.path.dirname(C.HERE)
N_SUB = len(C.SUBS)


def load(slug, name):
    return json.load(open(os.path.join(ROOT, 'results', slug, name + '.json')))


def table(slug, name):
    with open(os.path.join(ROOT, 'results', slug, name + '.csv'), newline='') as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- numbers as words
def n(x): return f'{x:,}'


def some(k, word):
    """'1 work', '26 works'."""
    return f'{n(k)} {word}' + ('' if k == 1 else 's')


def pct(x):
    """A share as text: whole numbers from 10% up, one decimal below that, two below 0.1%. Never "100%" for less than all."""
    p = 100 * x
    if 99.5 <= p < 100: return f'{min(p, 99.9):.1f}%'
    if p >= 9.95: return f'{p:.0f}%'
    if p >= 0.095: return f'{p:.1f}'.replace('.0', '') + '%'
    return f'{p:.2f}%'


def pct1(x): return f'{100 * x:.1f}%'


def pct2(x):
    """A small share to two significant figures (0.052%, 0.31%), so that the "times your usual share" beside it can be checked by eye."""
    p = 100 * x
    return pct(x) if p >= 10 else f'{float(f"{p:.2g}"):g}%'


def times(x):
    """'18 times'. From 20 up it is rounded and says "about": to two figures when that is within 2% of the value
    ('about 200 times' for 199), otherwise to three ('about 106 times')."""
    if x < 2: return f'{x:.1f} times'
    if x < 20: return f'{round(x)} times'
    two = float(f'{x:.2g}')
    return f'about {int(two if abs(two - x) <= .02 * x else float(f"{x:.3g}")):,} times'


def pace(minutes):
    """'4 hours 21 minutes', '1 hour 40 minutes', '2 minutes 5 seconds'."""
    if minutes < 10:
        m, sec = divmod(round(minutes * 60), 60)
        return ' '.join(some(k, w) for k, w in ((m, 'minute'), (sec, 'second')) if k)
    m = round(minutes)
    if m < 90: return some(m, 'minute')
    h, m = divmod(m, 60)
    return some(h, 'hour') + (' ' + some(m, 'minute') if m else '')


def day(iso, long=False):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B' if long else '%b')} {d.year}"


# ---------------------------------------------------------------- names in a sentence
def plain(name): return re.sub(r'^The ', '', name)


SPOKEN = {'CERN', 'NASA', 'UNESCO', 'UNICEF', 'CSIRO', 'INSERM', 'CONICET', 'NATO'}       # acronyms said as a word take no "the"


def the(name):
    """'the University of Toronto', 'McGill University', 'the NIH', 'University College London'."""
    x = plain(name)
    if x in SPOKEN or x.startswith(('the ', 'University College ')): return x
    needs = (' of ' in x or x.startswith(('Universi', 'National ', 'European ', 'Medical ')) or x.isupper()
             or x.endswith((' Council', ' Commission', ' Institute', ' Foundation', ' Trust')))
    return 'the ' + x if needs else x


def a(word):
    """'a' or 'an' before a word: 'a Canadian', 'an Australian', 'a European', 'a UK'."""
    w = word.lower()
    if w.startswith(('eu', 'ukr', 'uga', 'uru', 'uni', 'one')) or (word.isupper() and w[:1] == 'u'): return 'a'
    return 'an' if w[:1] in 'aeiou' else 'a'


# Words that stop a university's name being shortened, because what is left would not name it: "Open", "Technology Sydney",
# "Chinese Academy of Sciences", "Pennsylvania" for Pennsylvania State University.
NOT_A_NAME = set('''of and for the Open National Normal Medical Technical Capital State City International American Catholic Islamic Federal Central
Science Sciences Technology Academy Applied Medicine Engineering Education Economics Business Arts Health Agriculture Agricultural Forestry
Ocean Petroleum Mining Finance Law Sport Sports Pharmaceutical Electronic Chinese College Institute School Polytechnic'''.split())
COMPASS = set('Western Eastern Northern Southern Northeast Northeastern Southeast Southeastern Northwest Northwestern Southwest Southwestern South North East West'.split())


def short_name(i, name):
    """'University of Toronto' -> 'Toronto', 'Lancaster University' -> 'Lancaster'. The full name stays when the short one would not
    name the university ('New York University', 'Western University', 'University of Science and Technology of China').
    settings.SHORT_NAMES wins."""
    if i in S.SHORT_NAMES: return S.SHORT_NAMES[i]
    x = plain(name)
    if x.startswith('University of California, '): return 'UC ' + x.split(', ', 1)[1]
    first = x.split(',')[0]
    m = re.match(r'^University of (.+)$', first)
    if m: return x if set(m.group(1).split()) & NOT_A_NAME else m.group(1)
    m = re.match(r'^(.+) University$', first)
    if m: return x if (set(m.group(1).split()) & (NOT_A_NAME | COMPASS) or m.group(1) == 'New York') else m.group(1)
    return x


def poss(name):
    """Possessive: 'Simon Fraser’s', 'Texas’', and 'Queen’s' as it is."""
    if name.endswith(('’s', "'s")): return name
    return name + ('’' if name.endswith('s') else '’s')


# Proper nouns that keep their capital when a topic's name goes to sentence case. OpenAlex writes topic names in title case, so a rule
# cannot tell "Hong Kong" from "Health Policy": a name that is not here loses its capital, and settings.TOPIC_LABELS sets it by hand.
KEEP = set('''Indigenous Arctic Antarctic Antarctica Africa African Asia Asian Europe European America American Americas Canada Canadian China Chinese
India Indian Australia Australian Japan Japanese Pacific Atlantic Mediterranean Latin Bayesian Earth Internet Islamic Islam Muslim Jewish Christian
Buddhist Buddhism Hindu Hinduism Catholic Protestant Biblical Confucian English French German Spanish Russian Soviet Arab Arabic Alzheimer's Parkinson's
Hong Kong Taiwan Korea Korean Brazil Brazilian Mexico Mexican Italy Italian Britain British Ireland Irish Scotland Scottish Greece Greek Roman
Byzantine Ottoman Turkish Iran Iranian Persian Israel Israeli Palestine Palestinian Egypt Egyptian Nigeria Nigerian Kenya Kenyan Ethiopia Ethiopian
Indonesia Indonesian Vietnam Vietnamese Thailand Thai Malaysia Malaysian Philippines Pakistan Pakistani Bangladesh Nepal Tibet Tibetan Mongolia
Mongolian Poland Polish Ukraine Ukrainian Portugal Portuguese Netherlands Dutch Belgium Belgian Sweden Swedish Norway Norwegian Denmark Danish
Finland Finnish Iceland Switzerland Swiss Austria Austrian Hungary Hungarian Czech Balkan Balkans Baltic Caribbean Himalayan Amazon Amazonian
Andes Andean Sahara Saharan Nile Maya Mayan Aztec Inca Viking Celtic Slavic Nordic Scandinavian Caucasus Siberia Siberian Chile Chilean Peru
Peruvian Argentina Argentine Colombia Colombian Cuba Cuban Zealand Marxist Darwinian Newtonian Freudian Kantian Victorian Renaissance Holocaust'''.split())
# ... and names of more than one word, put back after the rest has gone to lower case
PHRASES = ('''New Zealand|South Africa|South African|North America|North American|South America|South American|Latin America|Latin American|
Middle East|Middle Eastern|United States|United Kingdom|Soviet Union|European Union|United Nations|Southeast Asia|Southeast Asian|East Asia|East Asian|
South Asia|South Asian|Central Asia|Central Asian|Eastern Europe|Western Europe|Sub-Saharan|Saudi Arabia|Sri Lanka|New Guinea|Costa Rica|Puerto Rico|
World War|Cold War|Global South|Great Lakes|Black Sea|Red Sea|North Sea|Baltic Sea|Tibetan Plateau|Gulf of Mexico|Great Barrier Reef''').replace('\n', '').split('|')


def _keep(w, k):
    core = w.strip(',:;()')
    return core in KEEP or sum(c.isupper() for c in core) >= 2 or any(c.isdigit() for c in core) or (k > 0 and len(core) == 1 and core.isupper())


def topic(i, name, start=True):
    """A topic or subfield name in sentence case: 'Indigenous Studies and Ecology' -> 'Indigenous studies and ecology'.
    start=False is for the middle of a sentence. Proper nouns survive only if they are in KEEP or PHRASES; settings.TOPIC_LABELS wins."""
    if i in S.TOPIC_LABELS: x = S.TOPIC_LABELS[i]
    else:
        x = ' '.join(w if (_keep(w, k) or (k == 0 and start)) else w.lower() for k, w in enumerate(name.split(' ')))
        for p in PHRASES: x = re.sub(r'\b' + re.escape(p) + r'\b', p, x, flags=re.I)
    if not start and ', ' in x and ' and ' not in x: x = ' and '.join(x.rsplit(', ', 1))      # 'HIV, drug use, sexual risk' reads better with an 'and'
    return x


THE_COUNTRIES = {'Netherlands', 'Philippines', 'Bahamas', 'Gambia', 'Maldives', 'Seychelles', 'Comoros', 'Isle of Man', 'Vatican'}


def country(code, names):
    """A country's name as it reads in a sentence: 'the United States', 'the Solomon Islands', 'Canada'. settings.COUNTRY_LABELS wins."""
    if code in S.COUNTRY_LABELS: return S.COUNTRY_LABELS[code]
    x = names.get(code, code)
    needs = (x in THE_COUNTRIES or x.startswith(('United ', 'Democratic Republic', 'Republic of'))
             or x.endswith((' Islands', ' Republic', ' Emirates', ' Territory', ' Territories')))
    return 'the ' + x if needs and not x.startswith('the ') else x


# ---------------------------------------------------------------- pieces shared by the three kinds of set
def bar_rows(rows, name, a, b, share='share'):
    """(label, value, 'x.x% · a of b') for a list of dicts"""
    return [(name(r), 100 * r[share], f"{pct1(r[share])} · {n(r[a])} of {n(r[b])}") for r in rows]


def oa_items(d, Y, mark_peak=False):
    """Columns for the open access chart: the first and last years are labelled, and the best year when it is not the last."""
    ys = sorted(int(y) for y in d); peak = max(ys, key=lambda y: d[str(y)])
    out = []
    for y in ys:
        v = d[str(y)]
        above = pct(v) if y in (ys[0], Y) or (mark_peak and y == peak and peak != Y) else ''
        out.append((str(y) if y in (ys[0], Y, (ys[0] + Y) // 2) else '', 100 * v, above))
    return out


def travelled(slug, o, me, whose, names):
    """whose: what was cited, to finish "Counting citations to ..." ('research published', 'anything in your journals')."""
    tr = o['travelled']; counts = {r['country_code']: int(r['citing_works']) for r in table(slug, 'citing_countries')}
    far = [(country(r['code'], names), r['works']) for r in tr.get('far_away') or []]       # the editor's picks, or the two with the fewest works
    note = f'Counting citations to {whose} since {tr["cited_since"]}'
    note += f"; {n(tr['no_country'])} of the citing works list no country." if tr.get('no_country') else '.'
    if len(far) == 2: note = f'All the way to {far[0][0]} ({some(far[0][1], "work")}) and {far[1][0]} ({n(far[1][1])}). ' + note
    top = tr['top']
    return dict(kind='bars', theme='strong', title='where it travelled', kicker='Where it travelled', hero=n(tr['countries']),
                lead=f"countries and territories. That is where the authors of the {n(tr['citing_works'])} works that cited {me} this year are based.",
                label='Citing works, by country of their authors', maxv=top[0]['works'], map=counts,
                map_aria=f'World map of dots, bigger where more citing works come from; most come from {top[0]["country"]} and {top[1]["country"]}',
                rows=[(r['country'], r['works'], n(r['works'])) for r in top], note=note, map_unit='Works per country',
                src='summary.json: travelled; map from citing_countries.csv')


def twin_card(o, me, kind, unit, kicker, pool_word, lead, title):
    """kind: 'university', 'publisher' or 'funder'. unit: 'papers' or 'awards'."""
    tw = o['twin']; t0 = tw['twin']; nx = tw['next']
    a = C.shares(tw['subfields']); b = C.shares(tw['twin_subfields']); cap = C.nice_cap(a, b)
    show = (lambda x: plain(x['name'])) if kind == 'funder' else (lambda x: short_name(x['id'], x['name']))
    full = lambda x: the(short_name(x['id'], x['name'])) if kind == 'funder' else short_name(x['id'], x['name'])
    items = []
    for k, x in enumerate(nx[:3 if kind == 'funder' else 4]):
        tags = []
        if k == 0 and 100 * (t0['overlap'] - x['overlap']) < 0.25: tags.append('a photo finish')
        if (tw.get('closest_abroad') or {}).get('id') == x['id']: tags.append('closest abroad')
        items.append(f"{show(x)} {pct1(x['overlap'])}" + (f" ({', '.join(tags)})" if tags else ''))
    then = 'Next: ' + ', '.join(items) + '.'
    lb = short_name(t0['id'], t0['name'])
    if tw.get('mutual'): then += f' Mutual: you are {poss(full(t0))} closest match too.'
    elif tw.get('twins_own_twin'):
        own = tw['twins_own_twin']
        then += f" Not mutual: {poss(full(t0))} own closest match is {the(short_name(own['id'], own['name']) if kind == 'funder' else own['name'])}, {pct1(own['overlap'])}."
    return dict(kind='mirror', theme='dark', title=title, kicker=kicker, hero=pct1(t0['overlap']), who=plain(t0['name']), lead=lead(lb, tw.get('others', tw['pool'] - 1)),
                la=me, lb=lb, a=a, b=b, cap=cap, cap_label=f'{C.cap_txt(cap)} of {unit} per subfield',
                aria=f'Two spectra on one axis: {me} above, {plain(t0["name"])} below', then=then,
                src='summary.json: twin (the full ranking is in twins.csv)')


def method(me, intro, steps):
    return dict(kind='method', theme='light', counter='Method', title='how we did it', headline='Every number here is an OpenAlex query you can rerun.',
                intro=intro, steps=steps, repo_head='Code, queries and data', repo=S.NOTE_URL, src='settings.py: the thresholds')


OA_STEP = ('Open access', 'Open access status gold, hybrid, diamond, green or bronze as it stands today, by publication year.')


def oa_note(o):
    """This year's open access share, split by status."""
    t = o['open']['this_year']
    return (f"Gold, hybrid or diamond: {pct1(t['gold'] + t['hybrid'] + t['diamond'])}. Green, a repository copy only: {pct1(t['green'])}. "
            f"Bronze, free to read with no open licence: {pct1(t['bronze'])}. Each paper is counted as it stands today.")


def deep_rows(more):
    out = []
    for r in more:
        title, source = S.DEEP_DISPLAY.get(r['id'], (r['title'], '' if r['source'].endswith('eBooks') else r['source']))
        out.append((r['year'], title, source))
    return out


# ---------------------------------------------------------------- university cards that need nothing but summary.json
def signature_card(o, Y):
    """None when no topic reaches the floor (a small university can have none)."""
    sig = o['signature']
    if not sig['rows']: return None
    s0 = sig['rows'][0]
    return dict(kind='bars', theme='strong', title='signature topic', kicker='Your signature', hero=pct(s0['share']),
                lead=f"of the world’s papers on {topic(s0['topic_id'], s0['topic'], False)} were yours this year: {n(s0['papers'])} of {n(s0['world'])}. "
                     f"That is {times(s0['times_usual'])} your usual share.",
                label=f'Share of the world’s {Y} papers, by topic', bold_first=True, maxv=100 * s0['share'],
                rows=bar_rows(sig['rows'][:6], lambda r: topic(r['topic_id'], r['topic']), 'papers', 'world'),
                note=f"Your share of all papers: {pct2(sig['usual_share'])}.", src='summary.json: signature (every topic is in topics.csv)')


def rising_card(o, Y):
    """The rising (or breakout) topic: its card, its label, this year's count, the topic's name and the first year of the series. None when no topic qualifies."""
    ri = o['rising'].get('top')
    if not ri: return None
    ser = {int(y): v for y, v in ri['series'].items()}; r0 = min(ser); now, prev, first = ser[Y], ser[Y - 1], ser[r0]
    rising = 'Breakout topic' if ri['breakout'] else 'Rising topic'; tp = topic(ri['topic_id'], ri['topic'], False)
    lead = (f'papers on {tp}. Last year: {n(prev)}. In {r0}: {n(first)}.' if ri['breakout'] else
            f'papers on {tp}, for the second year running. In {r0} there were {n(first)}.' if now == prev else
            f'papers on {tp}, up from {n(prev)} last year and {n(first)} in {r0}.')
    world = {int(y): v for y, v in (ri.get('world_series') or {}).items()}
    spec = dict(kind='cols', theme='light', title=rising.lower(), kicker=rising, hero=n(now), lead=lead,
                items=[(str(y), ser[y], n(ser[y])) for y in sorted(ser)], maxv=max(ser.values()), gap=14,
                note=f"That is {pct(ri['share_now'])} of your papers this year, up from {pct(ri['share_before'])} across {r0}–{str(Y - 1)[2:]}."
                     + (f' The world’s papers on the topic: {n(world[r0])} in {r0}, {n(world[Y])} this year.' if world else ''),
                src='summary.json: rising.top (every topic is in topics.csv)')
    return dict(spec=spec, label=rising, now=now, topic=tp, r0=r0)


def rising_step(o, ri, Y):
    return (ri['label'], f"Share of your papers, {Y} against {ri['r0']}–{str(Y - 1)[2:]}. {o['rising']['min_papers']}+ papers, up in at least "
                         f"{S.RISING_STEPS} of the last 5 years and not down this year, mostly from small teams.")


def open_card(o, Y):
    d = o['open']['open_access']; items = oa_items(d, Y); y0 = o['open']['first_year']
    return dict(kind='cols', theme='bright', title='open access', kicker='Open access', hero=pct(d[str(Y)]),
                lead=f"of your {Y} papers are open access so far." + (f" Of your {y0} papers, {pct(d[str(y0)])} are." if y0 < Y else ''),
                items=items, maxv=max(i[1] for i in items), note=oa_note(o),
                src='summary.json: open (counts by status are in open_access.csv)')


# ---------------------------------------------------------------- university
def university(slug, ed, o):
    Y = o['year']; me = ed['short']; name = plain(o['name']); home = ed['home']
    names = {r['country_code']: r['country'] for r in table(slug, 'citing_countries')}
    tw = o['twin']; mine = C.shares(tw['subfields']); cap = C.nice_cap(mine)
    cards = []
    add = lambda stem, spec: cards.append((stem, spec))

    add('cover', dict(kind='cover', theme='dark', title='cover', kicker=f'Your {Y} in research', name=name, sh=mine, cap=cap,
                      cap_label=f'{C.cap_txt(cap)} of your papers', spec_caption=f'Your research spectrum · {N_SUB} subfields, one line each',
                      aria=f'{me} papers in {Y} across {N_SUB} subfields, one line per subfield',
                      hook=f"{n(o['papers'])} journal papers this year. A new one every {pace(o['minutes_per_paper'])}.",
                      src='summary.json: papers, minutes_per_paper, twin.subfields'))

    sig = o['signature']; s0 = sig['rows'][0] if sig['rows'] else None
    if s0: add('signature', signature_card(o, Y))
    ri = rising_card(o, Y)
    if ri: add('rising', ri['spec'])
    d = o['open']['open_access']; y0 = o['open']['first_year']
    add('open', open_card(o, Y))

    fr = o['friendship']['rows']
    if fr:
        f0 = fr[0]; abroad = next((r for r in fr if r['country'] != o['country']), None)
        add('friendship', dict(kind='stairs', theme='light', title='longest friendship', kicker='Longest friendship', hero=str(Y - f0['since'] + 1), unit='years' if Y > f0['since'] else 'year',
                               lead=f"You and {the(f0['name'])} have published together every year since {f0['since']}. This year: {some(f0['joint_articles'], 'joint article')}.",
                               label='Unbroken runs of joint articles, by first year', y0=f0['since'], rows=[(r['since'], plain(r['name']), '') for r in fr],
                               note=f"Longest abroad: {the(abroad['name'])}, since {abroad['since']}." if abroad and abroad is not f0 else None,
                               src='summary.json: friendship (also friendships.csv)'))

    add('travelled', travelled(slug, o, f'{me} research', 'research published', names))

    fa = o['fans']; a0 = (fa['abroad'] or fa['home'] or [None])[0]
    if a0:
        where = names.get(a0['country'], '')
        where = '' if (a0['country'] == o['country'] or not where or where in a0['name']) else f" in {country(a0['country'], names)}"
        tail = 'Your biggest fan.' if not fa['abroad'] else 'Your biggest fan anywhere.' if fa['top_is_abroad'] else f'Your biggest fan outside {home}.'
        fan_rows = lambda rs: bar_rows(rs[:3], lambda r: plain(r['name']), 'citing', 'papers')
        sec = fa.get('secret_admirer'); aside = None
        if sec and sec['id'] == a0['id']: aside = ('Secret admirer.', 'There is no joint work on record between the two of you.')
        elif sec:
            who = the(sec['name'])
            aside = ('Secret admirer.', f"{who[0].upper() + who[1:]}: {pct1(sec['share'])} of its papers cite {me} ({n(sec['citing'])} of {n(sec['papers'])}), "
                                        'and there is no joint work on record.')
        add('fan', dict(kind='groups', theme='light', title='biggest fan', kicker='Biggest fan', hero=pct(a0['share']),
                        lead=f"of this year’s papers from {the(a0['name'])}{where} cite {me} research, joint work aside: {n(a0['citing'])} of {n(a0['papers'])}. {tail}",
                        maxv=100 * max(r['share'] for r in fa['abroad'][:3] + fa['home'][:3]),
                        groups=[(label, fan_rows(rows)) for label, rows in (('Biggest fans abroad', fa['abroad']), (f'Biggest fans in {home}', fa['home'])) if rows],
                        aside=aside, src='summary.json: fans (every university is in fans.csv)'))

    add('twin', twin_card(o, me, 'university', 'papers', 'Your research twin', 'universities',
                          lambda lb, others: f'of your papers and {poss(lb)} fall in the same subfields. No closer match among the other {n(others)} universities.', 'research twin'))

    dc = o['deep_cuts']; old = dc['oldest']; skipped = dc.get('skipped') or []
    if old:
        add('deep-cuts', dict(kind='list', theme='light', title='deep cuts', kicker='Deep cuts', hero=str(old['year']),
                              lead=(S.DEEP_LEAD[slug].format(age=Y - old['year']) if slug in S.DEEP_LEAD else
                                    f"The oldest work your papers cited this year: {old['title'].rstrip('. ')}."),
                              label='More of the oldest works you cited', rows=deep_rows(dc['more']),
                              note=(f"Left out: one record dated {skipped[0]['year']} with no title." if len(skipped) == 1 else
                                    f'Left out: {len(skipped)} older records with no title.' if skipped else None),
                              src='summary.json: deep_cuts (also oldest_cited.csv)'))

    stats = [('Papers', n(o['papers']), f"one every {pace(o['minutes_per_paper'])}"),
             ('Open access', pct(d[str(Y)]), f"so far, against {pct(d[str(y0)])} of your {y0} papers")]
    if s0: stats.append(('Signature', pct(s0['share']), f"of the world’s papers on {topic(s0['topic_id'], s0['topic'], False)}"))
    if ri: stats.append((ri['label'], n(ri['now']), f"papers on {ri['topic']}"))
    stats += [('Research twin', pct1(tw['twin']['overlap']), plain(tw['twin']['name'])), ('Cited from', n(o['travelled']['countries']), 'countries and territories')]
    add('recap', dict(kind='recap', theme='dark', title='recap', kicker=f'Your {Y}, wrapped', name=name, sh=mine, cap=cap, aria=f'{me} research spectrum, {Y}',
                      stats=stats, foot=f'Every number here is an OpenAlex query that anyone can open, check and rerun: {S.NOTE_URL}', src='the cards before this one'))

    steps = []
    if s0: steps.append(('Signature', f"Your papers on a topic ÷ the world’s, {Y}. Topics with {sig['min_papers']}+ of your papers, at least half from small teams "
                                      f"({S.SMALL_TEAM} or fewer institutions)."))
    if ri: steps.append(rising_step(o, ri, Y))
    steps.append(OA_STEP)
    if fr: steps.append(('Longest friendship', f'A joint article from a small team every calendar year, counting back from {Y}.'))
    steps.append(('Where it travelled', f"Every {Y} work that cites a {me} work published since {o['travelled']['cited_since']}, by country of its authors."))
    if a0: steps.append(('Biggest fan', f"Share of a university’s {Y} small-team papers that cite {me} work from {S.FAN_CITED_SINCE} on. "
                                        f"Left out: papers with a {me} author, and {me} work the university helped write. {fa['min_papers']}+ papers, {fa['min_citing']}+ citing you."))
    steps.append(('Research twin', f"For each of {N_SUB} subfields, the smaller of the two shares of {Y} papers, added up. {n(tw['pool'])} universities with {S.MIN_PAPERS}+ papers."))
    if old: steps.append(('Deep cuts', f'The works your {Y} papers cite, oldest first.'))
    add('how', method(me, f"“Papers” are {Y} articles and reviews in journals on the CWTS core list (the journals behind the core counts of the Leiden Ranking "
                          f"Open Edition), with at least one {me} author.", steps))
    return cards


# ---------------------------------------------------------------- publisher
def publisher(slug, ed, o):
    Y = o['year']; me = ed['short']; name = plain(o['name']); home = ed['home']; adj = ed.get('home_adj', home)
    names = {r['country_code']: r['country'] for r in table(slug, 'citing_countries') + table(slug, 'author_countries')}
    tw = o['twin']; mine = C.shares(tw['subfields']); cap = C.nice_cap(mine)
    cards = []
    add = lambda stem, spec: cards.append((stem, spec))

    add('cover', dict(kind='cover', theme='dark', title='cover', kicker=f'Your {Y} in research · publisher edition', name=name, sh=mine, cap=cap,
                      cap_label=f'{C.cap_txt(cap)} of your papers', spec_caption=f'Your publishing spectrum · {N_SUB} subfields, one line each',
                      aria=f'{me} papers in {Y} across {N_SUB} subfields, one line per subfield',
                      hook=f"{n(o['papers'])} papers in {some(o['journals'], 'journal')} this year. A new one every {pace(o['minutes_per_paper'])}.",
                      phone=dict(title_size=42), src='summary.json: papers, journals, minutes_per_paper, twin.subfields'))

    ht = o['home_turf']; h0 = ht['topics'][0] if ht['topics'] else None
    if h0:
        turf = lambda rs: bar_rows(rs[:3], lambda r: topic(r['id'], r['name']), 'papers', 'all')
        add('home-turf', dict(kind='groups', theme='strong', title='home turf', kicker='Home turf', hero=pct(h0['share']),
                              lead=f"of {home}’s papers on {topic(h0['id'], h0['name'], False)} appeared in your journals this year: {n(h0['papers'])} of {n(h0['all'])}.",
                              maxv=100 * h0['share'],
                              groups=[(label, turf(rows)) for label, rows in ((f'Your share of {adj} papers, by topic', ht['topics']), ('By subfield', ht['subfields'])) if rows],
                              aside=('Across all fields:', f"{pct(ht['in_your_journals'] / ht['all_home_papers'])} of papers with an author at {a(adj)} {adj} institution appeared "
                                                           f"in your journals ({n(ht['in_your_journals'])} of {n(ht['all_home_papers'])})."),
                              phone=dict(hero_size=112), post=dict(columns=1, maxpx=250, max_rows=2),
                              src='summary.json: home_turf (also home_turf_topics.csv, home_turf_subfields.csv)'))

    ws = o['world_stage']; w0 = ws['rows'][0] if ws['rows'] else None
    if w0:
        add('world-stage', dict(kind='bars', theme='light', title='world stage', kicker='World stage', hero=pct(w0['share']),
                                lead=f"of the world’s papers on {topic(w0['topic_id'], w0['topic'], False)} appeared in your journals this year: {n(w0['papers'])} of {n(w0['world'])}. "
                                     f"That is {times(w0['times_usual'])} your usual share.",
                                label=f'Share of the world’s {Y} papers, by topic', bold_first=True, maxv=100 * w0['share'],
                                rows=bar_rows(ws['rows'][:6], lambda r: topic(r['topic_id'], r['topic']), 'papers', 'world'),
                                note=f"Your share of all papers: {pct2(ws['usual_share'])}.", src='summary.json: world_stage (also world_stage_topics.csv)'))

    d = o['open']['open_access']; items = oa_items(d, Y, mark_peak=True)
    yb = max(Y - 5, o['open']['first_year'])                  # the year to compare with: five years back, or the first year there is
    add('open', dict(kind='cols', theme='bright', title='open access', kicker='Open access', hero=pct(d[str(Y)]),
                     lead='of this year’s papers are open access so far.' + (f' Of your {yb} papers, {pct(d[str(yb)])} are.' if yb < Y else ''),
                     items=items, maxv=max(i[1] for i in items), note=oa_note(o),
                     src='summary.json: open (counts by status are in open_access.csv)'))

    au = o['authors']; top = au['top']; second = next((r for r in top if r['code'] != ed['home_code']), None)
    add('authors', dict(kind='bars', theme='dark', title='who writes for you', kicker='Who writes for you', hero=n(au['countries']),
                        lead=f"countries and territories had an author in your journals this year. {pct(au['home_share'])} of papers have an author in {home}"
                             + (f", and {pct(second['papers'] / o['papers'])} have one in {country(second['code'], names)}." if second else '.'),
                        label='Papers, by country of their authors', maxv=top[0]['papers'], map={r['country_code']: int(r['papers']) for r in table(slug, 'author_countries')},
                        map_aria='World map of dots, bigger where more authors are; most are in ' + ', '.join(r['country'] for r in top[:3]),
                        rows=[(r['country'], r['papers'], n(r['papers'])) for r in top], map_unit='Papers per country',
                        note=f"{some(au['no_country'], 'paper')} of the {n(o['papers'])} list no country." if au.get('no_country', 0) >= .01 * o['papers'] else None,
                        src='summary.json: authors; map from author_countries.csv'))

    cn = o['contributors']; co = cn['rows']
    if co:
        c0 = co[0]; most = cn.get('most_this_year') or max(co, key=lambda r: r['papers']); ad = cn.get('addresses') or {}
        thin = (f"Before {ad['half_from']}, fewer than half of your papers carry an address in OpenAlex, so the start years mark gaps in the record more than history."
                if ad.get('half_from') and ad['half_from'] > c0['since'] else 'Early address records are patchy, so a run may be longer than the record shows.')
        add('contributor', dict(kind='stairs', theme='light', title='longest run on record', kicker='Longest run on record', hero=str(Y - c0['since'] + 1), unit='years' if Y > c0['since'] else 'year',
                                lead=f"Researchers at {the(c0['name'])} have published in your journals every year since at least {c0['since']}. This year: {some(c0['papers'], 'paper')}.",
                                label='Unbroken runs of papers in your journals, by first year on record', y0=c0['since'], rows=[(r['since'], plain(r['name']), '') for r in co],
                                note=(f"Most papers this year: {the(most['name'])}, {n(most['papers'])}. " if most['id'] != c0['id'] else '') + thin,
                                post=dict(max_rows=6), src='summary.json: contributors (also contributors.csv, addresses_by_year.csv)'))

    add('travelled', travelled(slug, o, 'your journals', 'anything in your journals', names))

    blurb = S.TWIN_BLURB.get(slug)
    add('twin', twin_card(o, me, 'publisher', 'papers', 'Your subject twin', 'publishers',
                          lambda lb, others: 'of your papers and theirs fall in the same subfields. ' + (f'Your closest match among the other {n(others)} publishers is {blurb}.' if blurb else
                                                                                                       f'No closer match among the other {n(others)} publishers.'), 'subject twin'))

    ar = o['archive']; old = ar['oldest']
    if old:
        add('deep-cut', dict(kind='list', theme='light', title='deep cut', kicker='Deep cut', hero=str(old['year']),
                             lead=(S.DEEP_LEAD[slug].format(age=Y - old['year']) if slug in S.DEEP_LEAD else
                                   f"The oldest paper in your journals that was cited this year: {old['title'].rstrip('. ')}."),
                             label=f'More from the archive, cited in {Y}', rows=deep_rows(ar['more']), src='summary.json: archive (also archive_cited.csv)'))

    stats = [('Papers', n(o['papers']), f"in {some(o['journals'], 'journal')}")]
    if h0: stats.append(('Home turf', pct(h0['share']), f"of {home}’s papers on {topic(h0['id'], h0['name'], False)}"))
    if w0: stats.append(('World stage', pct(w0['share']), f"of the world’s papers on {topic(w0['topic_id'], w0['topic'], False)}"))
    stats += [('Open access', pct(d[str(Y)]), 'so far' + (f', against {pct(d[str(yb)])} of your {yb} papers' if yb < Y else '')),
              ('Authors from', n(au['countries']), 'countries and territories'),
              ('Subject twin', pct1(tw['twin']['overlap']), plain(tw['twin']['name']))]
    add('recap', dict(kind='recap', theme='dark', title='recap', kicker=f'Your {Y}, wrapped', name=name, sh=mine, cap=cap, aria=f'{me} publishing spectrum, {Y}',
                      stats=stats, foot=f'Every number here is an OpenAlex query that anyone can open, check and rerun: {S.NOTE_URL}', src='the cards before this one'))

    steps = []
    if h0: steps.append(('Home turf', f"{Y} papers in any journal with an author at {a(adj)} {adj} institution: those in your journals ÷ all of them. {ht['min_papers']}+ in your journals."))
    if w0: steps.append(('World stage', f"Papers in your journals on a topic ÷ the world’s papers on it in any journal, {Y}. Topics with {ws['min_papers']}+ of your papers."))
    steps += [OA_STEP, ('Who writes for you', f'Your {Y} papers, by country of their authors. Bigger dots, more papers.')]
    if co: steps.append(('Longest run on record', f'At least one paper in your journals with an address at the organization, every calendar year counting back from {Y}. Counted, not read.'))
    steps += [('Where it travelled', f"Every {Y} work that cites something your journals have published since {o['travelled']['cited_since']}, by country of its authors."),
              ('Subject twin', f"For each of {N_SUB} subfields, the smaller of the two shares of {Y} papers, added up. {n(tw['pool'])} publishers with {S.MIN_PAPERS}+ papers.")]
    if old: steps.append(('Deep cut', f'Your journals’ papers, oldest first, keeping those cited at least once in {Y}.'))
    add('how', method(me, f"“Papers” are articles and reviews published in {Y} in {poss(name)} journals.", steps))
    return cards


# ---------------------------------------------------------------- funder
def funder(slug, ed, o):
    Y = o['year']; me = ed['short']; name = o['name']; home = ed['home']; pubs = o['publications']
    yrs = o['award_years'].split('-'); span = f'{yrs[0]}–{yrs[1][2:]}'
    tw = o['twin']; mine = C.shares(tw['subfields']); cap = C.nice_cap(mine)
    cards = []
    add = lambda stem, spec: cards.append((stem, spec))

    add('cover', dict(kind='cover', theme='dark', title='cover', kicker=f'Your {Y} in research · funder edition', name=name, sh=mine, cap=cap,
                      cap_label=f'{C.cap_txt(cap)} of your awards', spec_caption=f'Your funding spectrum · {N_SUB} subfields, one line each',
                      aria=f'{me} awards starting {span} across {N_SUB} subfields, one line per subfield',
                      hook=f"{n(pubs)} publications thanked you this year. That is {round(o['per_day'])} a day.",
                      phone=dict(title_size=64), post=dict(title_size=56), src='summary.json: publications, per_day, twin.subfields'))

    v = o['vintage']; best = v.get('best_year')
    if best:
        by = {int(y): c for y, c in v['by_year'].items()}; first = min(Y - 18, best)
        marks = {first, best, Y} | {y for y in range(first, Y, 4) if abs(y - best) > 2 and Y - y > 2}
        big = v.get('biggest_grant') or {}; nxt = big.get('next_year')
        one = bool(big) and big['publications'] >= S.BIG_GRANT_SHARE * v['best_count']         # one grant carries much of the best year: say so
        add('vintage', dict(kind='cols', theme='light', title='best vintage', kicker='Best vintage', hero=str(best),
                            lead=f"Awards that began in {best} were behind {n(v['best_count'])} of this year’s publications, more than any other start year."
                                 + ((f" {n(big['publications'])} of them name one grant" + (f": {big['label']}." if big.get('label') else '.')) if one else ''),
                            label='This year’s publications, by start year of the award', gap=4, maxv=v['best_count'],
                            items=[(str(y) if y in marks else '', by.get(y, 0), n(by[y]) if y == best else '') for y in range(first, Y + 1)],
                            note=(f"Without that grant, {nxt['year']} leads with {n(nxt['publications'])}. " if one and nxt and nxt['publications'] > big['best_year_without_it'] else '')
                                 + f"Of the {n(pubs)}, {n(v['linked_to_an_award'])} name a specific {me} award and {n(v['with_a_dated_award'])} one with a start year on record. "
                                 'One that names awards from two years counts in both.',
                            post=dict(h=104),
                            src='summary.json: vintage (also vintage.csv)'))

    cf = o['cofunders']
    if cf:
        c0 = cf[0]
        add('cofunders', dict(kind='bars', theme='strong', title='in good company', kicker='In good company', hero=pct(c0['share']),
                              lead=f"of the publications that thanked you also thanked {the(c0['name'])}: {n(c0['publications'])} of {n(pubs)}.",
                              label='Funders acknowledged alongside you', maxv=c0['publications'], max_rows=6,
                              rows=[(S.SHORT_NAMES.get(r['id'], r['name']) if len(r['name']) > 48 else r['name'], r['publications'], n(r['publications'])) for r in cf[:6]],
                              phone=dict(maxpx=250), post=dict(maxpx=250, max_rows=5), src='summary.json: cofunders (also cofunders.csv)'))

    op = o['open']; sh = op['shares']; p1 = lambda k: f'{100 * sh[k]:.1f}'
    segs = [(f"Gold, hybrid or diamond ({p1('gold')}, {p1('hybrid')}, {p1('diamond')})", round(100 * (sh['gold'] + sh['hybrid'] + sh['diamond']), 1), 0),
            ('In a repository only (green)', round(100 * sh['green'], 1), 1),
            ('Free to read, no open licence (bronze)', round(100 * sh['bronze'], 1), 2),
            ('Closed', round(100 * sh['closed'], 1), None)]           # the last item of each: the shade of its piece of the bar; None draws an outline
    add('open', dict(kind='stack', theme='bright', title='free to read', kicker='Free to read', hero=pct(op['free_to_read']),
                     lead=f"of the publications that thanked you this year are free to read so far. {pct(sh['green'])} are in a repository only"
                          + (', most of them preprints.' if op['green_preprints'] > op['green'] / 2 else '.'),
                     label='By open access status', aria=', '.join(f'{s[0]} {s[1]}%' for s in segs), segs=segs, src='summary.json: open (also open_access.csv)'))

    re_ = o['reach']; top = re_['top']
    add('reach', dict(kind='bars', theme='light', title='where the work happens', kicker='Where the work happens', hero=n(re_['countries']),
                      lead=f"countries and territories have an author on a publication that thanked you this year. {pct(re_['home_share'])} include an author in {home}.",
                      label='Publications, by country of their authors', maxv=top[0]['publications'],
                      map={r['country_code']: int(r['publications']) for r in table(slug, 'author_countries')},
                      map_aria='World map of dots, bigger where more authors are; most are in ' + ' and '.join(r['country'] for r in top[:2]),
                      rows=[(r['country'], r['publications'], n(r['publications'])) for r in top], map_unit='Publications per country',
                      note=(f"{n(re_['no_country'])} of the {n(pubs)} list no country. Of the rest, {pct(re_['home_share_of_those_with_a_country'])} include an author in {home}."
                            if re_.get('no_country', 0) >= .01 * pubs else None),
                      src='summary.json: reach; map from author_countries.csv'))

    add('twin', twin_card(o, me, 'funder', 'awards', 'Portfolio twin', 'funders',
                          lambda lb, others: f'of your new awards and {poss(the(lb))} fall in the same subfields. Your closest match among the other {n(others)} funders.', 'portfolio twin'))

    steps = [('Funding spectrum', f'Your research awards starting {span}, by the subfield of their primary topic.')]
    if best: steps.append(('Best vintage', f'{Y} publications linked to a specific {me} award, by the award’s start year, as your own grant data or your grant records at '
                                           'Crossref give it. One that names awards from two years counts in both.'))
    if cf: steps.append(('In good company', 'The other funders acknowledged in the same publications.'))
    steps += [('Free to read', f'Your {Y} publications, by open access status.'),
              ('Where the work happens', f'Your {Y} publications, by country of their authors. Bigger dots, more publications.'),
              ('Portfolio twin', f"For each of {N_SUB} subfields, the smaller of the two shares of awards, added up. {n(tw['pool'])} funders with {S.MIN_PAPERS}+ research awards "
                                 f"starting {span} in their own data, with a topic on them.")]
    add('how', method(me, f"“Publications” are works of any type published in {Y} that acknowledge {name} as a funder; {pct(o['types']['articles_and_reviews'] / o['publications'])} are articles "
                          f"and reviews. Awards come from {poss(name)} own grant records, as OpenAlex holds them.", steps))
    return cards


# ---------------------------------------------------------------- write the files
BUILD = dict(university=university, publisher=publisher, funder=funder)
TEXT = ('kicker', 'name', 'hero', 'unit', 'lead', 'hook', 'who', 'label', 'spec_caption', 'cap_label', 'note', 'then', 'aside', 'rows', 'groups', 'items', 'stats',
        'segs', 'headline', 'intro', 'steps', 'foot', 'repo', 'src')


def build(slug):
    ed = S.EDITIONS[slug]; o = load(slug, 'summary'); Y = o['year']
    cards = [(stem, dict(spec, year=Y, foot_right='Data to ' + day(o['pulled']), title=f"{ed['short']} Wrapped {Y}: {spec['title']}"))
             for stem, spec in BUILD[ed['kind']](slug, ed, o)]
    for stem, spec in cards:                                    # an editor's sentence for one card's small print (settings.CARD_NOTES)
        extra = S.CARD_NOTES.get(slug, {}).get(stem)
        if extra: spec['note'] = ' '.join(x for x in (spec.get('note'), extra) if x)
    cards = [(stem, {k: v for k, v in spec.items() if v is not None}) for stem, spec in cards]
    numbered = [stem for stem, spec in cards if not spec.get('counter')]
    pal = C.palette(S.COLOURS.get(slug)); hard = C.colour_problems(pal)
    if hard: raise SystemExit(f'{slug}: the colours in settings.COLOURS would be hard to read.\n  ' + '\n  '.join(hard))
    out = os.path.join(ROOT, 'cards', slug)
    for shape in C.SHAPES:
        d = os.path.join(out, shape); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith('.html'): os.remove(os.path.join(d, f))
        for k, (stem, spec) in enumerate(cards, 1):
            idx = numbered.index(stem) + 1 if stem in numbered else 0
            with open(os.path.join(d, f'{k:02d}-{stem}.html'), 'w') as f: f.write(C.card(spec, idx, len(numbered), shape, pal))
    inner = ''.join(C.card_inner(spec, numbered.index(stem) + 1 if stem in numbered else 0, len(numbered), pal=pal) for stem, spec in cards)
    with open(os.path.join(out, 'all.html'), 'w') as f:
        f.write(C.page(f"{ed['short']} Wrapped {Y}", f'<div style="display:flex;flex-wrap:wrap;gap:24px;padding:24px;background:#808080">{inner}</div>'))
    with open(os.path.join(out, 'cards.json'), 'w') as f:
        json.dump([dict(card=f'{k:02d}-{stem}', kind=spec['kind'], **{key: spec[key] for key in TEXT if key in spec}) for k, (stem, spec) in enumerate(cards, 1)],
                  f, indent=1, ensure_ascii=False)
    return cards


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--house']
    if '--house' in sys.argv: S.COLOURS = {}
    for slug in args or list(S.EDITIONS):
        cards = build(slug)
        print(f'{slug}: {len(cards)} cards ->', os.path.join('cards', slug))
