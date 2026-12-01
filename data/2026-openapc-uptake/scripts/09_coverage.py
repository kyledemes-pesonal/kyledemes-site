"""How much of OpenAlex's gold and hybrid record OpenAPC covers: by publication year, by country (2023) and for each reporting
institution (2023). Agreement rows where the author opted out of open access are left out.
Writes results/coverage_by_year.csv, results/coverage_by_country_2023.csv, results/coverage_reporters_2023.csv,
results/coverage_summary.json."""
import collections, csv, json, statistics as st
from common import cache, clean_doi, read_csv, result, write_csv

ISO = {'DEU': 'DE', 'AUT': 'AT', 'CHE': 'CH', 'ITA': 'IT', 'NOR': 'NO', 'ESP': 'ES', 'SWE': 'SE', 'FIN': 'FI', 'FRA': 'FR', 'GBR': 'GB',
       'CZE': 'CZ', 'HUN': 'HU', 'SRB': 'RS', 'BEL': 'BE', 'USA': 'US', 'CAN': 'CA', 'QAT': 'QA', 'MWI': 'MW', 'THA': 'TH', 'VNM': 'VN',
       'GRC': 'GR', 'NLD': 'NL', 'LIE': 'LI', 'IRL': 'IE'}
inst = {r['institution']: r for r in read_csv('institutions.csv')}
with open(result('reporter_ids.csv'), encoding='utf-8') as f:
    oaid = {r['institution']: r['openalex_id'] for r in csv.DictReader(f) if r['openalex_id']}
works = {}
for l in open(cache('openalex_match.jsonl')):
    w = json.loads(l)
    if 'id' in w and w['doi']:
        works.setdefault(w['doi'], w)
for l in open(cache('openalex_merged.jsonl')):
    m = json.loads(l)
    if m.get('accepted'):
        works.setdefault(m['asked'], m['work'])
auth = {}
for l in open(cache('authorships_2023.jsonl')):
    a = json.loads(l); auth[a['id']] = a
recs = []   # (work, kind, institution, country ISO2)
counts = collections.Counter()
for fn, kind in (('apc_de.csv', 'fee'), ('ta.csv', 'ta')):
    for r in read_csv(fn):
        if kind == 'ta' and r['opt_out'] == 'TRUE':
            continue
        w = works.get(clean_doi(r['doi']))
        k = 'fee' if kind == 'fee' else ('ta_cost' if r['euro'] not in ('', 'NA') else 'ta_none')
        counts['rows'] += 1
        if not w:
            counts['not_found'] += 1; continue
        if w['type'] != 'article':
            counts['not_article'] += 1; continue
        if w['oa_status'] not in ('gold', 'hybrid'):
            counts['article_not_gold_hybrid'] += 1; continue
        recs.append((w, k, r['institution'], ISO.get(inst[r['institution']]['country'], inst[r['institution']]['country'])))
counts['gold_hybrid_articles_rows'] = len(recs)

# by publication year
with open(result('bases_by_year.csv'), encoding='utf-8') as f:
    base = {int(r['year']): int(r['gold']) + int(r['hybrid']) for r in csv.DictReader(f)}
priced, anyw, noUK_priced, noUK_any = (collections.defaultdict(set) for _ in range(4))
for w, k, i, c in recs:
    y = w['year']; anyw[y].add(w['id'])
    if k != 'ta_none': priced[y].add(w['id'])
    if c != 'GB':
        noUK_any[y].add(w['id'])
        if k != 'ta_none': noUK_priced[y].add(w['id'])
write_csv(result('coverage_by_year.csv'), [{'year': y, 'gold_hybrid_articles': base[y], 'in_openapc': len(anyw[y]), 'with_price': len(priced[y]),
    'share_in_openapc': round(len(anyw[y]) / base[y], 5), 'share_with_price': round(len(priced[y]) / base[y], 5),
    'share_with_price_without_uk_reporters': round(len(noUK_priced[y]) / base[y], 5)} for y in range(2012, 2026)])

# by country, 2023: reported by the country's own institutions AND with an author there; also any reporter with an author there
Y = 2023
with open(result('bases_by_country.csv'), encoding='utf-8') as f:
    cb = {r['country_code']: (r['country'], int(r['articles'])) for r in csv.DictReader(f) if int(r['year']) == Y}
own, own_priced, author_view, own_all = (collections.defaultdict(set) for _ in range(4))
for w, k, i, c in recs:
    if w['year'] != Y:
        continue
    ctry = set(auth.get(w['id'], {}).get('countries', []))
    own_all[c].add(w['id'])
    if c in ctry:
        own[c].add(w['id'])
        if k != 'ta_none': own_priced[c].add(w['id'])
    for x in ctry:
        author_view[x].add(w['id'])
top20 = [cc for cc, _ in sorted(cb.items(), key=lambda kv: -kv[1][1])[:20]]
rows = []
for cc in sorted(set(top20) | {c for c in own_all if c in cb}, key=lambda c: -cb[c][1]):
    n = cb[cc][1]
    rows.append({'country_code': cc, 'country': cb[cc][0], 'top20_producer': int(cc in top20), 'gold_hybrid_articles_with_an_author_there': n,
                 'reported_by_own_institutions_with_an_author_there': len(own[cc]), 'of_which_with_price': len(own_priced[cc]),
                 'reported_by_own_institutions_any_authors': len(own_all[cc]),
                 'share_reported_by_own_institutions': round(len(own[cc]) / n, 5), 'share_with_price': round(len(own_priced[cc]) / n, 5),
                 'in_openapc_from_any_reporter': len(author_view[cc]), 'share_in_openapc_from_any_reporter': round(len(author_view[cc]) / n, 5)})
write_csv(result('coverage_by_country_2023.csv'), rows)

# reporting institutions, 2023: share of the articles where it is a corresponding institution that it reported
with open(result('corresponding_institutions_2023.csv'), encoding='utf-8') as f:
    corr = {r['institution_id']: int(r['articles']) for r in csv.DictReader(f)}
rep, fee_inst = collections.defaultdict(set), {r['institution'] for r in read_csv('apc_de.csv')}
for w, k, i, c in recs:
    if w['year'] == Y and i in oaid and oaid[i] in auth.get(w['id'], {}).get('corresponding_institution_ids', []):
        rep[i].add(w['id'])
reported_any = {i for w, k, i, c in recs if w['year'] == Y}
rrows = []
for i in reported_any:
    if i in oaid and corr.get(oaid[i], 0) >= 100:
        rrows.append({'institution_country': inst[i]['country'], 'openalex_id': oaid[i], 'sends_fee_data': int(i in fee_inst),
                      'corresponding_gold_hybrid_2023': corr[oaid[i]], 'reported_as_corresponding': len(rep[i]),
                      'share': round(len(rep[i]) / corr[oaid[i]], 4)})
rrows.sort(key=lambda r: r['share'])
write_csv(result('coverage_reporters_2023.csv'), rrows)
med = lambda xs: round(100 * st.median(xs), 1) if xs else None
nonCA = [r for r in rrows if r['institution_country'] != 'CAN']
gates = [w for w, k, i, c in recs if w['year'] == Y and i == 'Bill & Melinda Gates Foundation']
summary = {'rows': dict(counts), 'reporters_2023': len(rrows), 'median_share_all': med([r['share'] for r in rrows]),
           'reporters_2023_outside_canada': len(nonCA), 'median_share_outside_canada': med([r['share'] for r in nonCA]),
           'median_share_by_country': {c: (len(v), med(v)) for c in sorted({r['institution_country'] for r in rrows})
                                       for v in [[r['share'] for r in rrows if r['institution_country'] == c]]},
           'canada_reporters_with_fee_data': sum(r['sends_fee_data'] for r in rrows if r['institution_country'] == 'CAN'),
           'gates_2023_articles': len({w['id'] for w in gates}),
           'gates_2023_articles_with_us_author': len({w['id'] for w in gates if 'US' in auth.get(w['id'], {}).get('countries', [])}),
           'authorships_fetched_2023': len(auth)}
json.dump(summary, open(result('coverage_summary.json'), 'w'), indent=1)
print(json.dumps(summary, indent=1)); print(open(result('coverage_by_year.csv')).read())
for r in rows: print(r['country'], r['gold_hybrid_articles_with_an_author_there'], r['reported_by_own_institutions_with_an_author_there'], r['of_which_with_price'], r['share_reported_by_own_institutions'], r['in_openapc_from_any_reporter'], r['share_in_openapc_from_any_reporter'])
