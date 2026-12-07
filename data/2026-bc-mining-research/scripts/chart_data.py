"""Rows behind the two charts and the headline numbers in the post, from the results files.
-> results/chart_data.json. No API calls."""
import json, math, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = lambda f: json.load(open('../results/' + f))
world, opp, collab, regions = R('world_union.json'), R('opportunity_union.json'), R('bc_collab_union.json'), R('regions_all.json')
partners = R('partner_growth.json')

LABEL = {  # region keys as OpenAlex names them -> labels in the chart
    'CA|British Columbia': 'British Columbia, Canada', 'CA|Ontario': 'Ontario, Canada', 'CA|Quebec': 'Quebec, Canada',
    'CA|Alberta': 'Alberta, Canada', 'CA|Saskatchewan': 'Saskatchewan, Canada',
    'AU|Western Australia': 'Western Australia, Australia', 'AU|Queensland': 'Queensland, Australia',
    'AU|New South Wales': 'New South Wales, Australia', 'ZA|Gauteng': 'Gauteng (Johannesburg), South Africa',
    'CL|Santiago Metropolitan': 'Santiago, Chile', 'CL|Antofagasta': 'Antofagasta, Chile',
    'US|Colorado': 'Colorado, United States', 'US|Arizona': 'Arizona, United States', 'US|Nevada': 'Nevada, United States',
    'SE|Norrbotten': 'Norrbotten (Luleå), Sweden', 'DE|Saxony': 'Saxony (Freiberg), Germany',
    'AT|Styria': 'Styria (Leoben), Austria', 'FI|North Ostrobothnia': 'North Ostrobothnia (Oulu), Finland',
    'PL|Lesser Poland': 'Lesser Poland (Krakow), Poland', 'PL|Silesia': 'Silesia, Poland',
    'BR|Minas Gerais': 'Minas Gerais, Brazil', 'PE|Lima': 'Lima, Peru', 'RU|Sverdlovsk Oblast': 'Sverdlovsk (Urals), Russia',
    'CN|Hunan': 'Hunan, China', 'CN|Jiangsu': 'Jiangsu, China', 'CN|Beijing': 'Beijing, China'}
AREA = {
    'carbon_mineralization': 'Storing carbon in mine waste', 'cold_north': 'Northern and cold-climate mining',
    'ore_sorting_geomet': 'Ore sorting and geometallurgy', 'indigenous': 'Indigenous peoples',
    'tailings_safety': 'Tailings dam safety', 'deep_sea': 'Deep-sea mining',
    'social_licence_community': 'Social licence and communities', 'selenium_water_quality': 'Selenium and water quality',
    'copper_porphyry': 'Copper and porphyry deposits', 'decarbonization': 'Decarbonizing mines', 'gold': 'Gold',
    'biomining_microbes': 'Microbes and bioleaching', 'ai_digital': 'AI and digital mining',
    'closure_reclamation': 'Closure and reclamation', 'critical_minerals': 'Critical minerals',
    'rock_seismicity': 'Rockbursts and mine seismicity', 'coal': 'Coal'}


def pois_ci(n, z=1.96):
    """approximate 95% interval for a Poisson count (Byar)"""
    if n == 0:
        return 0.0, 3.69
    lo = n * (1 - 1 / (9 * n) - z / (3 * math.sqrt(n))) ** 3
    hi = (n + 1) * (1 - 1 / (9 * (n + 1)) + z / (3 * math.sqrt(n + 1))) ** 3
    return lo, hi


chart1 = sorted(({'key': k, 'region': LABEL.get(k, k), 'n': v['n'], 'p1': v['p1_2016_20'], 'p2': v['p2_2021_25'],
                  'institutions': v['institutions']} for k, v in regions.items()), key=lambda r: -r['n'])
for i, r in enumerate(chart1, 1):
    r['rank'] = i
chart2 = []
for r in sorted(opp['rows'], key=lambda r: -r['focus']):
    lo, hi = pois_ci(r['bc'])
    chart2.append({'area': AREA[r['theme']], 'theme': r['theme'], 'focus': round(r['focus'], 2),
                   'focus_low': round(lo / r['world'] / opp['base'], 2), 'focus_high': round(hi / r['world'] / opp['base'], 2),
                   'focus_2016_20': round(r['focus_p1'], 2), 'focus_2021_25': round(r['focus_p2'], 2),
                   'bc': r['bc'], 'bc_p1': r['bc_p1'], 'bc_p2': r['bc_p2'], 'world': r['world'],
                   'world_growth_pct': round(100 * r['growth']), 'bc_company': r['bc_company'],
                   'bc_top10': f"{r['bc_top10_hits']} of {r['bc_top10_n']}"})
p = world['parts_y10']
head = {
    'world_U_2016_2025': p['U'], 'parts': {k: p[k] for k in 'STPJK'},
    'world_with_institution_pct': round(100 * world['affiliated_y10'] / p['U'], 1),
    'canada': world['countries_y10'].get('https://openalex.org/countries/CA', world['countries_y10'].get('CA')),
    'top_countries': sorted(world['countries_y10'].items(), key=lambda kv: -kv[1])[:8],
    'bc_2016_2025': opp['bc'], 'bc_2016_20': opp['bc_p1'], 'bc_2021_25': opp['bc_p2'],
    'bc_share_pct': round(100 * opp['base'], 2), 'bc_share_2016_20_pct': round(100 * opp['base_p1'], 2),
    'bc_share_2021_25_pct': round(100 * opp['base_p2'], 2), 'world_growth_pct': round(100 * opp['world_growth']),
    'bc_share_by_part_pct': {k: round(100 * v['share'], 2) for k, v in opp['parts'].items()},
    'bc_top10_pct_2016_2023': round(100 * collab['top10_share'], 1),
    'bc_top10_expected_from_field_mix_pct': round(100 * collab['top10_expected_from_field_mix'], 1),
    'world_top10_pct_2016_2023': round(100 * opp['world_top10'], 1),
    'world_top10_pct_with_institution': round(100 * collab['world_top10_affiliated'], 1),
    'ubc_pct': round(100 * collab['share_ubc'], 1), 'company_pct': round(100 * collab['share_company'], 1),
    'world_company_pct_with_institution': round(100 * collab['world_company_share_affiliated'], 1),
    'intl_pct': round(100 * collab['share_intl'], 1), 'other_canada_pct': round(100 * collab['share_other_canada'], 1),
    'partner_country_output': partners,
}
json.dump({'chart1_regions': chart1, 'chart2_areas': chart2, 'headline': head}, open('../results/chart_data.json', 'w'),
          indent=1, ensure_ascii=False)
print(json.dumps(head, indent=1, ensure_ascii=False)[:3000])
for r in chart1: print(r['rank'], r['region'], r['n'], r['p1'], '->', r['p2'], r['institutions'])
for r in chart2: print(r)
