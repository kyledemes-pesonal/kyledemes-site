"""Year-by-year version of did_corr: for each deal publisher, within-journal deviation of the Canadian corresponding
share from the journal's own pre-deal mean (3 years before the start), minus the same for control journals over the
same calendar years. Pooled across deal publishers by year relative to start. Plus a placebo with starts 3 years early.
-> results/event_corr.json"""
import json, os, random
from did_corr import load, MIN_N, wmean
from defs import DEALS, CONTROLS, LAST
from load import DATA

def dev_by_year(J, P, pubs, pre, years):
    """{year: [(deviation, weight), ...]} over journals with MIN_N papers in pre and in that year"""
    out = {y: [] for y in years}
    for src, pub in P.items():
        if pub not in pubs: continue
        ca = sum(J[src][y][0] for y in pre); n = ca + sum(J[src][y][1] for y in pre)
        if n < MIN_N: continue
        base = ca / n
        for y in years:
            a, b = J[src][y]
            if a + b >= 3:
                out[y].append((a / (a + b) - base, a + b))
    return out

def run(shift=0):
    J, P = load()
    rel = {}
    for pub, s0 in DEALS.items():
        s = s0 - shift
        pre = range(s - 3, s)
        years = [y for y in range(s - 6, (s0 if shift else LAST + 1)) if 2014 <= y <= LAST]
        t = dev_by_year(J, P, {pub}, pre, years)
        c = dev_by_year(J, P, set(CONTROLS), pre, years)
        for y in years:
            if t[y] and c[y]:
                rel.setdefault(y - s, []).append((wmean(t[y]) - wmean(c[y]), sum(w for _, w in t[y]), pub))
    out = {}
    for k in sorted(rel):
        v = rel[k]; w = sum(x[1] for x in v)
        out[k] = {'pts': round(100 * sum(x[0] * x[1] for x in v) / w, 2), 'papers': round(w), 'publishers': [x[2] for x in v]}
    return out

if __name__ == '__main__':
    res = {'event': run(0), 'placebo_3y_early': run(3)}
    for name, r in res.items():
        print(name)
        for k, v in r.items():
            print(f'  {k:+d}  {v["pts"]:+5.1f}  papers {v["papers"]:6d}  {",".join(v["publishers"])}')
    json.dump(res, open(os.path.join(DATA, 'event_corr.json'), 'w'), indent=1)
