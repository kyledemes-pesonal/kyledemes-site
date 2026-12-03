"""First stage: did the deals get used? In journals that aren't fully OA, the share of papers published hybrid OA,
for Canadian-led papers vs papers with a Canadian co-author but a foreign corresponding author, by publisher and year.
Also the number of Canadian-led hybrid OA papers per year at the deal publishers, and the papers the corresponding
shift implies. -> results/uptake.json"""
import json, os, collections
from defs import DEALS, CONTROLS
from load import DATA
A = json.load(open(os.path.join(DATA, 'agg_journal.json')))
C = collections.Counter()
for pub, src, y, corr, intl, hj, m, v in A:
    corr = 'ca' if corr == 'mix' else corr  # Canadian-led = any Canadian corresponding institution (the deal can pay)
    if not hj or corr not in ('ca', 'for') or m not in ('n', 'hyb'):
        continue
    g = pub if pub in DEALS else ('Control publishers' if pub in CONTROLS else None)
    if g:
        C[(g, y, corr, m)] += v
        if g in DEALS and corr == 'ca' and m == 'n' and intl:
            C[(g, y, 'intl_ca_n')] += v
    if g in DEALS and intl and m == 'n':
        C[(g, y, 'intl_known')] += v
res = {}
for g in list(DEALS) + ['Control publishers']:
    res[g] = {}
    for y in range(2014, 2027):
        r = {}
        for corr in ('ca', 'for'):
            n = C[(g, y, corr, 'n')]
            r[corr + '_n'] = n
            r[corr + '_hyb_pct'] = round(100 * C[(g, y, corr, 'hyb')] / n, 1) if n else None
        r['ca_hyb_papers'] = C[(g, y, 'ca', 'hyb')]
        r['intl_known'] = C[(g, y, 'intl_known')]
        res[g][y] = r
for g, s in DEALS.items():
    b, a = res[g][s - 1], res[g][min(s + 1, 2025)]
    print(f"{g:13s} start {s}: Canadian-led hybrid {b['ca_hyb_pct']}% ({s-1}) -> {a['ca_hyb_pct']}% ({min(s+1,2025)});"
          f" foreign-led {b['for_hyb_pct']}% -> {a['for_hyb_pct']}%;  Canadian-led hybrid papers 2025: {res[g][2025]['ca_hyb_papers']}")
tot25 = sum(res[g][2025]['ca_hyb_papers'] for g in DEALS)
intl_post = sum(res[g][2025]['intl_known'] for g in DEALS if DEALS[g] <= 2025)
print('Canadian-led hybrid OA papers at the 7 deal publishers, 2025:', tot25)
print('international papers with known corresponding author in their non-OA journals, 2025:', intl_post)
res['_summary'] = {'ca_led_hybrid_2025': tot25, 'intl_known_2025': intl_post}
json.dump(res, open(os.path.join(DATA, 'uptake.json'), 'w'), indent=1)
