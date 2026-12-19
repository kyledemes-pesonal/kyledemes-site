# Recomputes every OpenAlex number in the post from the saved results (no API calls) and writes results/post_numbers.json.
# Keys are named by post section. Run after the pull scripts and chart_rows.py.
import json, os, sys
RES = sys.argv[1] if len(sys.argv) > 1 else '../results'
L = lambda f: json.load(open(os.path.join(RES, f)))
P, R, F = L('partners.json'), L('region_papers.json'), L('funders.json')
FR, PEER, HE, M, W = L('fractional_regions.json'), L('intl_share_peers.json'), L('he_peers.json'), L('megapartners.json'), L('world_share_and_overlap.json')
r1 = lambda x: round(x, 1)
pct_all = lambda y, k: r1(100 * P[str(y)][k] / P[str(y)]['total'])
reg = lambda r, y: r1(R['regions'][r][str(y)]['pct_intl'])
out = {}
out['diversifying'] = {
    'intl_share_2010': pct_all(2010, 'intl'), 'intl_share_2025': pct_all(2025, 'intl'),
    'articles_2025': P['2025']['total'], 'intl_articles_2025': P['2025']['intl'],
    'us_share_of_intl': {y: reg('US', y) for y in (2010, 2020, 2025)},
    'europe_share_of_intl': {y: reg('Europe & Central Asia', y) for y in (2010, 2016, 2025)},
    'europe_ahead_of_us_every_year_from': min(y for y in range(2010, 2026) if all(reg('Europe & Central Asia', z) > reg('US', z) for z in range(y, 2026))),
    'indopac_share_of_intl': {y: reg('Indo-Pacific', y) for y in (2010, 2025)},
    'eu27_share_of_all': {y: pct_all(y, 'EU27') for y in (2010, 2025)},
    'china_share_of_all': {y: pct_all(y, 'CN') for y in (2010, 2025)},
    'growth_2010_to_2025_x': {k: r1(pct_all(2025, k) / pct_all(2010, k)) for k in ('AFRICA', 'GULF', 'ASEAN')},
    'india_share_of_all': {y: pct_all(y, 'IN') for y in (2010, 2023, 2024, 2025)},
    'gulf_share_of_all': {y: pct_all(y, 'GULF') for y in (2023, 2024, 2025)},
    'fractional_2025': {'US': FR['2025']['US'], 'Europe & Central Asia': FR['2025']['Europe & Central Asia']},
}
out['autonomy'] = {c: PEER[c]['share'] for c in ('CA', 'DE', 'FR', 'US')}
def pooled(k):
    ys = M[k]['years']
    p = {f: sum(ys[str(y)][f] for y in range(2021, 2026)) for f in ys['2025']}
    s = lambda f: r1(100 * p[f] / p['intl'])
    return {'papers': p['intl'], 'us': s('us'), 'china': s('cn'), 'others': s('others_any'), 'neither': s('others_only'),
            'neither_cnhk': s('others_only_cnhk'), 'neither_drop_cnhk': r1(s('others_only') - s('others_only_cnhk')),
            'china_papers': p['cn']}
cap = {k: pooled(k) for k in M}
areas = [k for k in cap if k != 'all']
out['capabilities'] = {
    'all': cap['all'],
    'areas': cap,
    'others_ahead_of_both': sorted(k for k in areas if cap[k]['others'] > max(cap[k]['us'], cap[k]['china'])),
    'one_partner_ahead': sorted(k for k in areas if cap[k]['others'] <= max(cap[k]['us'], cap[k]['china'])),
    'neither_over_50': sorted(k for k in areas if cap[k]['neither'] > 50 and k != 'defence'),
    'top5_others': sorted(areas, key=lambda k: -cap[k]['others'])[:6],
    'max_neither_drop_cnhk': max((cap[k]['neither_drop_cnhk'], k) for k in cap),
    'defence_papers': cap['defence']['papers'],
    'world_china_share': {k: W[f'world_{k}']['pct_cn'] for k in ('batteries', 'energy')},
    'batteries_and_transport_overlap': W['ca_batteries_and_transport'],
}
g = F['GAC']; i = F['IDRC']; gy = {int(y): n for y, n in g['by_year'].items()}
out['reach'] = {
    'europe_share_of_intl_2025': reg('Europe & Central Asia', 2025),
    'horizon_europe_on_ca': {y: F['horizon_europe_on_ca'][str(y)]['horizon_europe'] for y in (2021, 2025)},
    'horizon_europe_per_1000': {k: v['per_1000'] for k, v in HE.items()},
    'india_share_of_all': {y: pct_all(y, 'IN') for y in (2010, 2023, 2024, 2025)},
    'africa_share_of_all': {y: pct_all(y, 'AFRICA') for y in (2010, 2025)},
    'gac': {'articles_2016_2025': g['n_2016_2025'], 'min_max_2017_2025': [min(gy[y] for y in range(2017, 2026)), max(gy[y] for y in range(2017, 2026))],
            'in_2025': gy[2025], 'pct_oa': r1(100 * g['oa'] / g['n_2016_2025']), 'pct_africa': r1(100 * g['africa'] / g['n_2016_2025']),
            'pct_no_canadian': r1(100 - 100 * g['with_ca'] / g['n_2016_2025']), 'top_topics': [t for t, _ in g['topics'][:3]]},
    'idrc': {'articles_2016_2025': i['n_2016_2025'], 'mean_per_year': round(i['n_2016_2025'] / 10), 'in_2025': i['by_year']['2025'],
             'pct_africa': r1(100 * i['africa'] / i['n_2016_2025'])},
    'gcc_articles_2016_2025': F['GCC']['n_2016_2025'],
}
json.dump(out, open(os.path.join(RES, 'post_numbers.json'), 'w'), indent=1)
print(json.dumps(out, indent=0)[:200] if len(sys.argv) > 2 else 'written ' + os.path.join(RES, 'post_numbers.json'))
