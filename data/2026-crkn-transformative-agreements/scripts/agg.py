"""One pass over the downloaded works -> compact aggregates the analyses read.
Keys: (publisher label, journal id, year, corr, intl, hj, measure) where
  corr: 'ca'    every corresponding institution is in Canada
        'mix'   corresponding institutions in Canada and abroad (dual affiliation, or two corresponding authors)
        'for'   corresponding institutions all outside Canada
        'unk'   none recorded
        'multi' 3+ corresponding authors flagged (possible legacy 'everyone is corresponding' artifact; set aside)
  intl: authors from 2+ countries
  hj:   journal not fully OA (hybrid route exists; journal flags as of the pull)
  measure: n, hyb (oa_status hybrid), gold, oa (any OA)
Publisher labels: first_look.label (deal-excluded imprints such as Mary Ann Liebert, Hindawi, Cell Press -> 'Other').
Also per Canadian university (education, 3,000+ works; child institutes rolled up to their university, each paper
counted once per university): (university, publisher, year, hj, intl, measure) for papers with a Canadian
corresponding institution ('ca' or 'mix').
-> results/agg_journal.json, results/agg_inst.json"""
import json, collections, os
from load import works, DATA, ca_institutions
from first_look import label


def universities():
    I = ca_institutions()
    unis = {k for k, i in I.items() if i['type'] == 'education' and i['works_count'] > 3000}
    to_uni = {}
    for k, i in I.items():
        if k in unis:
            to_uni[k] = k
            continue
        for a in (i.get('lineage') or []):
            a = a.rsplit('/', 1)[-1]
            if a in unis:
                to_uni[k] = a
                break
    return unis, to_uni


def main():
    unis, to_uni = universities()
    J = collections.Counter()
    I = collections.Counter()
    for w in works():
        pub = label(w)
        if w['multi']:
            corr = 'multi'
        elif not w['known']:
            corr = 'unk'
        elif w['corr_ca']:
            corr = 'mix' if w['corr_mix'] else 'ca'
        else:
            corr = 'for'
        key = (pub, w['src'] or '-', w['y'], corr, w['intl'], w['hybrid_ok'])
        hyb = w['oa_status'] == 'hybrid'
        J[key + ('n',)] += 1
        J[key + ('hyb',)] += hyb
        J[key + ('gold',)] += w['oa_status'] == 'gold'
        J[key + ('oa',)] += bool(w['is_oa'])
        if corr in ('ca', 'mix'):
            for u in {to_uni[i] for i in w['corr_ca_inst'] if i in to_uni}:
                k = (u, pub, w['y'], w['hybrid_ok'], w['intl'])
                I[k + ('n',)] += 1
                I[k + ('hyb',)] += hyb
    json.dump([list(k) + [v] for k, v in J.items() if v], open(os.path.join(DATA, 'agg_journal.json'), 'w'))
    json.dump([list(k) + [v] for k, v in I.items() if v], open(os.path.join(DATA, 'agg_inst.json'), 'w'))
    print(len(J), len(I))


if __name__ == '__main__':
    main()
