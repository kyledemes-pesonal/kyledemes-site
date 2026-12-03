"""First look, publisher level, before deal dates are pinned down.
For each publisher group and year, on Canadian-coauthored articles and reviews:
  n                    papers
  known_pct            share with a recorded corresponding institution
  corr_ca_pct          share of papers with a known corresponding author where it is Canadian
  intl_corr_ca_pct     same, on international papers only (the who-corresponds test)
  hyb_ca_pct           in journals that aren't fully OA: share of Canadian-corresponding papers published hybrid OA
  hyb_foreign_pct      same, for papers with a Canadian co-author but a foreign corresponding author (control)
Output: results/first_look.csv
"""
import csv, collections, os, sys
from load import works, DATA
from defs import EXCLUDE_IMPRINTS, EXCLUDE_SOURCE_PREFIX

PUBS = {  # OpenAlex publisher id (any level of the lineage) -> label
    'P4310320990': 'Elsevier', 'P4310319965': 'Springer Nature', 'P4310320595': 'Wiley',
    'P4310320547': 'Taylor & Francis', 'P4310320017': 'SAGE', 'P4310320006': 'ACS',
    'P4310311721': 'Cambridge UP', 'P4310311648': 'Oxford UP', 'P4310320083': 'IOP',
    'P4310320556': 'RSC', 'P4310313990': 'De Gruyter Brill', 'P4310312929': 'CSP',
    'P4310315706': 'PLOS', 'P4310319787': 'Royal Society', 'P4310311847': 'Company of Biologists',
    'P4310320497': 'Microbiology Society', 'P4310315676': 'Rockefeller UP', 'P4310319798': 'ACM',
    'P4310320261': 'APS', 'P4310319945': 'BMJ', 'P4310317820': 'Karger', 'P4310315679': 'Optica',
    'P4310320257': 'AIP', 'P4310320263': 'ASM', 'P4310320608': 'JMIR', 'P4310320527': 'Frontiers',
    'P4310310987': 'MDPI', 'P4310318547': 'Wolters Kluwer', 'P4310320155': 'APS (physiology)',
    'P4310320517': 'U Toronto Press', 'P4310320373': 'Annual Reviews', 'P4310311608': 'Portland Press',
    'P4310311710': 'eLife', 'P4310319811': 'Emerald', 'P4310320000': 'Thieme',
}


def label(w):
    lin = w.get('pub_lineage') or []
    if (lin and lin[0] in EXCLUDE_IMPRINTS) or (w.get('src_name') or '').startswith(EXCLUDE_SOURCE_PREFIX):
        return 'Other'
    for p in lin:
        if p in PUBS:
            return PUBS[p]
    return 'Other'


def main():
    c = collections.defaultdict(collections.Counter)
    for w in works():
        for g in (label(w), 'ALL'):
            k = c[(g, w['y'])]
            k['n'] += 1
            if not w['known'] or w['multi']:
                continue
            k['known'] += 1
            k['corr_ca'] += w['corr_ca']
            if w['intl']:
                k['intl_known'] += 1
                k['intl_corr_ca'] += w['corr_ca']
            if w['hybrid_ok']:
                if w['corr_ca']:
                    k['hj_ca'] += 1
                    k['hyb_ca'] += w['oa_status'] == 'hybrid'
                else:
                    k['hj_for'] += 1
                    k['hyb_for'] += w['oa_status'] == 'hybrid'
    pct = lambda a, b: round(100 * a / b, 1) if b else ''
    rows = []
    for (g, y), k in sorted(c.items()):
        rows.append({'publisher': g, 'year': y, 'n': k['n'], 'known_pct': pct(k['known'], k['n']),
                     'corr_ca_pct': pct(k['corr_ca'], k['known']),
                     'intl_known': k['intl_known'], 'intl_corr_ca_pct': pct(k['intl_corr_ca'], k['intl_known']),
                     'hj_ca': k['hj_ca'], 'hyb_ca_pct': pct(k['hyb_ca'], k['hj_ca']),
                     'hj_foreign': k['hj_for'], 'hyb_foreign_pct': pct(k['hyb_for'], k['hj_for'])})
    with open(os.path.join(DATA, 'first_look.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader(); wr.writerows(rows)
    print(len(rows), 'rows')


if __name__ == '__main__':
    main()
