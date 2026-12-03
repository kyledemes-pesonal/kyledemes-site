"""Who corresponds? On international papers with a Canadian co-author and a known corresponding author, in journals
that aren't fully OA, the share whose corresponding author is in Canada. Deal publisher journals vs control publisher
journals, before (3 years) vs after (the start year and up to 2 more) the deal start, each journal against itself,
journals weighted by papers. 95% interval: bootstrap resampling journals (all of a journal's windows together).
Headline definition (v2): papers whose corresponding institutions are in Canada AND abroad are left out; the rest are
'in Canada' (all corresponding institutions Canadian) or 'abroad'. Other definitions in corr_robust.py.
-> results/did_corr.json"""
import json, collections, random, os
from load import DATA
from defs import DEALS, CONTROLS, LAST

MIN_N = 5
_A = None


def rows():
    global _A
    if _A is None:
        _A = json.load(open(os.path.join(DATA, 'agg_journal.json')))
    return _A


def load(mixed='drop', hj_only=True, intl_only=True, weights=None):
    """journal -> year -> [n_canada, n_abroad]; and publisher of each journal.
    mixed: 'drop' (headline), 'ca' (v1: any Canadian corresponding institution counts), 'for', 'half'.
    weights: optional {(journal, year, is_hybrid): w} applied to each known paper (coverage weighting)."""
    J = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
    P = {}
    cell = collections.Counter()
    for pub, src, y, corr, intl, hj, m, v in rows():
        if m not in ('n', 'hyb') or (intl_only and not intl) or (hj_only and not hj) or src == '-':
            continue
        if corr in ('unk', 'multi'):
            continue
        cell[(src, y, corr, m)] += v
        P[src] = pub
    for (src, y, corr, m), v in cell.items():
        if m != 'n':
            continue
        h = cell[(src, y, corr, 'hyb')]
        parts = ((v - h, False), (h, True))
        for cnt, ish in parts:
            if not cnt:
                continue
            w = cnt * (weights.get((src, y, ish), 1.0) if weights else 1.0)
            if corr == 'ca':
                ca, fo = w, 0
            elif corr == 'for':
                ca, fo = 0, w
            else:  # mix
                if mixed == 'drop':
                    continue
                ca, fo = {'ca': (w, 0), 'for': (0, w), 'half': (w / 2, w / 2)}[mixed]
            J[src][y][0] += ca
            J[src][y][1] += fo
    return J, P


def window(J, src, years):
    ca = sum(J[src][y][0] for y in years)
    n = ca + sum(J[src][y][1] for y in years)
    return ca, n


def windows(s, k=3, last=LAST):
    return range(s - k, s), range(s, min(s + k, last + 1))


def deltas(J, P, pubs, pre, post, min_n=MIN_N, tag=None):
    out = []
    for src, pub in P.items():
        if pub not in pubs:
            continue
        a, na = window(J, src, pre)
        b, nb = window(J, src, post)
        if na >= min_n and nb >= min_n:
            out.append((b / nb - a / na, na + nb, pub, src, tag))
    return out


def wmean(rows_, weighted=True):
    if not rows_:
        return float('nan')
    if not weighted:
        return sum(r[0] for r in rows_) / len(rows_)
    w = sum(r[1] for r in rows_)
    return sum(r[0] * r[1] for r in rows_) / w if w else float('nan')


def boot(t, c, weighted=True, reps=1000, seed=1):
    """resample journals (all of a journal's rows together), separately for deal and control journals"""
    gt, gc = collections.defaultdict(list), collections.defaultdict(list)
    for r in t:
        gt[r[3]].append(r)
    for r in c:
        gc[r[3]].append(r)
    kt, kc = list(gt), list(gc)
    rnd = random.Random(seed)
    est = []
    for _ in range(reps):
        tt = [r for k in (rnd.choice(kt) for _ in kt) for r in gt[k]]
        cc = [r for k in (rnd.choice(kc) for _ in kc) for r in gc[k]]
        est.append(wmean(tt, weighted) - wmean(cc, weighted))
    est.sort()
    return est[int(0.025 * reps)], est[int(0.975 * reps)]


def levels(J, P, pubs, years):
    ca = n = 0
    for src, p in P.items():
        if p in pubs:
            a, b = window(J, src, years)
            ca += a
            n += b
    return (round(100 * ca / n, 1) if n else None), round(n)


def pooled(J, P, deals=DEALS, controls=CONTROLS, k=3, last=LAST, min_n=MIN_N):
    tt, cc = [], []
    for pub, s in deals.items():
        pre, post = windows(s, k, last)
        if len(post) == 0:
            continue
        tt += deltas(J, P, {pub}, pre, post, min_n, pub)
        cc += deltas(J, P, set(controls), pre, post, min_n, pub)
    return tt, cc


def main():
    J, P = load()
    res = {'definition': 'mixed Canada+abroad corresponding papers left out; controls ' + ', '.join(CONTROLS)}
    for pub, s in DEALS.items():
        pre, post = windows(s)
        t = deltas(J, P, {pub}, pre, post)
        c = deltas(J, P, set(CONTROLS), pre, post)
        d = wmean(t) - wmean(c)
        lo, hi = boot(t, c)
        lev = {}
        for name, ps in (('deal', {pub}), ('control', set(CONTROLS))):
            for lab, yrs in (('pre', pre), ('post', post)):
                lev[f'{name}_{lab}'], lev[f'{name}_{lab}_n'] = levels(J, P, ps, yrs)
        res[pub] = {'start': s, 'pre': [pre[0], pre[-1]], 'post': [post[0], post[-1]],
                    'journals_deal': len(t), 'journals_control': len(c),
                    'papers_deal': round(sum(r[1] for r in t)),
                    'within_journal_change_deal_pts': round(100 * wmean(t), 2),
                    'within_journal_change_control_pts': round(100 * wmean(c), 2),
                    'did_pts': round(100 * d, 2), 'ci95': [round(100 * lo, 2), round(100 * hi, 2)], **lev}
        print(f"{pub:14s} start {s}  deal {100*wmean(t):+5.1f}  control {100*wmean(c):+5.1f}  "
              f"DiD {100*d:+5.1f} [{100*lo:+.1f}, {100*hi:+.1f}]  journals {len(t)}/{len(c)}  "
              f"levels deal {lev['deal_pre']}->{lev['deal_post']} control {lev['control_pre']}->{lev['control_post']}")
    tt, cc = pooled(J, P)
    d = wmean(tt) - wmean(cc)
    lo, hi = boot(tt, cc)
    res['_pooled'] = {'did_pts': round(100 * d, 2), 'ci95': [round(100 * lo, 2), round(100 * hi, 2)],
                      'journals_deal': len({r[3] for r in tt}), 'papers_deal': round(sum(r[1] for r in tt))}
    print(f"POOLED DiD {100*d:+.2f} [{100*lo:+.2f}, {100*hi:+.2f}]")
    json.dump(res, open(os.path.join(DATA, 'did_corr.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
