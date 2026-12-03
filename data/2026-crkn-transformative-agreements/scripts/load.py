"""Shared loaders: Canadian institution set, slim work records, per-work flags."""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'results')
WORKS = os.path.join(HERE, '..', 'works')  # local only, not published


def ca_institutions():
    return {i['id'].rsplit('/', 1)[-1]: i for i in json.load(open(os.path.join(DATA, 'ca_institutions.json')))}


def works(years=None):
    """Yield slim work dicts with derived flags:
    known      a corresponding institution is recorded
    corr_ca    any corresponding institution is Canadian
    corr_mix   corresponding institutions in Canada AND abroad (one author with two countries' affiliations, or
               corresponding authors in two countries)
    intl       authors from 2+ countries
    multi      3+ corresponding authors (possible legacy 'everyone is corresponding' artifact)
    hybrid_ok  journal is not fully OA (not flagged OA, not in DOAJ): a hybrid route exists
    """
    CA = set(ca_institutions())
    for f in sorted(glob.glob(os.path.join(WORKS, 'works_ca_*.jsonl'))):
        y = int(f.rsplit('_', 1)[-1].split('.')[0])
        if years and y not in years:
            continue
        for line in open(f):
            try:
                w = json.loads(line)
            except ValueError:
                continue
            w['known'] = bool(w['corr_inst'])
            w['corr_ca'] = any(i in CA for i in w['corr_inst'])
            w['corr_ca_inst'] = [i for i in w['corr_inst'] if i in CA]
            w['corr_mix'] = w['corr_ca'] and len(w['corr_ca_inst']) < len(w['corr_inst'])
            w['intl'] = (w.get('n_countries') or 0) >= 2
            w['multi'] = w['corr_auth_n'] >= 3
            w['hybrid_ok'] = w.get('src_type') == 'journal' and not w.get('src_is_oa') and not w.get('src_doaj')
            yield w
