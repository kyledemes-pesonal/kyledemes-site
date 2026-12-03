"""Numbers behind the chart page -> results/chart_data.json (aggregates only, no work or author ids)."""
import json, os, collections, statistics
from load import DATA, ca_institutions
from defs import DEALS, CONTROLS, YEARS, publisher_count
from did_corr import load as load_corr
A = json.load(open(os.path.join(DATA, 'agg_journal.json')))

# 1. uptake: hybrid OA share in non-OA journals, Canadian-led vs led from elsewhere
U = collections.Counter()
for pub, src, y, corr, intl, hj, m, v in A:
    corr = 'ca' if corr == 'mix' else corr  # Canadian-led = any Canadian corresponding institution
    if hj and corr in ('ca', 'for') and m in ('n', 'hyb') and y in YEARS:
        U[(pub, y, corr, m)] += v
uptake = {}
for pub in list(DEALS) + ['Springer Nature']:
    uptake[pub] = {'start': DEALS.get(pub), 'ca': [], 'for': [], 'ca_n': [], 'for_n': []}
    for y in YEARS:
        for c in ('ca', 'for'):
            n = U[(pub, y, c, 'n')]
            uptake[pub][c].append(round(100 * U[(pub, y, c, 'hyb')] / n, 1) if n >= 20 else None)
            uptake[pub][c + '_n'].append(n)

# 2. corresponding share by calendar year, international papers, non-OA journals (did_corr definition: papers with
#    corresponding institutions in Canada and abroad left out)
J, P = load_corr()
def series(pubs):
    out, ns = [], []
    for y in YEARS:
        a = b = 0
        for s, p in P.items():
            if p in pubs:
                a += J[s][y][0]; b += J[s][y][0] + J[s][y][1]
        out.append(round(100 * a / b, 1) if b else None); ns.append(b)
    return out, ns
corr = {}
for name, pubs in [('Wiley', {'Wiley'}), ('Elsevier', {'Elsevier'}), ('SAGE', {'SAGE'}), ('Cambridge UP', {'Cambridge UP'}),
                   ('Oxford UP', {'Oxford UP'}), ('No-deal publishers', set(CONTROLS)), ('Springer Nature', {'Springer Nature'})]:
    s, n = series(pubs)
    corr[name] = {'pct': s, 'n': n, 'start': DEALS.get(name)}

# 3/4 from earlier outputs
event = json.load(open(os.path.join(DATA, 'event_corr.json')))
did = json.load(open(os.path.join(DATA, 'did_corr.json')))
where = json.load(open(os.path.join(DATA, 'did_where.json')))

# 5. universities outside a deal vs participants, same years (agg_inst.json: rolled up to universities)
I = ca_institutions()
C = collections.Counter()
for u, pub, y, hj, intl, m, v in json.load(open(os.path.join(DATA, 'agg_inst.json'))):
    if hj:
        C[(u, pub, y, m)] += v
unis = {u for u, pub, y, m in C}
name2id = {i['display_name']: k for k, i in I.items() if k in unis}
# (university, short name, publisher, years outside the deal); sources: institutions.md, facts review 1 Dec 2026
CASES = [('Memorial University of Newfoundland', 'Memorial', 'Wiley', range(2023, 2026)),
         ('University of Saskatchewan', 'Saskatchewan', 'Wiley', range(2023, 2025)),
         ('Polytechnique Montréal', 'Polytechnique Montréal', 'SAGE', range(2021, 2026)),
         ('Polytechnique Montréal', 'Polytechnique Montréal', 'Oxford UP', range(2024, 2026)),
         ('Polytechnique Montréal', 'Polytechnique Montréal', 'Cambridge UP', range(2022, 2025)),
         ('Université Laval', 'Université Laval', 'IOP', range(2022, 2026)),
         ('Université de Sherbrooke', 'Université de Sherbrooke', 'Cambridge UP', range(2022, 2025)),
         ('University of Regina', 'University of Regina', 'Cambridge UP', range(2022, 2025))]
OUTSIDE = collections.defaultdict(set)  # publisher -> universities outside it at some point in these years
for full, short, pub, yrs in CASES:
    OUTSIDE[pub].add(name2id[full])
inst = []
for full, short, pub, yrs in CASES:
    u = name2id[full]
    n = sum(C[(u, pub, y, 'n')] for y in yrs); h = sum(C[(u, pub, y, 'hyb')] for y in yrs)
    if n < 10:
        continue
    others = []
    for v in unis - OUTSIDE[pub]:
        nv = sum(C[(v, pub, y, 'n')] for y in yrs)
        if nv >= 20:
            others.append(100 * sum(C[(v, pub, y, 'hyb')] for y in yrs) / nv)
    q = statistics.quantiles(others, n=4)
    inst.append({'uni': short, 'pub': pub, 'years': f'{yrs[0]}-{yrs[-1]}', 'pct': round(100 * h / n, 1), 'n': n,
                 'others_median': round(statistics.median(others), 1), 'others_count': len(others),
                 'others_p25': round(q[0], 1), 'others_p75': round(q[2], 1)})

# 6. where: publisher's share of all Canadian-led papers vs its share of all US-coauthored papers, raw, by year
from first_look import PUBS
lab2id = {v: k for k, v in PUBS.items()}
pc = json.load(open(os.path.join(DATA, 'publisher_counts.json')))
ic = json.load(open(os.path.join(DATA, 'imprint_counts.json')))
led = collections.Counter(); ledtot = collections.Counter()
for pub, src, y, cg, intl, hj, m, v in A:
    if m == 'n' and cg in ('ca', 'mix') and y in YEARS:
        led[(pub, y)] += v; ledtot[y] += v
where_raw = {}
for pub in list(DEALS) + ['Springer Nature']:
    pid = lab2id[pub]
    where_raw[pub] = {'start': DEALS.get(pub),
                      'ca_led_pct': [round(100 * led[(pub, y)] / ledtot[y], 2) for y in YEARS],
                      'ca_led_n': [led[(pub, y)] for y in YEARS],
                      'us_pct': [round(100 * publisher_count(pc, ic, 'auth_us', y, pid) / pc['auth_us'][str(y)]['_total'], 2) for y in YEARS],
                      'us_n': [publisher_count(pc, ic, 'auth_us', y, pid) for y in YEARS]}

out = {'where_raw': where_raw, 'years': YEARS, 'uptake': uptake, 'corr': corr, 'event': event, 'did': did, 'where': where, 'inst': inst,
       'n_papers_2014_2025': sum(v for pub, src, y, cg, intl, hj, m, v in A if m == 'n' and y in YEARS)}
json.dump(out, open(os.path.join(DATA, 'chart_data.json'), 'w'))
print(json.dumps(inst, indent=0)); print(json.dumps({k: v['did_pts'] for k, v in did.items() if isinstance(v, dict)}))
