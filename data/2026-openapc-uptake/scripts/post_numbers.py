"""Every OpenAlex-dependent number in the post, read from results/ (no API calls). Writes results/post_numbers.json.
Usage: python3 post_numbers.py [results_dir]"""
import csv, json, os, sys
from common import RESULTS

D = sys.argv[1] if len(sys.argv) > 1 else RESULTS
rd = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding='utf-8')))
js = lambda f: json.load(open(os.path.join(D, f)))
cov_y = {int(r['year']): r for r in rd('coverage_by_year.csv')}
cov_c = {r['country_code']: r for r in rd('coverage_by_country_2023.csv')}
cs, pvl, ms = js('coverage_summary.json'), js('paid_vs_list_summary.json'), js('match_summary.json')
by = {int(r['year']): r for r in rd('bases_by_year.csv')}
pub = {r['publisher']: r for r in rd('paid_vs_list_by_publisher.csv')}
py = {int(r['pub_year']): r for r in rd('paid_vs_list_by_pub_year.csv')}
y23 = cov_y[2023]
top20 = [r for r in cov_c.values() if r['top20_producer'] == '1']
none20 = sorted([r for r in top20 if int(r['reported_by_own_institutions_with_an_author_there']) == 0],
                key=lambda r: -int(r['gold_hybrid_articles_with_an_author_there']))
rows = cs['rows']
p = lambda x: round(100 * float(x), 1)
out = {
    'rows_found_pct': round(100 * (rows['rows'] - rows['not_found']) / rows['rows'], 1),
    'rows_left_out_pct': round(100 * (rows['rows'] - rows['gold_hybrid_articles_rows']) / rows['rows'], 1),
    'rows_not_found_pct': round(100 * rows['not_found'] / rows['rows'], 2),
    'gh_2023': int(y23['gold_hybrid_articles']), 'in_openapc_2023': int(y23['in_openapc']), 'with_price_2023': int(y23['with_price']),
    'one_in_x_any': round(1 / float(y23['share_in_openapc']), 1), 'one_in_x_priced': round(1 / float(y23['share_with_price']), 1),
    'priced_share_no_uk_by_year': {y: p(cov_y[y]['share_with_price_without_uk_reporters']) for y in range(2014, 2025)},
    'priced_share_all_by_year': {y: p(cov_y[y]['share_with_price']) for y in range(2014, 2025)},
    'country_share_pct': {r['country']: round(100 * float(r['share_reported_by_own_institutions']), 2) for r in cov_c.values()},
    'top20_none_count': len(none20), 'top20_none': [(r['country'], int(r['gold_hybrid_articles_with_an_author_there'])) for r in none20],
    'top20_none_any_reporter_pct': {r['country']: round(100 * float(r['share_in_openapc_from_any_reporter']), 2) for r in none20},
    'corresponding_pct_2023': round(100 * int(by[2023]['with_corresponding_institution']) / (int(by[2023]['gold']) + int(by[2023]['hybrid'])), 1),
    'reporters': {k: cs[k] for k in ('reporters_2023', 'median_share_all', 'reporters_2023_outside_canada', 'median_share_outside_canada', 'median_share_by_country')},
    'gates_2023': [cs['gates_2023_articles'], cs['gates_2023_articles_with_us_author']],
    'matched': pvl['matched'], 'matched_merged': pvl['matched_merged_doi'], 'same_doi_apc_paid_equals_openapc': pvl['same_doi_apc_paid_equals_openapc'],
    'merged_apc_paid_equals_openapc': pvl['merged_doi_apc_paid_equals_openapc'],
    'recent': pvl['paid_2021_2025'], 'gates_within10': pvl['paid_2021_2025_gates_foundation']['share_within_10pct'],
    'publishers': {k: (p(v['share_within_10pct']), p(v['share_more_than_10pct_below']), p(v['share_more_than_10pct_above']), p(v['share_list_price_for_pub_year'])) for k, v in pub.items()},
    'pre2019_median': pvl['published_2012_2018']['median_pct'], 'share_2019_2025_with_year_price': pvl['published_2019_2025_share_with_list_price_for_pub_year'],
    'chart2_medians': {y: round(float(r['median_pct'])) for y, r in py.items()}, 'chart2_n': sum(int(r['articles']) for r in py.values()),
    'hybrid_no_list_pct': p(pvl['hybrid_share_without_list_price']),
    'diamond': [pvl['labelled_diamond'], pvl['labelled_diamond_median_paid_eur'], pvl['labelled_diamond_journal_no_fee_on_record']],
    'vat_de_above_at_list_plus_vat': pvl['vat_check_2021_2025']['DEU']['of_those_within_4pct_of_list_plus_vat'],
}
json.dump(out, open(os.path.join(D, 'post_numbers.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
