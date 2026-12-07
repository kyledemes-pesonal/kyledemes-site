"""Who BC's mining research is written with (2016-2025), from results/bc_works_union.json. Institutions, companies
and countries only (no people). Also BC's top-10% cited rate overall, by field (with the rate the world mining set
would give for BC's field mix), and with and without co-authors abroad.
-> results/bc_collab_union.json (aggregates). Example articles go to results/_private_examples.json (not published)."""
import json, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open('../works/bc_works_union.json'))
W = [w for w in d['works'].values() if 2016 <= w['publication_year'] <= 2025]
bc = {o['id'] for o in json.load(open('../results/bc_institutions.json'))}
UBC = 'I141945490'
world = json.load(open('../results/world_union.json'))
aff = json.load(open('../results/world_affiliated.json'))


def insts(w):
    out = {}
    for a in w['authorships']:
        for i in a['institutions']:
            iid = i['id'].split('/')[-1]
            lin = [x.split('/')[-1] for x in (i.get('lineage') or [])] or [iid]
            out[iid] = {'name': i['display_name'], 'type': i.get('type'), 'cc': i.get('country_code'),
                        'bc': bool(set(lin + [iid]) & bc), 'ubc': UBC in lin or iid == UBC}
    return out


def is_top(w):
    return bool((w.get('citation_normalized_percentile') or {}).get('is_in_top_10_percent'))


N = len(W); res = {'n': N}
ext = collections.Counter(); comp = collections.Counter(); compbc = collections.Counter(); bcorg = collections.Counter()
ctry = collections.Counter(); ctry_p = collections.defaultdict(collections.Counter); nper = collections.Counter()
flags = collections.Counter()
for w in W:
    I = insts(w); per = '2016-20' if w['publication_year'] <= 2020 else '2021-25'; nper[per] += 1
    names_bc = {v['name'] for v in I.values() if v['bc']}
    names_ext = {(v['name'], v['cc'], v['type']) for v in I.values() if not v['bc']}
    cos = {(v['name'], v['bc']) for v in I.values() if v['type'] == 'company'}
    cs = {v['cc'] for v in I.values() if v['cc'] and v['cc'] != 'CA'}
    for n in names_bc: bcorg[n] += 1
    for n in names_ext: ext[n] += 1
    for c, b in cos: (compbc if b else comp)[c] += 1
    for c in cs: ctry[c] += 1; ctry_p[per][c] += 1
    flags['company'] += bool(cos)
    flags['bc_company'] += any(b for _, b in cos)
    flags['intl'] += bool(cs)
    flags['other_canada'] += any(v['cc'] == 'CA' and not v['bc'] for v in I.values())
    flags['ubc'] += any(v['ubc'] for v in I.values())
res.update({'bc_orgs': bcorg.most_common(25), 'external': ext.most_common(40), 'companies_ext': comp.most_common(25),
            'companies_bc': compbc.most_common(15), 'countries': ctry.most_common(25),
            'countries_by_period': {p: c.most_common(12) for p, c in ctry_p.items()}, 'n_by_period': dict(nper)})
for k, v in flags.items():
    res['share_' + k] = v / N
res['world_company_share_affiliated'] = world['company_y10'] / world['affiliated_y10']
res['world_company_share_all'] = world['company_y10'] / world['parts_y10']['U']
# top 10% cited, 2016-2023; world comparators use articles that list an institution (as every BC article does)
pc = [w for w in W if w['publication_year'] <= 2023]
res['top10_n'] = len(pc); res['top10_hits'] = sum(map(is_top, pc)); res['top10_share'] = res['top10_hits'] / len(pc)
res['world_top10_affiliated'] = aff['c_top'] / aff['c']
wrate = {k.split('/')[-1]: aff['c_top_by_field'].get(k, 0) / v for k, v in aff['c_by_field'].items() if v}
byf = collections.defaultdict(lambda: [0, 0, ''])
for w in pc:
    f = (w.get('primary_topic') or {}).get('field') or {}
    k = (f.get('id') or 'none').split('/')[-1]
    byf[k][0] += 1; byf[k][1] += is_top(w); byf[k][2] = f.get('display_name') or 'none'
res['top10_by_field'] = {k: {'field': v[2], 'n': v[0], 'top10': v[1], 'world_rate': wrate.get(k)} for k, v in byf.items()}
res['top10_expected_from_field_mix'] = sum(v[0] * (wrate.get(k) or 0) for k, v in byf.items()) / len(pc)
for lab, sel in (('intl', lambda w: any(v['cc'] and v['cc'] != 'CA' for v in insts(w).values())),
                 ('no_intl', lambda w: not any(v['cc'] and v['cc'] != 'CA' for v in insts(w).values()))):
    s = [w for w in pc if sel(w)]
    res[f'top10_{lab}'] = {'n': len(s), 'hits': sum(map(is_top, s))}
json.dump(res, open('../results/bc_collab_union.json', 'w'), indent=1)
# most-cited examples (titles and ids only), private working file
top = sorted(pc, key=lambda w: -(w.get('fwci') or 0))[:40]
json.dump([(w['id'].split('/')[-1], w['publication_year'], w['cited_by_count'], round(w.get('fwci') or 0, 1),
            (w['title'] or '')[:120]) for w in top], open('../works/examples.json', 'w'), indent=0)
print('N', N, {k: round(v / N, 3) for k, v in flags.items()}, 'world company (affiliated)',
      round(res['world_company_share_affiliated'], 3))
print('top10', res['top10_hits'], '/', len(pc), round(res['top10_share'], 3), 'expected from field mix',
      round(res['top10_expected_from_field_mix'], 3), res['top10_intl'], res['top10_no_intl'])
print('BC orgs', res['bc_orgs'][:12]); print('EXT', res['external'][:20]); print('COMP bc', res['companies_bc'])
print('COUNTRIES BY PERIOD', res['n_by_period'], res['countries_by_period'])
