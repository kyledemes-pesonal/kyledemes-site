"""Numbers in the post that s8_results_v3.py doesn't make, and the CSVs behind figures 3 to 5. No API calls: reads
results/ written by s1_panel_v3.py, s2b_v3_extras.py, s6_field_adjust_v3.py, s9_domestic.py, s11_datasets_openalex.py
and s12_country_universities.py. Writes results/summary.json and results/figure*.csv."""
import csv, json, os, statistics as st
from q import load, RESULTS
med = lambda xs: st.median(list(xs))
out = {}
# 1. Canadian papers by funding (figure 3): tri-agency vs other funded vs no funder
g = load('s2b_v3_extras.json')['groups']
pct = lambda k, y: 100 * g[k]['any_repo'].get(str(y), 0) / g[k]['n'][str(y)]
with open(os.path.join(RESULTS, 'figure3_funded_papers.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['group', 'year', 'pct_naming_repository'])
    for k, lab in (('tri', 'Funded by CIHR, NSERC or SSHRC'), ('other_funder', 'Funded only by others'), ('no_funder', 'No funder named')):
        for y in range(2015, 2026): w.writerow([lab, y, round(pct(k, y), 1)])
out['tri_vs_other_funded_ratio'] = {y: round(pct('tri', y) / pct('other_funder', y), 2) for y in (2015, 2020, 2025)}
# 2. Repositories named in Canadian papers (Zenodo vs Borealis)
rep = load('s2b_v3_extras.json')['repos']
out['zenodo_vs_borealis_2025'] = round(rep['Zenodo']['2025'] / rep['Borealis']['2025'], 1)
# 3. Tri-agency vs 15 other funders before the policy (2015-2020), same set as s8
p3 = load('s1_panel_v3.json')
EXCL = {'funder:CIHR', 'funder:NSERC', 'funder:SSHRC', 'funder:EPSRC', 'funder:MRC (UK)', 'funder:NERC', 'funder:BBSRC', 'funder:ESRC'}
fs = [k for k in p3 if k.startswith('funder:') and k not in EXCL]
pp = lambda k, y: 100 * p3[k]['any_repo'][str(y)] / p3[k]['n'][str(y)]
ch = {k: pp(k, 2020) - pp(k, 2015) for k in fs}
out['tri_rank_gain_2015_2020'] = [sorted(fs, key=lambda k: -ch[k]).index('funder:tri-agency') + 1, len(fs)]
# 4. Field-adjusted rank of Canada, 2025 (s6)
fa = load('s6_field_adjusted_v3.json')
cs = [k for k in fa if k.startswith('country:')]
out['field_adjusted_ca_rank_2025'] = sorted(cs, key=lambda k: -fa[k]['2025']['adj']).index('country:CA') + 1
# 5. Canadian-only vs papers with co-authors abroad (s9)
d9 = load('s9_domestic.json')
r9 = lambda gname, y: 100 * d9[gname]['ft_repo'].get(str(y), 0) / d9[gname]['ft_n'][str(y)]
C16 = 'CA US GB NL DE FR SE NO FI CH AT AU JP ES IT KR'.split()
for part in ('only', 'international'):
    lev = {c: r9(f'{c} {part}', 2025) for c in C16}
    chg = {c: r9(f'{c} {part}', 2025) - r9(f'{c} {part}', 2020) for c in C16}
    out[f'ca_{part}'] = {'pct_2025': round(lev['CA'], 1), 'rank_2025': sorted(C16, key=lambda c: -lev[c]).index('CA') + 1,
                         'change_2020_2025': round(chg['CA'], 1), 'median_change_others': round(med(v for k, v in chg.items() if k != 'CA'), 1),
                         'rank_change': sorted(C16, key=lambda c: -chg[c]).index('CA') + 1}
# 6. Datasets: country = median of its 10 largest universities (figure 4)
d12 = load('s12_country_univ.json')
def rate(r, ys):
    papers = sum(r['papers'].get(str(y), 0) for y in ys)
    return 1000 * sum(r['ds'].get(str(y), 0) for y in ys) / papers
NAMES = {'CA': 'Canada', 'US': 'United States', 'GB': 'United Kingdom', 'NL': 'Netherlands', 'DE': 'Germany', 'FR': 'France', 'SE': 'Sweden',
         'NO': 'Norway', 'FI': 'Finland', 'CH': 'Switzerland', 'AT': 'Austria', 'AU': 'Australia', 'JP': 'Japan', 'ES': 'Spain', 'IT': 'Italy', 'KR': 'South Korea'}
by = {}
for r in d12.values(): by.setdefault(r['country'], []).append(r)
rows = {c: (med(rate(r, [2020, 2021]) for r in by[c]), med(rate(r, [2024, 2025]) for r in by[c])) for c in NAMES}
with open(os.path.join(RESULTS, 'figure4_datasets_by_country.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['country', 'datasets_per_1000_papers_2020_21', 'datasets_per_1000_papers_2024_25'])
    for c in NAMES: w.writerow([NAMES[c], round(rows[c][0], 1), round(rows[c][1], 1)])
out['datasets_ca_2024_25'] = round(rows['CA'][1], 1)
out['datasets_median_others_2024_25'] = round(med(v[1] for k, v in rows.items() if k != 'CA'), 1)
out['datasets_ca_rank'] = sorted(NAMES, key=lambda c: -rows[c][1]).index('CA') + 1
chg = {c: rows[c][1] - rows[c][0] for c in NAMES}
out['datasets_ca_rank_change'] = sorted(NAMES, key=lambda c: -chg[c]).index('CA') + 1
# 7. Canadian universities (figure 5)
d11 = load('s11_datasets.json')
with open(os.path.join(RESULTS, 'figure5_datasets_canadian_universities.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['university', 'openalex_id', 'borealis_per_1000', 'zenodo_figshare_dryad_harvard_per_1000', 'elsewhere_per_1000', 'total_per_1000', 'datasets_2024_25', 'papers_2024_25'])
    for i, rec in d11['inst'].items():
        papers = sum(rec['papers'].get(str(y), 0) for y in (2024, 2025))
        s = lambda k: sum(rec[k].get(str(y), 0) for y in (2024, 2025))
        tot, gen, bor = 1000 * s('ds') / papers, 1000 * s('ds_gen') / papers, 1000 * s('ds_borealis') / papers
        w.writerow([d11['names'][i], i, round(bor, 1), round(gen, 1), round(max(tot - bor - gen, 0), 1), round(tot, 1), s('ds'), papers])
json.dump(out, open(os.path.join(RESULTS, 'summary.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
