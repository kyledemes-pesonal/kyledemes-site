"""Who pays for Canadian journal publishing: OpenAlex analysis by field (SSH / STEM / Health).

Inputs (all made by scripts in this folder, from the public OpenAlex API):
  data/ca_works_<year>.jsonl   every article/review with a Canadian author (fetch_ca_works.py)
  data/ca_sources.json         every source with country_code:CA (fetch_ca_sources.py)
  data/ca_sources_<year>.jsonl every article/review in a CA-country source, any author country (fetch_by_filter.py)
  data/csp_<year>.jsonl, data/erudit_2024.jsonl                                              (fetch_by_filter.py)
  api_counts.json              the API's own count/group_by numbers, used for validation (api_counts.py)
  data/cmaj_titles_<year>.json  CMAJ titles, for the CMAJ price rule below                         (fetch_cmaj_titles.py)
Outputs: results.json (unrounded), tables.md (rounded tables).   Run: python3 analyze.py
"""
import json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda p: os.path.join(HERE, p)
FX = 1.38  # CAD per USD: round rate close to the Bank of Canada's 2024 annual average (about 1.37)
FIELD = {'2': 'SSH', '1': 'STEM', '3': 'STEM', '4': 'Health', None: 'No domain'}
FIELDS = ['SSH', 'STEM', 'Health', 'No domain']
STATUSES = ['diamond', 'gold', 'hybrid', 'green', 'bronze', 'closed']
YEARS = [y for y in (2024, 2025) if os.path.exists(D(f'data/ca_works_{y}.jsonl'))]
api = json.load(open(D('api_counts.json')))['checks']

# ---------------------------------------------------------------- host / publisher groups
CSP_IDS = {'P4310312929', 'P4310313060'}           # P4310313060 merged into P4310312929
CMA_IDS = {'P4310320072'}                          # Canadian Medical Association (CMAJ group, CMA Impact / Joule)
UTP_IDS = {'P4310320517'}                          # University of Toronto Press
ERUDIT_PUB_IDS = {'P4310313076', 'P4324035611'}    # "Érudit" and "Erudit Consortium" publisher records
JMIR_NAME = 'JMIR Publications'
BACKFILE = {'S4387292482'}  # Cahiers francophones de soins palliatifs: back issues (vols 1-17) dated 2024 (caught by spike_scan.py on a 10 Dec pull)
JPN = 'S141047287'                                 # J Psychiatry Neurosci: CSP in OpenAlex; CMA Impact/Joule until Sept 2025
FED_IDS = {  # federal departments/agencies that host CA-country sources (publisher or institution records)
    'P4310312987': 'Public Health Agency of Canada', 'P4310312968': 'Health Canada', 'P4310312967': 'Minister of Health',
    'P4310312991': 'Statistics Canada', 'P4310312892': 'National Research Council Canada',
    'P4310312999': 'Canadian Defence Academy', 'I2802286613': 'Government of Canada',
    'I1342547582': 'Environment and Climate Change Canada', 'I1281735042': 'Natural Resources Canada',
    'I1331897569': 'Agriculture and Agri-Food Canada', 'I1291123497': 'Public Safety Canada',
    'I4210153423': 'Shared Services Canada', 'I898769471': 'Bank of Canada'}
MULTI = {  # top of host lineage (or host) -> large international publisher
    'Elsevier BV': 'Elsevier', 'Elsevier': 'Elsevier', 'RELX Group (Netherlands)': 'Elsevier',
    'Springer Nature': 'Springer Nature', 'Springer Science+Business Media': 'Springer Nature',
    'BioMed Central': 'Springer Nature', 'Nature Portfolio': 'Springer Nature',
    'Wiley': 'Wiley', 'John Wiley & Sons': 'Wiley', 'Wiley-Blackwell': 'Wiley',
    'Informa': 'Taylor & Francis', 'Taylor & Francis': 'Taylor & Francis', 'Routledge': 'Taylor & Francis',
    'Cambridge University Press': 'Cambridge University Press', 'Oxford University Press': 'Oxford University Press',
    'SAGE Publishing': 'SAGE', 'Multidisciplinary Digital Publishing Institute': 'MDPI',
    'Wolters Kluwer': 'Wolters Kluwer', 'Lippincott Williams & Wilkins': 'Wolters Kluwer',
    'De Gruyter': 'De Gruyter', 'Walter de Gruyter': 'De Gruyter', 'Brill': 'Brill',
    'Emerald Publishing': 'Emerald', 'Frontiers Media': 'Frontiers', 'IOP Publishing': 'IOP Publishing'}
GROUPS = ['Érudit (DOI 10.7202)', 'Canadian Science Publishing', 'CMA (CMAJ group)', 'University of Toronto Press',
          'Federal government', 'JMIR Publications (Toronto, commercial OA)', 'Large international publishers',
          'Canada-registered hosts with mostly foreign authors', 'No publisher recorded in OpenAlex',
          'Universities, societies and other Canadian hosts']


# ---------------------------------------------------------------- APC list-price adjustments (verification review, 18 Dec 2026)
# 1. OpenAlex has no list price for CSP's hybrid articles. Price them at CSP's 2026 APC for Canadian authors (CAD),
#    from cdnsciencepub.com/journal/<code>/publication-fees, read 9 Oct 2026.
CSP_APC_CAD = {
    'Canadian Journal of Fisheries and Aquatic Sciences': 3950, 'Canadian Journal of Zoology': 3900,
    'Canadian Journal of Forest Research': 3750, 'Environmental Reviews': 3750, 'Canadian Journal of Civil Engineering': 3700,
    'Canadian Geotechnical Journal': 3700, 'Applied Physiology, Nutrition, and Metabolism': 3650, 'Biochemistry and Cell Biology': 3600,
    'Botany': 3500, 'Canadian Journal of Microbiology': 3500, 'Canadian Journal of Physiology and Pharmacology': 3500,
    'Canadian Journal of Chemistry': 3400, 'Canadian Journal of Earth Sciences': 3400, 'Canadian Journal of Physics': 3400,
    'Genome': 3400, 'Canadian Journal of Plant Science': 1350, 'Canadian Journal of Animal Science': 1350,
    'Canadian Journal of Soil Science': 1350, 'Transactions of the Canadian Society for Mechanical Engineering': 1350,
    'FACETS': 2650, 'Arctic Science': 2400, 'Drone Systems and Applications': 1600}
# 2. OpenAlex puts CMAJ's APC (CAD 3,500) on every CMAJ item, but CMAJ charges it on research papers only; the rest are
#    commentaries, practice pieces and essays, and French translations are separate records of the same papers.
#    Count English CMAJ items whose titles name a study design (titles: fetch_cmaj_titles.py).
# 3. APCs listed in CAD: use the CAD price itself rather than OpenAlex's USD conversion and back.
CMAJ = 'S4362743'
CMAJ_RESEARCH = re.compile(r'\b(stud(y|ies)|analys[ie]s|meta-analysis|trial|survey|cohort|evaluation|estimates|guideline|'
                           r'population-based|qualitative|retrospective|prospective|cross-sectional|randomi[sz]ed|trends in)\b', re.I)
_norm = lambda s: re.sub(r'[^a-z]', '', (s or '').lower())
CSP_APC_N = {_norm(k): v for k, v in CSP_APC_CAD.items()}


def load_works(y):
    """ca_works_<year>.jsonl with the three price adjustments applied to apc_list_usd (raw apc_list_val kept)."""
    W = [json.loads(l) for l in open(D(f'data/ca_works_{y}.jsonl'))]
    tp = D(f'data/cmaj_titles_{y}.json')
    titles = json.load(open(tp)) if os.path.exists(tp) else None
    for w in W:
        w['apc_adjust'] = None
        if w['apc_list_cur'] == 'CAD' and w['apc_list_val']:
            w['apc_list_usd'] = w['apc_list_val'] / FX
            w['apc_adjust'] = 'CAD list price used'
        lin = set(w.get('host_lineage') or []) | ({w['host']} if w.get('host') else set())
        if w['oa_status'] == 'hybrid' and not w['apc_list_usd'] and lin & CSP_IDS and _norm(w['src_name']) in CSP_APC_N:
            w['apc_list_usd'] = CSP_APC_N[_norm(w['src_name'])] / FX
            w['apc_adjust'] = 'CSP hybrid priced at CSP 2026 APC'
        if w['src'] == CMAJ and titles is not None and w['apc_list_usd']:
            if w['lang'] == 'fr' or not CMAJ_RESEARCH.search(titles.get(w['id'], '')):
                w['apc_list_usd'] = 0
                w['apc_adjust'] = 'CMAJ: not a research paper, or a French translation'
    return W

sid = lambda x: x
srcs = {s['id']: s for s in json.load(open(D('data/ca_sources.json')))['sources']}
CA_SRC = set(srcs)


def multi(w):
    names = w.get('host_lineage_names') or []
    for n in [names[-1]] if names else []:
        if n in MULTI:
            return MULTI[n]
    return MULTI.get(w.get('host_name'))


def is_erudit(w):
    return (w.get('doi') or '').lower().startswith('10.7202/')


def host_label(w):
    if is_erudit(w):
        return 'Érudit (DOI 10.7202)'
    return multi(w) or w.get('host_name') or '(no publisher recorded)'


# Rule-based group: hosts with >=50 works in CA-country sources in the year and <10% of them Canadian-authored
def foreign_hosts(year):
    p = D(f'data/ca_sources_{year}.jsonl')
    if not os.path.exists(p):
        return set(), {}
    n, ca = collections.Counter(), collections.Counter()
    for l in open(p):
        w = json.loads(l)
        h = w.get('host') or None
        if h:
            n[h] += 1
            ca[h] += 'CA' in w['countries']
    fh = {h for h in n if n[h] >= 50 and ca[h] / n[h] < 0.10}
    return fh, {h: (n[h], ca[h]) for h in fh}


FOREIGN, FOREIGN_DETAIL = {}, {}
for y in (2024, 2025):
    FOREIGN[y], FOREIGN_DETAIL[y] = foreign_hosts(y)


def host_group(w, year):
    lin = set(w.get('host_lineage') or []) | ({w['host']} if w.get('host') else set())
    if is_erudit(w):
        return GROUPS[0]
    if lin & CSP_IDS:
        return GROUPS[1]
    if lin & CMA_IDS:
        return GROUPS[2]
    if lin & UTP_IDS:
        return GROUPS[3]
    if lin & set(FED_IDS):
        return GROUPS[4]
    if w.get('host_name') == JMIR_NAME:
        return GROUPS[5]
    if multi(w):
        return GROUPS[6]
    if w.get('host') in FOREIGN.get(year, set()):
        return GROUPS[7]
    if not w.get('host'):
        return GROUPS[8]
    return GROUPS[9]


# ---------------------------------------------------------------- corresponding-author definition
def corr_known(w):
    return w['n_corr_authorships'] > 0 or bool(w['corr_insts'])


def is_cc(w):
    """Canadian corresponding author: a corresponding authorship lists CA among its countries, or a
    corresponding_institution_id is an institution with country_code CA (from the work's own authorships)."""
    return 'CA' in w['corr_countries'] or any(v == 'CA' for v in w['corr_inst_cc'].values())


def cc_only(w):
    cs = set(w['corr_countries']) | {v for v in w['corr_inst_cc'].values() if v}
    return cs == {'CA'}


def pct(a, b):
    return 100 * a / b if b else None


def by_field(ws, key=lambda w: True):
    c = collections.Counter(FIELD[w['domain']] for w in ws if key(w))
    c['Total'] = sum(c[f] for f in FIELDS)
    return c


# ---------------------------------------------------------------- analysis
R = {'fx_cad_per_usd': FX, 'years': YEARS, 'definitions': {
    'SSH': 'primary_topic.domain.id 2 (Social Sciences; OpenAlex puts Arts and Humanities in this domain)',
    'STEM': 'primary_topic.domain.id 1 (Life Sciences) or 3 (Physical Sciences)',
    'Health': 'primary_topic.domain.id 4 (Health Sciences)',
    'Canadian corresponding author': 'any authorship with is_corresponding=true whose countries include CA, or any '
                                     'corresponding_institution_ids entry whose institution country_code is CA',
    'APC money': 'sum of apc_list.value_usd over gold + hybrid works (OpenAlex converts list prices to USD); CAD = USD x FX; adjusted by load_works (CSP hybrid priced, CMAJ research papers only, CAD prices used)',
    'Canadian-based venue': 'primary_location.source has country_code CA (1,802 sources)',
    'foreign-authored host rule': 'host with >=50 works in CA-country sources that year and <10% of them Canadian-authored'},
    'foreign_hosts_detail': {y: {h: v for h, v in d.items()} for y, d in FOREIGN_DETAIL.items()}}
VAL = []

for y in YEARS:
    W = load_works(y)
    ids = [w['id'] for w in W]
    assert len(ids) == len(set(ids)), 'duplicate works'
    Y = R[str(y)] = {}
    # Q1
    n = by_field(W)
    Y['Q1_counts'] = {'counts': dict(n), 'share_pct': {f: pct(n[f], n['Total']) for f in FIELDS},
                      'by_domain': dict(collections.Counter(w['domain'] for w in W))}
    a = api[f'Q1_{y}_total']['count']
    VAL.append((f'Q1 {y} total', len(W), a))
    for k, _, c in api[f'Q1_{y}_by_domain']['groups']:
        VAL.append((f'Q1 {y} domain {k}', sum(1 for w in W if w['domain'] == k), c))
    # corresponding coverage
    CC = [w for w in W if is_cc(w)]
    Y['corresponding'] = {
        'works': len(W), 'with_any_corresponding_info': sum(1 for w in W if corr_known(w)),
        'with_corresponding_authorship_flag': sum(1 for w in W if w['n_corr_authorships'] > 0),
        'canadian_corresponding': len(CC), 'canadian_corresponding_only': sum(1 for w in W if cc_only(w)),
        'canadian_corresponding_shared_with_other_country': sum(1 for w in CC if not cc_only(w)),
        'cc_via_authorship_flag': sum(1 for w in W if 'CA' in w['corr_countries']),
        'cc_via_institution_only': sum(1 for w in CC if 'CA' not in w['corr_countries']),
        'no_corresponding_info': sum(1 for w in W if not corr_known(w)),
        'foreign_corresponding_only': sum(1 for w in W if corr_known(w) and not is_cc(w)),
        'truncated_refetched': sum(1 for w in W if w.get('refetched_single')),
        'by_field': {f: {'works': n[f], 'cc': by_field(CC)[f], 'no_info': by_field(W, lambda w: not corr_known(w))[f],
                         'cc_pct_of_all': pct(by_field(CC)[f], n[f]),
                         'cc_pct_of_known': pct(by_field(CC)[f], by_field(W, corr_known)[f])} for f in FIELDS + ['Total']}}
    VAL.append((f'corresponding flag {y}', Y['corresponding']['with_corresponding_authorship_flag'],
                api[f'Q1_{y}_with_corresponding_flag']['count']))

    # Q2
    def oa_table(ws):
        t = {}
        for f in FIELDS + ['Total']:
            sub = [w for w in ws if f == 'Total' or FIELD[w['domain']] == f]
            c = collections.Counter(w['oa_status'] for w in sub)
            t[f] = {'n': len(sub), 'counts': {s: c.get(s, 0) for s in STATUSES},
                    'pct': {s: pct(c.get(s, 0), len(sub)) for s in STATUSES},
                    'other_values': {k: v for k, v in c.items() if k not in STATUSES},
                    'diamond_doaj': sum(1 for w in sub if w['oa_status'] == 'diamond' and w['src_doaj']),
                    'diamond_not_doaj': sum(1 for w in sub if w['oa_status'] == 'diamond' and not w['src_doaj']),
                    'in_ca_source': sum(1 for w in sub if w['src'] in CA_SRC)}
        return t
    Y['Q2_oa_status_all'] = oa_table(W)
    Y['Q2_oa_status_cc'] = oa_table(CC)
    for d in ('1', '2', '3', '4', 'null'):
        for k, _, c in api[f'Q2_{y}_oa_status_domain_{d}']['groups']:
            VAL.append((f'Q2 {y} domain {d} {k}', sum(1 for w in W if (w['domain'] or 'null') == d and w['oa_status'] == k), c))
        VAL.append((f'Q2 {y} domain {d} diamond in DOAJ', sum(1 for w in W if (w['domain'] or 'null') == d and w['oa_status'] == 'diamond' and w['src_doaj']),
                    api[f'Q2_{y}_diamond_in_doaj_domain_{d}']['count']))

    # Q3
    def apc_table(ws):
        t = {}
        for f in FIELDS + ['Total']:
            sub = [w for w in ws if f == 'Total' or FIELD[w['domain']] == f]
            g = [w for w in sub if w['oa_status'] == 'gold']
            h = [w for w in sub if w['oa_status'] == 'hybrid']
            gh = g + h
            s = lambda xs, k='apc_list_usd': sum(w[k] or 0 for w in xs)
            other = [w for w in sub if w['oa_status'] not in ('gold', 'hybrid') and w['apc_list_usd']]
            pub = collections.defaultdict(lambda: [0, 0.0])
            for w in gh:
                p = pub[host_label(w)]
                p[0] += 1
                p[1] += w['apc_list_usd'] or 0
            t[f] = {
                'works': len(sub), 'gold_n': len(g), 'hybrid_n': len(h),
                'gold_with_apc_list': sum(1 for w in g if w['apc_list_usd']),
                'hybrid_with_apc_list': sum(1 for w in h if w['apc_list_usd']),
                'gold_missing_apc_list': sum(1 for w in g if not w['apc_list_usd']),
                'hybrid_missing_apc_list': sum(1 for w in h if not w['apc_list_usd']),
                'apc_list_usd_gold': s(g), 'apc_list_usd_hybrid': s(h), 'apc_list_usd_total': s(gh),
                'apc_list_cad_gold': s(g) * FX, 'apc_list_cad_hybrid': s(h) * FX, 'apc_list_cad_total': s(gh) * FX,
                'mean_apc_list_usd_gold': s(g) / max(1, sum(1 for w in g if w['apc_list_usd'])),
                'mean_apc_list_usd_hybrid': s(h) / max(1, sum(1 for w in h if w['apc_list_usd'])),
                'apc_paid_n': sum(1 for w in gh if w['apc_paid_usd']),
                'apc_paid_usd_gold': s(g, 'apc_paid_usd'), 'apc_paid_usd_hybrid': s(h, 'apc_paid_usd'),
                'apc_paid_usd_total': s(gh, 'apc_paid_usd'), 'apc_paid_cad_total': s(gh, 'apc_paid_usd') * FX,
                'apc_paid_equals_list_n': sum(1 for w in gh if w['apc_paid_usd'] and w['apc_paid_usd'] == w['apc_list_usd']),
                'apc_list_currency': dict(collections.Counter(w['apc_list_cur'] for w in gh if w['apc_list_usd'])),
                'apc_list_usd_in_ca_sources': s([w for w in gh if w['src'] in CA_SRC]),
                'apc_list_n_in_ca_sources': sum(1 for w in gh if w['src'] in CA_SRC and w['apc_list_usd']),
                'non_gold_hybrid_with_apc_list_n': len(other), 'non_gold_hybrid_with_apc_list_usd': s(other),
                # sensitivity: gold/hybrid works with no list price priced at the field's mean list price for that status
                'imputed_missing_usd': (sum(1 for w in g if not w['apc_list_usd']) * s(g) / max(1, sum(1 for w in g if w['apc_list_usd'])) +
                                        sum(1 for w in h if not w['apc_list_usd']) * s(h) / max(1, sum(1 for w in h if w['apc_list_usd']))),
                'top_publishers_by_apc_list': [{'host': k, 'works': v[0], 'apc_list_usd': v[1], 'apc_list_cad': v[1] * FX}
                                               for k, v in sorted(pub.items(), key=lambda kv: -kv[1][1])[:10]],
            }
        return t
    Y['Q3_apc_cc'] = apc_table([w for w in CC if w['src'] not in BACKFILE])
    Y['Q3_apc_any_canadian_author'] = apc_table([w for w in W if w['src'] not in BACKFILE])
    Y['apc_adjustments_cc'] = {k: [sum(1 for w in CC if w['apc_adjust'] == k), sum(w['apc_list_usd'] or 0 for w in CC if w['apc_adjust'] == k) * FX]
                               for k in sorted({w['apc_adjust'] for w in CC if w['apc_adjust']})}
    for d in ('1', '2', '3', '4', 'null'):
        VAL.append((f'Q3 {y} domain {d} gold+hybrid', sum(1 for w in W if (w['domain'] or 'null') == d and w['oa_status'] in ('gold', 'hybrid')),
                    api[f'Q3_{y}_gold_hybrid_domain_{d}']['count']))
        VAL.append((f'Q3 {y} domain {d} gold+hybrid with apc_list', sum(1 for w in W if (w['domain'] or 'null') == d and w['oa_status'] in ('gold', 'hybrid') and (w['apc_list_val'] or 0) > 0),
                    api[f'Q3_{y}_gold_hybrid_with_apc_list_domain_{d}']['count']))

    # Q4
    IN = [w for w in W if w['src'] in CA_SRC]
    J = [w for w in IN if w['src_type'] == 'journal']
    q4 = {'in_ca_sources': dict(by_field(IN)), 'in_ca_journals': dict(by_field(J)),
          'in_ca_sources_by_source_type': dict(collections.Counter(w['src_type'] for w in IN)),
          'share_of_field_pct_sources': {f: pct(by_field(IN)[f], n[f]) for f in FIELDS + ['Total']},
          'share_of_field_pct_journals': {f: pct(by_field(J)[f], n[f]) for f in FIELDS + ['Total']},
          'cc_in_ca_journals': dict(by_field([w for w in J if is_cc(w)])),
          'cc_share_of_field_pct_journals': {f: pct(by_field([w for w in J if is_cc(w)])[f], by_field(CC)[f]) for f in FIELDS + ['Total']},
          'oa_status_in_ca_journals': oa_table(J),
          'erudit_doi_ca_authored_total': sum(1 for w in W if is_erudit(w)),
          'erudit_doi_ca_authored_in_ca_sources': sum(1 for w in IN if is_erudit(w)),
          'erudit_doi_ca_authored_not_in_ca_sources': sum(1 for w in W if is_erudit(w) and w['src'] not in CA_SRC),
          'erudit_publisher_record_non_10_7202': sum(1 for w in J if set(w['host_lineage']) & ERUDIT_PUB_IDS and not is_erudit(w)),
          'in_ca_journals_excl_backfile_artifact': dict(by_field([w for w in J if w['src'] not in BACKFILE])),
          'share_of_field_pct_journals_excl_backfile': {f: pct(by_field([w for w in J if w['src'] not in BACKFILE])[f], n[f]) for f in FIELDS + ['Total']},
          'backfile_artifact_works': dict(by_field([w for w in J if w['src'] in BACKFILE])),
          'jpn_works_counted_as_csp': sum(1 for w in J if w['src'] == JPN),
          'jpn_works_by_field': dict(collections.Counter(FIELD[w['domain']] for w in J if w['src'] == JPN)),
          'groups': {}, 'top20': {}, 'federal_hosts_seen': dict(collections.Counter(FED_IDS[h] for w in J for h in (set(w['host_lineage']) | {w['host']}) & set(FED_IDS)))}
    for f in FIELDS + ['Total']:
        sub = [w for w in J if (f == 'Total' or FIELD[w['domain']] == f) and w['src'] not in BACKFILE]  # back issues left out
        gc = collections.Counter(host_group(w, y) for w in sub)
        rest = [w for w in sub if host_group(w, y) == GROUPS[9]]
        q4['groups'][f] = {'n': len(sub), 'counts': {g: gc.get(g, 0) for g in GROUPS},
                           'pct': {g: pct(gc.get(g, 0), len(sub)) for g in GROUPS},
                           'rest_on_ojs_n': sum(1 for w in rest if srcs[w['src']].get('is_ojs')),
                           'rest_by_host_top': collections.Counter(w['host_name'] for w in rest).most_common(15)}
        hc = collections.Counter(host_label(w) for w in sub)
        q4['top20'][f] = [{'host': h, 'works': c, 'pct': pct(c, len(sub)),
                           'group': collections.Counter(host_group(w, y) for w in sub if host_label(w) == h).most_common(1)[0][0]}
                          for h, c in hc.most_common(20)]
    Y['Q4_canadian_venues'] = q4
    VAL.append((f'Q4 {y} in CA sources', len(IN), api[f'Q4_{y}_in_CA_sources']['count']))
    VAL.append((f'Q4 {y} in CA journals', len(J), api[f'Q4_{y}_in_CA_journals']['count']))
    for k, _, c in api[f'Q4_{y}_in_CA_sources_by_domain']['groups']:
        VAL.append((f'Q4 {y} in CA sources domain {k}', sum(1 for w in IN if w['domain'] == k), c))
    VAL.append((f'Q4 {y} Erudit DOI CA-authored', q4['erudit_doi_ca_authored_total'], api[f'Q4_{y}_erudit_doi_all_CA_authored']['count']))

# ---------------------------------------------------------------- Q5 Canadian-based journals as businesses
def q5(year):
    p = D(f'data/ca_sources_{year}.jsonl')
    if not os.path.exists(p):
        return None
    W = [json.loads(l) for l in open(p)]
    per = collections.defaultdict(list)
    for w in W:
        per[w['src']].append(w)
    rows = []
    for s, ws in per.items():
        meta = srcs.get(s, {})
        if meta.get('type') != 'journal' or len(ws) < 10:
            continue
        dc = collections.Counter(FIELD[w['domain']] for w in ws)
        maj = max(['SSH', 'STEM', 'Health'], key=lambda f: (dc.get(f, 0), f == 'SSH'))  # ties -> SSH, then order
        oc = collections.Counter(w['oa_status'] for w in ws)
        apc = meta.get('apc_usd') or max([p.get('price') or 0 for p in meta.get('apc_prices') or []] or [0])
        is_oa, doaj = bool(meta.get('is_oa')), bool(meta.get('is_in_doaj'))
        if (is_oa or doaj) and apc:
            cat = 'OA journal, APC listed'
        elif (is_oa or doaj) and doaj:
            cat = 'OA journal, no APC, in DOAJ (diamond)'
        elif is_oa or doaj:
            cat = 'OA journal, no APC on record, not in DOAJ (APC status unverified)'
        elif oc.get('hybrid', 0) > 0:
            cat = 'Subscription/hybrid (has paid-OA articles)'
        else:
            cat = 'Subscription or free-to-read, no paid OA seen'
        ca_n = sum(1 for w in ws if 'CA' in w['countries'])
        rows.append({'src': s, 'name': meta.get('display_name'), 'host': meta.get('host_organization_name'),
                     'host_group': collections.Counter(host_group(w, year) for w in ws).most_common(1)[0][0],
                     'n': len(ws), 'ca_authored': ca_n, 'ca_pct': pct(ca_n, len(ws)), 'field': maj,
                     'field_counts': dict(dc), 'oa_status': dict(oc), 'is_oa': is_oa, 'is_in_doaj': doaj,
                     'apc_usd': meta.get('apc_usd'), 'apc_max_listed': apc, 'is_ojs': meta.get('is_ojs'), 'category': cat})
    cats = ['OA journal, no APC, in DOAJ (diamond)', 'OA journal, no APC on record, not in DOAJ (APC status unverified)',
            'OA journal, APC listed', 'Subscription/hybrid (has paid-OA articles)', 'Subscription or free-to-read, no paid OA seen']

    def xtab(rs):
        t = {}
        for f in ['SSH', 'STEM', 'Health', 'Total']:
            sub = [r for r in rs if f == 'Total' or r['field'] == f]
            t[f] = {'journals': len(sub), 'works': sum(r['n'] for r in sub), 'ca_authored_works': sum(r['ca_authored'] for r in sub),
                    'by_category_journals': {c: sum(1 for r in sub if r['category'] == c) for c in cats},
                    'by_category_works': {c: sum(r['n'] for r in sub if r['category'] == c) for c in cats},
                    'by_category_ca_authored_works': {c: sum(r['ca_authored'] for r in sub if r['category'] == c) for c in cats},
                    'majority_diamond_works_journals': sum(1 for r in sub if r['oa_status'].get('diamond', 0) * 2 > r['n']),
                    'on_ojs': sum(1 for r in sub if r['is_ojs']),
                    'by_host_group_journals': dict(collections.Counter(r['host_group'] for r in sub))}
        return t
    return {'all_ca_country_sources_with_works': len(per),
            'journals_active_ge10': len(rows), 'categories': cats,
            'xtab_all_active': xtab(rows),
            'xtab_canadian_oriented_ge25pct': xtab([r for r in rows if r['ca_pct'] >= 25]),
            'xtab_ca_pct_lt10': xtab([r for r in rows if r['ca_pct'] < 10]),
            'n_ca_pct_ge50': sum(1 for r in rows if r['ca_pct'] >= 50),
            'n_ca_pct_ge25': sum(1 for r in rows if r['ca_pct'] >= 25),
            'n_ca_pct_lt10': sum(1 for r in rows if r['ca_pct'] < 10),
            'journals': sorted(rows, key=lambda r: -r['n'])}


for y in (2024, 2025):
    r = q5(y)
    if r:
        R.setdefault(str(y), {})['Q5_ca_journals_as_businesses'] = r
        a = api[f'Q5_{y}_all_works_in_CA_sources']['count']
        VAL.append((f'Q5 {y} all works in CA sources', sum(1 for _ in open(D(f'data/ca_sources_{y}.jsonl'))), a))


# ---------------------------------------------------------------- Q6 CSP and Q7 Erudit
def domain_profile(path, ca_only=False):
    W = [json.loads(l) for l in open(path)]
    if ca_only:
        W = [w for w in W if 'CA' in w['countries']]
    dom = collections.Counter(w['domain'] for w in W)
    per = collections.defaultdict(collections.Counter)
    names = {}
    for w in W:
        per[w['src']][FIELD[w['domain']]] += 1
        names[w['src']] = w['src_name']
    journals = []
    for s, c in per.items():
        tot = sum(c.values())
        maj = max(c, key=c.get)
        journals.append({'src': s, 'name': names[s], 'n': tot, 'by_field': dict(c), 'majority_field': maj,
                         'health_pct': pct(c.get('Health', 0), tot)})
    return {'n': len(W), 'by_domain': {k or 'null': v for k, v in dom.items()},
            'by_field': dict(by_field(W)), 'by_field_pct': {f: pct(by_field(W)[f], len(W)) for f in FIELDS},
            'oa_status': dict(collections.Counter(w['oa_status'] for w in W)),
            'journals': sorted(journals, key=lambda j: -j['n'])}


for y in (2024, 2025):
    p = D(f'data/csp_{y}.jsonl')
    if os.path.exists(p):
        R[f'Q6_csp_{y}'] = {'all': domain_profile(p), 'canadian_authored': domain_profile(p, ca_only=True)}
        R[f'Q6_csp_{y}']['health_majority_journals'] = [j for j in R[f'Q6_csp_{y}']['all']['journals'] if j['majority_field'] == 'Health']
        VAL.append((f'Q6 CSP {y} all', R[f'Q6_csp_{y}']['all']['n'], api[f'Q6_csp_{y}_all']['count']))
        for k, _, c in api[f'Q6_csp_{y}_by_domain']['groups']:
            VAL.append((f'Q6 CSP {y} domain {k}', R[f'Q6_csp_{y}']['all']['by_domain'].get(k, 0), c))
if os.path.exists(D('data/erudit_2024.jsonl')):
    R['Q7_erudit_2024'] = {'all': domain_profile(D('data/erudit_2024.jsonl')),
                           'canadian_authored': domain_profile(D('data/erudit_2024.jsonl'), ca_only=True)}
    for k, _, c in api['Q7_erudit_2024_CA_by_domain']['groups']:
        VAL.append((f'Q7 Erudit 2024 CA domain {k}', R['Q7_erudit_2024']['canadian_authored']['by_domain'].get(k, 0), c))

R['_validation'] = [{'check': a, 'local': b, 'api': c, 'match': b == c} for a, b, c in VAL]
json.dump(R, open(D('results.json'), 'w'), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- tables.md (rounded)
L = []
f0 = lambda x: f'{x:,.0f}' if x is not None else '–'
p1 = lambda x: f'{x:.1f}%' if x is not None else '–'
L.append('# Canadian journal publishing by field: OpenAlex tables\n')
L.append('## Validation: paged records vs API count/group_by\n')
L.append('| check | local | API | match |\n|---|---|---|---|')
for v in R['_validation']:
    L.append(f"| {v['check']} | {f0(v['local'])} | {f0(v['api'])} | {'yes' if v['match'] else 'NO'} |")
for y in YEARS:
    Y = R[str(y)]
    L.append(f'\n## {y}\n\n### Q1 Canadian-authored articles and reviews by field\n')
    L.append('| field | works | share |\n|---|---|---|')
    for f in FIELDS + ['Total']:
        L.append(f"| {f} | {f0(Y['Q1_counts']['counts'].get(f, 0))} | {p1(Y['Q1_counts']['share_pct'].get(f, 100.0))} |")
    c = Y['corresponding']
    L.append(f"\nCorresponding author: {f0(c['canadian_corresponding'])} works have a Canadian corresponding author "
             f"({f0(c['canadian_corresponding_only'])} only Canadian, {f0(c['canadian_corresponding_shared_with_other_country'])} shared with another country); "
             f"{f0(c['foreign_corresponding_only'])} have only non-Canadian corresponding authors; {f0(c['no_corresponding_info'])} have no corresponding-author information.\n")
    L.append('| field | works | Canadian corresponding | % of all | % of works with corresponding info |\n|---|---|---|---|---|')
    for f in FIELDS + ['Total']:
        b = c['by_field'][f]
        L.append(f"| {f} | {f0(b['works'])} | {f0(b['cc'])} | {p1(b['cc_pct_of_all'])} | {p1(b['cc_pct_of_known'])} |")
    for lab, key in (('all Canadian-authored', 'Q2_oa_status_all'), ('Canadian corresponding author', 'Q2_oa_status_cc')):
        L.append(f'\n### Q2 OA status by field, {lab} (% of field)\n')
        L.append('| field | n | diamond | (in DOAJ) | gold | hybrid | green | bronze | closed |\n|---|---|---|---|---|---|---|---|---|')
        for f in FIELDS + ['Total']:
            t = Y[key][f]
            L.append(f"| {f} | {f0(t['n'])} | {p1(t['pct']['diamond'])} | {f0(t['diamond_doaj'])} | {p1(t['pct']['gold'])} | {p1(t['pct']['hybrid'])} | "
                     f"{p1(t['pct']['green'])} | {p1(t['pct']['bronze'])} | {p1(t['pct']['closed'])} |")
    for lab, key in (('Canadian corresponding author', 'Q3_apc_cc'), ('any Canadian author (upper bound, counts shared papers in full)', 'Q3_apc_any_canadian_author')):
        L.append(f'\n### Q3 APC list value, {lab}, CAD at {FX}\n')
        L.append('| field | gold n | hybrid n | gold no list price | hybrid no list price | APC list gold CAD | APC list hybrid CAD | APC list total CAD | total USD | apc_paid total USD | to CA-based journals CAD |\n|---|---|---|---|---|---|---|---|---|---|---|')
        for f in FIELDS + ['Total']:
            t = Y[key][f]
            L.append(f"| {f} | {f0(t['gold_n'])} | {f0(t['hybrid_n'])} | {f0(t['gold_missing_apc_list'])} | {f0(t['hybrid_missing_apc_list'])} | "
                     f"${t['apc_list_cad_gold']/1e6:.1f}M | ${t['apc_list_cad_hybrid']/1e6:.1f}M | ${t['apc_list_cad_total']/1e6:.1f}M | "
                     f"US${t['apc_list_usd_total']/1e6:.1f}M | US${t['apc_paid_usd_total']/1e6:.1f}M | ${t['apc_list_usd_in_ca_sources']*FX/1e6:.2f}M |")
    q4 = Y['Q4_canadian_venues']
    L.append('\n### Q4 Canadian-authored works in Canadian-based venues (source country_code CA)\n')
    L.append('| field | in CA sources | % of field | in CA journals | % of field | Canadian-corresponding in CA journals | % of field CC |\n|---|---|---|---|---|---|---|')
    for f in FIELDS + ['Total']:
        L.append(f"| {f} | {f0(q4['in_ca_sources'].get(f, 0))} | {p1(q4['share_of_field_pct_sources'][f])} | {f0(q4['in_ca_journals'].get(f, 0))} | "
                 f"{p1(q4['share_of_field_pct_journals'][f])} | {f0(q4['cc_in_ca_journals'].get(f, 0))} | {p1(q4['cc_share_of_field_pct_journals'][f])} |")
    L.append('\nWho publishes/hosts those works (CA journals only; % of field row)\n')
    L.append('| group | ' + ' | '.join(FIELDS[:3] + ['Total']) + ' |\n|---|---|---|---|---|')
    for g in GROUPS:
        L.append(f'| {g} | ' + ' | '.join(f"{f0(q4['groups'][f]['counts'][g])} ({p1(q4['groups'][f]['pct'][g])})" for f in FIELDS[:3] + ['Total']) + ' |')
    L.append('| (rest on OJS) | ' + ' | '.join(f0(q4['groups'][f]['rest_on_ojs_n']) for f in FIELDS[:3] + ['Total']) + ' |')
    L.append(f"\nJ Psychiatry Neurosci works counted under CSP: {q4['jpn_works_counted_as_csp']} {q4['jpn_works_by_field']}. "
             f"Érudit-DOI Canadian-authored works: {q4['erudit_doi_ca_authored_total']}, of which in CA-country sources {q4['erudit_doi_ca_authored_in_ca_sources']}.")
    for f in FIELDS[:3]:
        L.append(f'\nTop 20 hosts, {f}, {y}\n\n| host | works | % | group |\n|---|---|---|---|')
        for r in q4['top20'][f]:
            L.append(f"| {r['host']} | {f0(r['works'])} | {p1(r['pct'])} | {r['group']} |")
for y in (2024, 2025):
    r = R.get(str(y), {}).get('Q5_ca_journals_as_businesses')
    if not r:
        continue
    for lab, key in (('all active CA-country journals (>=10 articles/reviews)', 'xtab_all_active'),
                     ('Canadian-oriented: >=25% of works Canadian-authored', 'xtab_canadian_oriented_ge25pct')):
        L.append(f'\n### Q5 {y}: {lab} — journals (works)\n')
        L.append('| category | SSH | STEM | Health | Total |\n|---|---|---|---|---|')
        for c in r['categories'] + ['ALL']:
            cells = []
            for f in ['SSH', 'STEM', 'Health', 'Total']:
                t = r[key][f]
                if c == 'ALL':
                    cells.append(f"{t['journals']} ({f0(t['works'])})")
                else:
                    cells.append(f"{t['by_category_journals'][c]} ({f0(t['by_category_works'][c])})")
            L.append(f'| {c} | ' + ' | '.join(cells) + ' |')
        L.append('| on OJS | ' + ' | '.join(str(r[key][f]['on_ojs']) for f in ['SSH', 'STEM', 'Health', 'Total']) + ' |')
for y in (2024, 2025):
    q = R.get(f'Q6_csp_{y}')
    if not q:
        continue
    L.append(f'\n### Q6 CSP {y} articles and reviews by domain\n')
    L.append('| domain | all | Canadian-authored |\n|---|---|---|')
    for d in ('1', '3', '4', '2', 'null'):
        L.append(f"| {d} | {f0(q['all']['by_domain'].get(d, 0))} | {f0(q['canadian_authored']['by_domain'].get(d, 0))} |")
    L.append(f"\nCSP journals with majority Health Sciences works, {y}: " + '; '.join(
        f"{j['name']} ({j['n']}, {p1(j['health_pct'])} health)" for j in q['health_majority_journals']))
if 'Q7_erudit_2024' in R:
    q = R['Q7_erudit_2024']
    L.append('\n### Q7 Érudit (DOI 10.7202) 2024 articles and reviews by domain\n')
    L.append('| domain | all | Canadian-authored |\n|---|---|---|')
    for d in ('2', '4', '3', '1', 'null'):
        L.append(f"| {d} | {f0(q['all']['by_domain'].get(d, 0))} | {f0(q['canadian_authored']['by_domain'].get(d, 0))} |")
open(D('tables.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
