"""Headline numbers and chart rows from panel v3 (extended repository terms and funder records). Peer funders: 16, one row
each (UKRI with its councils as one row; the separate council rows are kept in the data but left out of the comparison so no
funder is counted twice). Mix-fixed = each group's repository share by OA type, reweighted to its own 2020 OA-type mix.
Writes results/*.csv and results/headlines.json."""
import json, csv, os, statistics as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
os.makedirs(R + 'results', exist_ok=True)
d = json.load(open(R + 'results/s1_panel_v3.json'))
def p(g, m, y):
    n = d[g]['n'].get(str(y)); return 100 * d[g][m].get(str(y), 0) / n if n else None
def mixfix(g, y, base_y=2020, m='any_repo'):
    bn, nn, kk = d[g]['n_by_oa'][str(base_y)], d[g]['n_by_oa'][str(y)], d[g][m + '_by_oa'][str(y)]
    num = den = 0
    for t, c in bn.items():
        if nn.get(t, 0) >= 20: num += c * kk.get(t, 0) / nn[t]; den += c
    return 100 * num / den
med = lambda xs: st.median(list(xs))
NAMES = {'CA': 'Canada', 'US': 'United States', 'GB': 'United Kingdom', 'NL': 'Netherlands', 'DE': 'Germany', 'FR': 'France',
         'SE': 'Sweden', 'NO': 'Norway', 'FI': 'Finland', 'CH': 'Switzerland', 'AT': 'Austria', 'AU': 'Australia', 'JP': 'Japan',
         'ES': 'Spain', 'IT': 'Italy', 'KR': 'South Korea'}
H = {}
cs = ['country:' + c for c in NAMES]
oth = lambda xs, me: [v for k, v in xs.items() if k != me]
with open(R + 'results/country_any_repo.csv', 'w') as f:
    w = csv.writer(f); w.writerow(['country', 'year', 'pct_naming_repository', 'fulltext_papers'])
    for c, nm in NAMES.items():
        for y in range(2015, 2026): w.writerow([nm, y, round(p('country:' + c, 'any_repo', y), 2), d['country:' + c]['n'][str(y)]])
for y in (2015, 2020, 2025):
    v = {g: p(g, 'any_repo', y) for g in cs}
    H[f'ca_{y}'] = round(v['country:CA'], 2); H[f'ca_rank_{y}'] = sorted(cs, key=lambda g: -v[g]).index('country:CA') + 1
    H[f'peer_median_{y}'] = round(med(oth(v, 'country:CA')), 2)
for a, b in ((2015, 2020), (2020, 2025)):
    ch = {g: p(g, 'any_repo', b) - p(g, 'any_repo', a) for g in cs}
    H[f'ca_change_{a}_{b}'] = [round(ch['country:CA'], 1), round(med(oth(ch, 'country:CA')), 1), sorted(cs, key=lambda g: -ch[g]).index('country:CA') + 1]
ch = {g: mixfix(g, 2025) - mixfix(g, 2020) for g in cs}
H['mixfix_ca_change_2020_2025'] = [round(ch['country:CA'], 1), round(med(oth(ch, 'country:CA')), 1), sorted(cs, key=lambda g: -ch[g]).index('country:CA') + 1]
v = {g: mixfix(g, 2025) for g in cs}
H['mixfix_ca_2025'] = [round(v['country:CA'], 1), sorted(cs, key=lambda g: -v[g]).index('country:CA') + 1]
v = {g: p(g, 'any_repo_no_osf', 2025) for g in cs}
H['no_osf_ca_2025'] = [round(v['country:CA'], 1), sorted(cs, key=lambda g: -v[g]).index('country:CA') + 1, round(med(oth(v, 'country:CA')), 1)]
H['das_ca'] = {y: round(p('country:CA', 'das', y), 1) for y in (2015, 2020, 2021, 2025)}
H['ca_coverage'] = {'2025_fulltext': d['country:CA']['n']['2025']}
# funders
EXCL = {'funder:CIHR', 'funder:NSERC', 'funder:SSHRC', 'funder:EPSRC', 'funder:MRC (UK)', 'funder:NERC', 'funder:BBSRC', 'funder:ESRC'}
fs = [g for g in d if g.startswith('funder:') and g not in EXCL]
H['n_funders'] = len(fs)
with open(R + 'results/funder_2020_2025.csv', 'w') as f:
    w = csv.writer(f); w.writerow(['funder', 'pct_2020', 'pct_2025', 'change_points', 'mixfix_change', 'fulltext_papers_2025'])
    for g in sorted(fs, key=lambda g: -(p(g, 'any_repo', 2025) - p(g, 'any_repo', 2020))):
        w.writerow([g.split(':')[1], round(p(g, 'any_repo', 2020), 2), round(p(g, 'any_repo', 2025), 2),
                    round(p(g, 'any_repo', 2025) - p(g, 'any_repo', 2020), 2), round(mixfix(g, 2025) - mixfix(g, 2020), 2), d[g]['n']['2025']])
for lab, a, b in (('raw', 2020, 2025), ('raw_2019', 2019, 2025), ('raw_2021', 2021, 2025)):
    ch = {g: p(g, 'any_repo', b) - p(g, 'any_repo', a) for g in fs}
    rat = {g: p(g, 'any_repo', b) / p(g, 'any_repo', a) for g in fs}
    H[f'tri_{lab}'] = {'change': round(ch['funder:tri-agency'], 1), 'median': round(med(oth(ch, 'funder:tri-agency')), 1),
                      'rank': sorted(fs, key=lambda g: -ch[g]).index('funder:tri-agency') + 1,
                      'ratio': round(rat['funder:tri-agency'], 2), 'ratio_median': round(med(oth(rat, 'funder:tri-agency')), 2),
                      'ratio_rank': sorted(fs, key=lambda g: -rat[g]).index('funder:tri-agency') + 1}
ch = {g: mixfix(g, 2025) - mixfix(g, 2020) for g in fs}
H['tri_mixfix'] = [round(ch['funder:tri-agency'], 1), round(med(oth(ch, 'funder:tri-agency')), 1), sorted(fs, key=lambda g: -ch[g]).index('funder:tri-agency') + 1]
ch = {g: p(g, 'any_repo_no_osf', 2025) - p(g, 'any_repo_no_osf', 2020) for g in fs}
H['tri_no_osf'] = [round(ch['funder:tri-agency'], 1), round(med(oth(ch, 'funder:tri-agency')), 1), sorted(fs, key=lambda g: -ch[g]).index('funder:tri-agency') + 1]
H['agencies'] = {a: [round(p('funder:' + a, 'any_repo', 2020), 1), round(p('funder:' + a, 'any_repo', 2025), 1)] for a in ('CIHR', 'NSERC', 'SSHRC')}
for a, b in ((2021, 2023), (2023, 2025)):
    ch = {g: p(g, 'any_repo', b) - p(g, 'any_repo', a) for g in fs}
    chm = {g: mixfix(g, b, base_y=a) - mixfix(g, a, base_y=a) for g in fs}
    H[f'nih_{a}_{b}'] = {'raw': round(ch['funder:NIH'], 1), 'raw_rank': sorted(fs, key=lambda g: -ch[g]).index('funder:NIH') + 1,
                         'mixfix': round(chm['funder:NIH'], 1), 'mixfix_rank': sorted(fs, key=lambda g: -chm[g]).index('funder:NIH') + 1}
# funded vs other, Canada
with open(R + 'results/ca_funded_vs_other.csv', 'w') as f:
    w = csv.writer(f); w.writerow(['group', 'year', 'pct_naming_repository'])
    for g, lab in (('ca:tri-agency', 'Tri-agency funded'), ('ca:not-tri-agency', 'Other Canadian papers')):
        for y in range(2015, 2026): w.writerow([lab, y, round(p(g, 'any_repo', y), 2)])
H['ca_ratio'] = {y: round(p('ca:tri-agency', 'any_repo', y) / p('ca:not-tri-agency', 'any_repo', y), 2) for y in range(2015, 2026)}
H['ca_ratio_no_osf'] = {y: round(p('ca:tri-agency', 'any_repo_no_osf', y) / p('ca:not-tri-agency', 'any_repo_no_osf', y), 2) for y in range(2015, 2026)}
H['ca_tri_not'] = {y: [round(p('ca:tri-agency', 'any_repo', y), 1), round(p('ca:not-tri-agency', 'any_repo', y), 1)] for y in (2015, 2020, 2025)}
json.dump(H, open(R + 'results/headlines.json', 'w'), indent=1)
print(json.dumps(H, indent=0)[:2500])
