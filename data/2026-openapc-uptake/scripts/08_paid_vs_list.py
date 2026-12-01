"""Fee paid (OpenAPC, euros) against the list price OpenAlex holds for the same article (apc_list, in euros).
Writes results/paid_vs_list_by_pub_year.csv (chart 2), results/paid_vs_list_by_publisher.csv (chart 3),
results/paid_vs_list_summary.json."""
import collections, json, statistics as st
from common import cache, read_csv, result, write_csv

R = [r for r in read_csv('joined.csv') if r['match']]
src = {}
for l in open(cache('sources_apc.jsonl')):
    s = json.loads(l); src[s['id'].rsplit('/', 1)[-1]] = s
def q(xs, p):  # linear interpolation (R type 7)
    xs = sorted(xs); k = p * (len(xs) - 1); i = int(k)
    return xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * (k - i)
def summ(rs):
    rs = [r for r in rs if r['ratio']]; xs = [float(r['ratio']) for r in rs]; n = len(xs)
    if not n:
        return {'articles': 0}
    return {'articles': n, 'median_pct': round(100 * st.median(xs), 2), 'p25_pct': round(100 * q(xs, .25), 2), 'p75_pct': round(100 * q(xs, .75), 2),
            'share_more_than_10pct_below': round(sum(x < .9 for x in xs) / n, 4), 'share_within_10pct': round(sum(.9 <= x <= 1.1 for x in xs) / n, 4),
            'share_more_than_10pct_above': round(sum(x > 1.1 for x in xs) / n, 4),
            'share_list_price_for_pub_year': round(sum(r['list_for_pub_year'] == '1' for r in rs) / n, 4),
            'sum_paid_eur': round(sum(float(r['euro']) for r in rs)), 'sum_list_eur': round(sum(float(r['list_eur']) for r in rs))}
by_pub = [{'pub_year': y, **summ([r for r in R if r['year'] == str(y)])} for y in range(2012, 2026)]
write_csv(result('paid_vs_list_by_pub_year.csv'), by_pub)

rec = [r for r in R if 2021 <= int(r['period']) <= 2025]      # articles paid 2021 to 2025
NAMES = {'MDPI AG': 'MDPI', 'Frontiers Media SA': 'Frontiers', 'Springer Nature': 'Springer Nature', 'Elsevier BV': 'Elsevier',
         'Public Library of Science (PLoS)': 'PLOS', 'Copernicus GmbH': 'Copernicus', 'Oxford University Press (OUP)': 'Oxford University Press',
         'Wiley-Blackwell': 'Wiley', 'Institute of Electrical & Electronics Engineers (IEEE)': 'IEEE', 'Informa UK Limited': 'Taylor & Francis',
         'BMJ': 'BMJ', 'American Chemical Society (ACS)': 'American Chemical Society'}
top = [p for p, _ in collections.Counter(r['publisher_openapc'] for r in rec if r['ratio']).most_common(12)]
write_csv(result('paid_vs_list_by_publisher.csv'), [{'publisher': NAMES.get(p, p), 'publisher_openapc': p, **summ([r for r in rec if r['publisher_openapc'] == p])} for p in top])

ctry = [c for c, _ in collections.Counter(r['country'] for r in rec if r['ratio']).most_common(10)]
pre = [r for r in R if r['year'] and 2012 <= int(r['year']) <= 2018]
pre_prices = collections.defaultdict(set)
for r in pre:
    if r['list_value']:
        pre_prices[r['source_id']].add((r['list_value'], r['list_currency']))
rise = []
for s in {r['source_id'] for r in pre if r['list_value']}:
    ys = {int(x['year']): x['price'] for x in (src.get(s, {}).get('apc_usd_by_year') or []) if x.get('price')}
    if ys and ys[min(ys)] > 0:
        rise.append(ys[max(ys)] / ys[min(ys)])
dia = [r for r in R if r['oa_status'] == 'diamond']
hyb = [r for r in R if r['is_hybrid'] == 'TRUE']
y19 = [r for r in R if r['list_value'] and r['year'] and 2019 <= int(r['year']) <= 2025]
VAT = {'DEU': 1.19, 'FRA': 1.20, 'SWE': 1.25, 'FIN': 1.24, 'AUT': 1.20, 'CHE': 1.081, 'ITA': 1.22, 'ESP': 1.21}  # standard rates
def vat_check(c):
    rs = [r for r in rec if r['country'] == c and r['ratio']]
    above = [r for r in rs if float(r['ratio']) > 1.1]
    at_vat = lambda r: abs(float(r['ratio']) / VAT[c] - 1) <= 0.04
    return {'articles': len(rs), 'more_than_10pct_above': len(above),
            'of_those_within_4pct_of_list_plus_vat': round(sum(at_vat(r) for r in above) / len(above), 3) if above else None,
            'all_within_4pct_of_list_plus_vat': round(sum(at_vat(r) for r in rs) / len(rs), 3),
            'all_within_4pct_of_list': round(sum(abs(float(r['ratio']) - 1) <= 0.04 for r in rs) / len(rs), 3)}
out = {
    'vat_check_2021_2025': {c: vat_check(c) for c in VAT},
    'fee_rows': len(read_csv('joined.csv')), 'matched': len(R), 'matched_same_doi': sum(r['match'] == 'same_doi' for r in R),
    'matched_merged_doi': sum(r['match'] == 'merged' for r in R),
    'same_doi_apc_paid_equals_openapc': sum(1 for r in R if r['match'] == 'same_doi' and r['paid_currency'] == 'EUR' and abs(float(r['paid_value']) - float(r['euro'])) < 1.01),
    'merged_doi_apc_paid_equals_openapc': sum(1 for r in R if r['match'] == 'merged' and r['paid_currency'] == 'EUR' and r['paid_value'] and abs(float(r['paid_value']) - float(r['euro'])) < 1.01),
    'paid_2021_2025': summ(rec),
    'paid_2021_2025_list_price_for_pub_year': summ([r for r in rec if r['list_for_pub_year'] == '1']),
    'paid_2021_2025_list_price_not_for_pub_year': summ([r for r in rec if r['list_for_pub_year'] == '0']),
    'paid_2021_2025_gates_foundation': summ([r for r in rec if r['institution'] == 'Bill & Melinda Gates Foundation']),
    'paid_2021_2025_by_payer_country': {c: summ([r for r in rec if r['country'] == c]) for c in ctry},
    'published_2012_2018': summ(pre),
    'published_2012_2018_rows_with_list_price_for_pub_year': sum(r['list_for_pub_year'] == '1' for r in pre if r['list_value']),
    'published_2012_2018_journals_with_list_price': len(pre_prices),
    'published_2012_2018_journals_with_one_list_price': sum(1 for v in pre_prices.values() if len(v) == 1),
    'published_2019_2025_share_with_list_price_for_pub_year': round(sum(r['list_for_pub_year'] == '1' for r in y19) / len(y19), 4),
    'journals_with_year_prices_latest_over_earliest_median': round(st.median(rise), 3) if rise else None,
    'hybrid_rows': len(hyb), 'hybrid_share_without_list_price': round(sum(1 for r in hyb if not r['list_eur']) / len(hyb), 4),
    'labelled_diamond': len(dia), 'labelled_diamond_median_paid_eur': st.median(float(r['euro']) for r in dia),
    'labelled_diamond_journal_no_fee_on_record': sum(1 for r in dia if r['journal_fee_on_record'] == ''),
    'labelled_diamond_journal_fee_zero': sum(1 for r in dia if r['journal_fee_on_record'] not in ('',) and float(r['journal_fee_on_record']) == 0),
    'labelled_diamond_top_journals': collections.Counter(r['journal'] for r in dia).most_common(5),
}
json.dump(out, open(result('paid_vs_list_summary.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'paid_2021_2025_by_payer_country'}, indent=1))
for r in by_pub: print(r['pub_year'], r['articles'], r['median_pct'], r['p25_pct'], r['p75_pct'], r['share_within_10pct'], r['share_list_price_for_pub_year'])
print(open(result('paid_vs_list_by_publisher.csv')).read())
