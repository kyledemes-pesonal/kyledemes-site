"""Every number the post quotes, in one place, from the results files (no API calls).
Run: python post_numbers.py [results_dir]  (default ../results). -> results/post_numbers.json and a printout."""
import json, os, sys, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
RD = sys.argv[1] if len(sys.argv) > 1 else '../results'
R = lambda f: json.load(open(os.path.join(RD, f)))
world, opp, col, reg = R('world_union.json'), R('opportunity_union.json'), R('bc_collab_union.json'), R('regions_all.json')
aff = R('world_affiliated.json')
bcw = os.path.join(RD, 'bc_works_union.json')
if not os.path.exists(bcw):
    bcw = '../works/bc_works_union.json'
works = [w for w in json.load(open(bcw))['works'].values() if 2016 <= w['publication_year'] <= 2025]
pct = lambda a, b: round(100 * a / b, 1)
U = world['parts_y10']['U']
out = {'world_U': U, 'parts': world['parts_y10'], 'world_no_institution_pct': pct(U - world['affiliated_y10'], U)}

# countries
cs = sorted(((k.split('/')[-1], v) for k, v in world['countries_y10'].items()), key=lambda kv: -kv[1])
out['countries_top8'] = cs[:8]
out['canada'] = dict(cs).get('CA')
out['canada_rank'] = [c for c, _ in cs].index('CA') + 1

# regions (every institution in the region); regions with no institutions found are left out
rows = sorted(((k, v['n']) for k, v in reg.items() if v['n'] > 0), key=lambda kv: -kv[1])
out['regions_n'] = len(rows)
out['regions_left_out'] = [k for k, v in reg.items() if v['n'] == 0]
out['bc_region_rank'] = [k for k, _ in rows].index('CA|British Columbia') + 1
out['bc_region'] = reg['CA|British Columbia']['n']
out['ontario'] = reg['CA|Ontario']['n']
out['bc_vs_ontario_pct'] = pct(out['bc_region'], out['ontario'])
out['beijing'] = reg['CN|Beijing']['n']
out['regions'] = rows

# BC totals and shares
out['bc'] = opp['bc']; out['bc_p1'] = opp['bc_p1']; out['bc_p2'] = opp['bc_p2']
out['bc_share_pct'] = round(100 * opp['base'], 2)
out['bc_share_by_part_pct'] = {k: round(100 * v['share'], 2) for k, v in opp['parts'].items()}
out['world_growth_pct'] = round(100 * opp['world_growth'], 1)

# areas
SHOW = ['carbon_mineralization', 'cold_north', 'ore_sorting_geomet', 'indigenous', 'tailings_safety',
        'social_licence_community', 'copper_porphyry', 'decarbonization', 'gold', 'biomining_microbes', 'ai_digital',
        'closure_reclamation', 'critical_minerals', 'rock_seismicity', 'coal']
A = {r['theme']: r for r in opp['rows']}
out['areas'] = {t: {'focus': round(A[t]['focus'], 2), 'bc': A[t]['bc'], 'bc_p1': A[t]['bc_p1'], 'bc_p2': A[t]['bc_p2'],
                    'world': A[t]['world'], 'world_growth_pct': round(100 * A[t]['growth']),
                    'bc_top10': f"{A[t]['bc_top10_hits']} of {A[t]['bc_top10_n']}",
                    'bc_top10_pct': round(100 * A[t]['bc_top10']) if A[t]['bc_top10'] is not None else None}
                for t in SHOW + ['deep_sea', 'selenium_water_quality']}
out['areas_under_50'] = sum(1 for t in SHOW if A[t]['bc'] < 50)
out['areas_under_35'] = sum(1 for t in SHOW if A[t]['bc'] < 35)

# citations
out['bc_top10_pct'] = round(100 * col['top10_share'], 1)
out['bc_top10'] = f"{col['top10_hits']} of {col['top10_n']}"
out['world_top10_pct_all'] = round(100 * opp['world_top10'], 1)
out['world_top10_pct_with_institution'] = round(100 * col['world_top10_affiliated'], 1)
out['bc_top10_expected_from_field_mix_pct'] = round(100 * col['top10_expected_from_field_mix'], 1)

# who BC works with
N = col['n']
out['n'] = N
out['ubc_pct'] = round(100 * col['share_ubc'], 1)
orgs = dict(col['bc_orgs'])
out['uvic'], out['sfu'], out['unbc'] = (orgs.get('University of Victoria'), orgs.get('Simon Fraser University'),
                                        orgs.get('University of Northern British Columbia'))
UBC = 'I141945490'
def names(w):
    return {i['display_name'] for a in w['authorships'] for i in a['institutions']}
def is_ubc(w):
    return any(UBC in [x.split('/')[-1] for x in (i.get('lineage') or [])] or i['id'].endswith(UBC)
               for a in w['authorships'] for i in a['institutions'])
ubcw = [w for w in works if is_ubc(w)]
km = [w for w in ubcw if names(w) & {'Norman B. Keevil Institute of Mining Engineering', 'Mineral Deposit Research Unit'}]
out['ubc_articles'] = len(ubcw); out['ubc_keevil_or_mdru'] = len(km); out['ubc_keevil_or_mdru_pct'] = pct(len(km), len(ubcw))
out['company_pct'] = round(100 * col['share_company'], 1)
out['world_company_pct_with_institution'] = round(100 * col['world_company_share_affiliated'], 1)
out['company_ratio_vs_world_with_institution'] = round(col['share_company'] / col['world_company_share_affiliated'], 2)
out['companies_bc'] = col['companies_bc'][:8]
out['other_canada_pct'] = round(100 * col['share_other_canada'], 1)
out['external_canada'] = [(n, c) for (n, cc, t), c in col['external'] if cc == 'CA'][:6]
out['intl_pct'] = round(100 * col['share_intl'], 1)
out['countries_by_period'] = {p: v[:6] for p, v in col['countries_by_period'].items()}
out['external_top_cn'] = [(n, c) for (n, cc, t), c in col['external'] if cc == 'CN'][:5]
json.dump(out, open(os.path.join(RD, 'post_numbers.json'), 'w'), indent=1, ensure_ascii=False)
for k, v in out.items():
    if k not in ('regions',):
        print(k, '=', v)
print('regions', out['regions'])
