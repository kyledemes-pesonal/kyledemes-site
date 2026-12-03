"""How much does the corresponding-author result (did_corr.py) depend on choices? Same within-journal comparison under
other definitions, weights, windows and controls, plus a 'fake deal' test: each publisher with no CRKN deal and steady
corresponding-author records, treated as if it had a deal at each real start year, against the controls (minus
itself). Deal publishers whose change sits inside that range can't be told apart from ordinary publisher-to-publisher
movement. Also corresponding-author coverage by publisher and year (the rule for choosing controls).
-> results/corr_robust.json"""
import json, os, collections
from load import DATA
from defs import DEALS, CONTROLS, CONTROLS_ALL, LAST
import did_corr as dc


def coverage():
    """share of international papers in subscription journals (3+ corresponding set aside) with a corresponding
    institution recorded, by publisher x year; plus per journal x year x hybrid cell for weighting"""
    pub_k, pub_n = collections.Counter(), collections.Counter()
    ck, cn = collections.Counter(), collections.Counter()
    for pub, src, y, corr, intl, hj, m, v in dc.rows():
        if not (intl and hj) or corr == 'multi' or m not in ('n', 'hyb'):
            continue
        known = corr != 'unk'
        if m == 'n':
            pub_n[(pub, y)] += v
            pub_k[(pub, y)] += v * known
        # cell counts by hybrid class: n - hyb = closed/other, hyb = hybrid
        sign = 1 if m == 'n' else -1  # n adds to non-hybrid, hyb moves papers from non-hybrid to hybrid
        cn[(src, y, False)] += sign * v
        ck[(src, y, False)] += sign * v * known
        if m == 'hyb':
            cn[(src, y, True)] += v
            ck[(src, y, True)] += v * known
    weights = {c: cn[c] / ck[c] for c in cn if ck[c] > 0}
    return pub_k, pub_n, weights


def est(J, P, deals=DEALS, controls=CONTROLS, k=3, last=LAST, min_n=dc.MIN_N, weighted=True, ci=True):
    tt, cc = dc.pooled(J, P, deals, controls, k, last, min_n)
    if not weighted:
        d = dc.wmean(tt, False) - dc.wmean(cc, False)
    else:
        d = dc.wmean(tt) - dc.wmean(cc)
    out = {'did_pts': round(100 * d, 2)}
    if ci:
        lo, hi = dc.boot(tt, cc, weighted)
        out['ci95'] = [round(100 * lo, 2), round(100 * hi, 2)]
    out['per_publisher'] = {p: round(100 * (dc.wmean([r for r in tt if r[4] == p], weighted)
                                            - dc.wmean([r for r in cc if r[4] == p], weighted)), 2)
                            for p in deals if any(r[4] == p for r in tt)}
    return out


def main():
    pub_k, pub_n, W = coverage()
    res = {'coverage_by_year': {}}
    pubs = sorted({p for p, y in pub_n})
    for p in pubs:
        res['coverage_by_year'][p] = {y: round(100 * pub_k[(p, y)] / pub_n[(p, y)], 1)
                                      for y in range(2014, LAST + 1) if pub_n[(p, y)] >= 50}
    V = {}
    J, P = dc.load()
    V['headline: mixed left out, controls SN+T&F+ACS'] = est(J, P)
    V['unweighted (each journal counts the same)'] = est(J, P, weighted=False)
    V['controls: Springer Nature only'] = est(J, P, controls=['Springer Nature'])
    V['controls: all nine (v1 list)'] = est(J, P, controls=CONTROLS_ALL)
    V['2-year windows'] = est(J, P, k=2)
    V['1-year windows (year before vs start year)'] = est(J, P, k=1)
    V['2025 left out (drops RSC)'] = est(J, P, last=2024)
    V['without Cambridge'] = est(J, P, deals={k: v for k, v in DEALS.items() if k != 'Cambridge UP'})
    V['steady-record deal publishers only (SAGE, Wiley, Elsevier)'] = est(J, P, deals={k: DEALS[k] for k in ('SAGE', 'Wiley', 'Elsevier')})
    for mode, lab in (('ca', 'mixed counted as Canada (v1 definition)'), ('half', 'mixed counted as half'),
                      ('for', 'mixed counted as abroad')):
        Jm, Pm = dc.load(mixed=mode)
        V[lab] = est(Jm, Pm)
    Jw, Pw = dc.load(weights=W)
    V['coverage-weighted (each paper weighted by 1 / recording rate of its journal, year and open status)'] = est(Jw, Pw)
    Jw, Pw = dc.load(mixed='ca', weights=W)
    V['coverage-weighted, mixed counted as Canada'] = est(Jw, Pw)
    res['variants'] = V
    for k, v in V.items():
        print(f"{v['did_pts']:+6.2f} {v.get('ci95')}  {k}")
    # fake deals: steady-record publishers without a CRKN read-and-publish deal (80%+ coverage every year)
    steady = [p for p in pubs if p not in DEALS and p not in ('Other', 'CSP', 'PLOS')
              and len(res['coverage_by_year'][p]) == LAST - 2013
              and min(res["coverage_by_year"][p].values()) >= 80]
    fakes = []
    for cp in steady:
        ctrl = [c for c in CONTROLS if c != cp] or CONTROLS
        for s in sorted(set(DEALS.values())):
            pre, post = dc.windows(s)
            t = dc.deltas(J, P, {cp}, pre, post)
            c = dc.deltas(J, P, set(ctrl), pre, post)
            n = sum(r[1] for r in t)
            if n >= 1000:
                fakes.append({'publisher': cp, 'start': s, 'papers': round(n),
                              'did_pts': round(100 * (dc.wmean(t) - dc.wmean(c)), 2)})
    res['fake_deals'] = {'publishers_tested': steady, 'min_papers': 1000, 'runs': fakes,
                         'range_pts': [min(f['did_pts'] for f in fakes), max(f['did_pts'] for f in fakes)] if fakes else None}
    print('fake-deal publishers', steady)
    print('fake-deal range', res['fake_deals']['range_pts'], len(fakes), 'runs')
    for f in sorted(fakes, key=lambda f: f['did_pts']):
        print('  ', f)
    json.dump(res, open(os.path.join(DATA, 'corr_robust.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
