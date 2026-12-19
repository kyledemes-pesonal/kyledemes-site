"""Every OpenAlex-based number in the post, recomputed from the saved outputs (no API calls). Keys are grouped by post
section; MANIFEST.md points at them as "pn: <section>.<key>". Percentages and money in the post are rounded from these.
Reads results.json, apc_destination.json, csp_options.json, sshrc_asj.json and society_journals_check.json from this
folder (or ../results/).   Output: post_numbers.json   Run: python3 post_numbers.py"""
import collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(f):
    for p in (os.path.join(HERE, f), os.path.join(HERE, '..', 'results', f)):
        if os.path.exists(p):
            return json.load(open(p, encoding='utf-8'))
    raise SystemExit(f'{f} not found: run the scripts first')
R, A, C = load('results.json'), load('apc_destination.json'), load('csp_options.json')
S, SJ = load('sshrc_asj.json'), load('society_journals_check.json')
Y = R['2024']; F3 = ['SSH', 'STEM', 'Health']
m = lambda x: round(x / 1e6, 2)
r1 = lambda x: round(x, 1)
q3, q4, grp = Y['Q3_apc_cc'], Y['Q4_canadian_venues'], Y['Q4_canadian_venues']['groups']
FX = R['fx_cad_per_usd']
NOT_CANADIAN = {'Large international publishers', 'Canada-registered hosts with mostly foreign authors',
                'No publisher recorded in OpenAlex'}
EUROPE = {'NL', 'CH', 'DE', 'GB', 'FR', 'IT', 'ES', 'PT', 'BE', 'AT', 'IE', 'DK', 'SE', 'NO', 'FI', 'IS', 'PL', 'CZ',
          'SK', 'HU', 'SI', 'HR', 'BA', 'RS', 'ME', 'MK', 'AL', 'BG', 'RO', 'GR', 'CY', 'MT', 'LT', 'LV', 'EE', 'UA',
          'MD', 'BY', 'LU', 'LI', 'MC'}

def dest(f):  # APC money by publisher country, one field or all
    fs = F3 + ['No domain'] if f == 'All' else [f]
    cc = collections.Counter(); pubs = collections.Counter()
    for x in fs:
        for c in A['by_field'][x]['countries']:
            cc[c['cc']] += c['cad']
        for p in A['by_field'][x]['top_publishers']:
            pubs[(p['name'], (p['cc'] or ['?'])[0])] += p['cad']
    t = sum(cc.values())
    return {'total_cad_m': m(t), 'pct_by_country': {k: r1(100 * v / t) for k, v in cc.most_common(6)},
            'canada_cad_m': m(cc['CA']), 'canada_pct': round(100 * cc['CA'] / t, 2),
            'europe_pct': r1(100 * sum(v for k, v in cc.items() if k in EUROPE) / t),
            'canadian_publishers_cad_m': {n: m(v) for (n, k), v in pubs.most_common() if k == 'CA'},
            'top_publishers_cad_m': {f'{n} ({k})': m(v) for (n, k), v in pubs.most_common(6)}}

def chart(f):
    g = grp[f]; n = g['n']; c = g['counts']
    other = sum(v for k, v in c.items() if k in ('Canada-registered hosts with mostly foreign authors',
                                                  'No publisher recorded in OpenAlex'))
    rows = {k: v for k, v in c.items() if k not in ('Canada-registered hosts with mostly foreign authors',
                                                    'No publisher recorded in OpenAlex')}
    rows['Other or no publisher recorded'] = other
    return {'articles': n, 'rows': dict(sorted(rows.items(), key=lambda kv: -kv[1])),
            'canadian_publishers_pct': r1(100 * sum(v for k, v in c.items() if k not in NOT_CANADIAN) / n),
            'pct': {k: r1(v) for k, v in g['pct'].items()}}

def apc(f):
    x = q3[f]
    return {'gold_hybrid_articles': x['gold_n'] + x['hybrid_n'], 'apc_cad_m': m(x['apc_list_cad_total']),
            'hybrid_share_pct': r1(100 * x['apc_list_cad_hybrid'] / x['apc_list_cad_total']),
            'hybrid_no_list_price_pct': r1(100 * x['hybrid_missing_apc_list'] / x['hybrid_n']),
            'in_canadian_based_journals_cad_m': m(x['apc_list_usd_in_ca_sources'] * FX),
            'in_canadian_based_journals_pct': r1(100 * x['apc_list_usd_in_ca_sources'] * FX / x['apc_list_cad_total'])}

share = q4['share_of_field_pct_journals_excl_backfile']
J = Y['Q5_ca_journals_as_businesses']['journals']
ssh25 = [j for j in J if j['field'] == 'SSH' and j['ca_pct'] >= 25]
hyb = [j for j in ssh25 if j['oa_status'].get('hybrid', 0) > 0]
intl = [j for j in hyb if j['host_group'] == 'Large international publishers']
xp = A['ca_journal_x_ca_publisher_cad']
ca_j_intl = sum(v for k, v in xp.items() if '|ca_journal=True|ca_publisher=False' in k)
ca_j_all = sum(v for k, v in xp.items() if '|ca_journal=True|' in k)
mostly = {j: C['by_journal'][j]['ca_pct'] for j in C['mostly_ca_journals']}
P = {
    'all': {'works_2024': Y['corresponding']['works'], 'canadian_corresponding': Y['corresponding']['canadian_corresponding'],
            'apc_population_gold_hybrid': q3['Total']['gold_n'] + q3['Total']['hybrid_n'],
            'field_share_of_canadian_authored_pct': {f: r1(Y['Q1_counts']['share_pct'][f]) for f in F3},
            'canadian_based_share_pct': {f: r1(share[f]) for f in F3},
            'outside_canadian_based_pct': {f: r1(100 - share[f]) for f in F3},
            'apc': apc('Total'), 'destination': dest('All'),
            'canadian_based_journals_international_publisher_cad_m': m(ca_j_intl),
            'canadian_based_journals_cad_m': m(ca_j_all),
            'with_society_journals_listed_elsewhere_pct': SJ['by_field']['All']['with_them_pct'],
            'price_adjustments_cc': Y['apc_adjustments_cc']},
    'ssh': {'sshrc_journals': S['journals'], 'sshrc_per_year_cad_m': m(S['per_year_cad']),
            'sshrc_health_adjacent': len(S['health_adjacent']['journals']),
            'sshrc_health_adjacent_per_year_cad_m': m(S['health_adjacent']['per_year_cad']),
            'chart1': chart('SSH'),
            'universities_societies_erudit_pct': r1(100 * (grp['SSH']['counts']['Universities, societies and other Canadian hosts']
                                                          + grp['SSH']['counts']['Érudit (DOI 10.7202)']) / grp['SSH']['n']),
            'universities_societies_on_ojs_pct': r1(100 * grp['SSH']['rest_on_ojs_n'] / grp['SSH']['counts']['Universities, societies and other Canadian hosts']),
            'journals_25pct_canadian': len(ssh25),
            'of_them_oa_journals_with_apc': sum(1 for j in ssh25 if j['category'] == 'OA journal, APC listed'),
            'of_them_with_hybrid_articles': len(hyb), 'hybrid_with_international_publishers': len(intl),
            'international_publishers': dict(collections.Counter(j['host'] for j in intl)),
            'apc': apc('SSH'), 'destination': dest('SSH')},
    'stem': {'chart2': chart('STEM'), 'apc': apc('STEM'), 'destination': dest('STEM')},
    'health': {'chart3': chart('Health'), 'apc': apc('Health'), 'destination': dest('Health')},
    'csp_options': {'csp_articles_2025': C['n'], 'journals': C['n_journals'], 'cost_per_article': C['cost_per_article'],
                    'all_22_cost_cad_m': m(C['all_cost']), 'three_oa_journals_diamond_cad_m': m(C['oa3_cost']),
                    'tri_agency_apcs_cad_m': m(C['paid_tri_cad']), 'tri_agency_paid_articles': C['n_paid_tri'],
                    'sshrc_sized_grant_cad_m': m(C['sshrc_style_grant']),
                    'sshrc_sized_grant_share_of_cost_pct': r1(100 * C['sshrc_style_grant'] / C['all_cost']),
                    'mostly_canadian_journals': len(mostly), 'mostly_canadian_cost_cad_m': m(C['mostly_ca_cost']),
                    'mostly_canadian_under_55pct': {j: p for j, p in mostly.items() if p < 55}},
}
P['all']['max_field_canadian_publisher_pct'] = max(P[f]['destination']['canada_pct'] for f in ('ssh', 'stem', 'health'))
json.dump(P, open(os.path.join(HERE, 'post_numbers.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(P, indent=1, ensure_ascii=False))
