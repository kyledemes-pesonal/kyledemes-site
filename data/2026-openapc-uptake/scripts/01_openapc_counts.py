"""Counts from OpenAPC alone (no API calls): who reports, how much, with or without a per-article cost.
Writes results/openapc_summary.json, results/reporting_by_year.csv (chart 1), results/country_table_2020_2024.csv,
results/hybrid_share_by_year.csv."""
import collections, json
from common import read_csv, result, write_csv

inst = {r['institution']: r for r in read_csv('institutions.csv')}
fee = read_csv('apc_de.csv')
ta_all = read_csv('ta.csv')
opt_out = [r for r in ta_all if r['opt_out'] == 'TRUE']      # authors who opted out of open access under the agreement
ta = [r for r in ta_all if r['opt_out'] != 'TRUE']
contracts = read_csv('contracts.csv')
has_cost = lambda r: r['euro'] not in ('', 'NA')
country = lambda r: inst[r['institution']]['country']

# by year: articles and institutions
by = collections.defaultdict(lambda: {'fee': 0, 'ta_cost': 0, 'ta_none': 0, 'inst_fee': set(), 'inst_priced': set(), 'inst_any': set()})
for r in fee:
    b = by[int(r['period'])]; b['fee'] += 1; b['inst_fee'].add(r['institution']); b['inst_priced'].add(r['institution']); b['inst_any'].add(r['institution'])
for r in ta:
    b = by[int(r['period'])]; b['inst_any'].add(r['institution'])
    if has_cost(r):
        b['ta_cost'] += 1; b['inst_priced'].add(r['institution'])
    else:
        b['ta_none'] += 1
rows = []
for y in sorted(by):
    b = by[y]; tot = b['fee'] + b['ta_cost'] + b['ta_none']
    rows.append({'year': y, 'fee_paid_by_article': b['fee'], 'agreement_with_cost': b['ta_cost'], 'agreement_no_cost': b['ta_none'],
                 'total': tot, 'share_no_per_article_cost': round(b['ta_none'] / tot, 4),
                 'institutions_sending_fees': len(b['inst_fee']), 'institutions_sending_any_price': len(b['inst_priced']),
                 'institutions_in_openapc': len(b['inst_any'])})
write_csv(result('reporting_by_year.csv'), rows)

# country table, 2020-2024
ct = collections.defaultdict(lambda: {'fee': 0, 'ta': 0, 'ta_cost': 0, 'i_fee': set(), 'i_priced': set(), 'i_any': set()})
for r in fee:
    if 2020 <= int(r['period']) <= 2024:
        c = ct[country(r)]; c['fee'] += 1; c['i_fee'].add(r['institution']); c['i_priced'].add(r['institution']); c['i_any'].add(r['institution'])
for r in ta:
    if 2020 <= int(r['period']) <= 2024:
        c = ct[country(r)]; c['ta'] += 1; c['i_any'].add(r['institution'])
        if has_cost(r):
            c['ta_cost'] += 1; c['i_priced'].add(r['institution'])
write_csv(result('country_table_2020_2024.csv'), sorted(
    [{'country': k, 'institutions_in_openapc': len(v['i_any']), 'institutions_sending_any_price': len(v['i_priced']),
      'institutions_sending_fees': len(v['i_fee']), 'fee_paid_by_article': v['fee'], 'agreement_articles': v['ta'],
      'agreement_with_cost': v['ta_cost']} for k, v in ct.items()], key=lambda x: -(x['fee_paid_by_article'] + x['agreement_articles'])))

# hybrid share of fee-paid articles: all reporters, without UK reporters, and a fixed group of institutions
early = {r['institution'] for r in fee if 2014 <= int(r['period']) <= 2016}
late = {r['institution'] for r in fee if 2022 <= int(r['period']) <= 2024}
panel = early & late
def hyb(rs, y):
    xs = [r for r in rs if int(r['period']) == y]
    return round(sum(r['is_hybrid'] == 'TRUE' for r in xs) / len(xs), 4) if xs else None
noGB = [r for r in fee if country(r) != 'GBR']
pan = [r for r in fee if r['institution'] in panel]
write_csv(result('hybrid_share_by_year.csv'), [{'year': y, 'all_reporters': hyb(fee, y), 'without_uk_reporters': hyb(noGB, y),
                                                'same_institutions_2014_16_and_2022_24': hyb(pan, y)} for y in range(2012, 2026)])

gates = [r for r in fee if r['institution'] == 'Bill & Melinda Gates Foundation']
uk = [r for r in fee if country(r) == 'GBR']
priced_contracts = [r for r in contracts if has_cost(r)]
de_by = lambda rs: sum(1 for r in rs if 2020 <= int(r['period']) <= 2024)
summary = {
    'fee_articles': len(fee), 'fee_institutions': len({r['institution'] for r in fee}),
    'fee_total_eur': round(sum(float(r['euro']) for r in fee)),
    'fee_rows_without_doi': sum(1 for r in fee if r['doi'] in ('', 'NA')),
    'agreement_rows_all': len(ta_all), 'agreement_rows_opt_out': len(opt_out), 'agreement_articles': len(ta),
    'agreement_articles_with_cost': sum(1 for r in ta if has_cost(r)),
    'agreement_institutions': len({r['institution'] for r in ta}),
    'openapc_readme_headline_articles': len(fee) + sum(1 for r in ta_all if has_cost(r)),
    'openapc_readme_headline_eur': round(sum(float(r['euro']) for r in fee) + sum(float(r['euro']) for r in ta_all if has_cost(r))),
    'gates_fee_articles': len(gates), 'gates_years': [min(int(r['period']) for r in gates), max(int(r['period']) for r in gates)],
    'uk_fee_articles': len(uk), 'uk_institutions': len({r['institution'] for r in uk}), 'uk_last_year': max(int(r['period']) for r in uk),
    'uk_agreement_rows': sum(1 for r in ta_all if country(r) == 'GBR'),
    'uk_agreement_last_year': max(int(r['period']) for r in ta_all if country(r) == 'GBR'),
    'hybrid_panel_institutions': len(panel),
    'germany_2020_2024_articles': de_by([r for r in fee + ta if country(r) == 'DEU']),
    'all_2020_2024_articles': de_by(fee + ta),
    'europe_2020_2024_articles': de_by([r for r in fee + ta if inst[r['institution']]['continent'] == 'EUROPE']),
    'contracts_institution_rows': len(contracts), 'contracts_with_cost_rows': len(priced_contracts),
    'contracts_with_cost_distinct_agreements': len({r['identifier'] for r in priced_contracts}),
    'contracts_with_cost_institutions': len({r['institution'] for r in priced_contracts}),
    'contracts_with_cost_eur': round(sum(float(r['euro']) for r in priced_contracts)),
    'contracts_with_cost_rows_by_country': collections.Counter(inst.get(r['institution'], {}).get('country', 'NA') for r in priced_contracts).most_common(),
}
json.dump(summary, open(result('openapc_summary.json'), 'w'), indent=1)
print(json.dumps(summary, indent=1))
for r in rows:
    if r['year'] in (2014, 2018, 2020, 2021, 2022, 2023, 2024, 2025):
        print(r)
