"""Caveat check: how much would the share of APC money going to Canadian-based journals rise if Canadian society or
Canadian-edited journals that OpenAlex lists under another country (or none) were counted as Canadian-based?
The 33 journals below were picked by hand from sources with "Canad" in their name and no CA country code, each
checked on the journal's own site (e.g. Canadian Journal of Anesthesia, Springer, listed as US; Canadian Journal of
Political Science, Cambridge, listed as UK). Same population and prices as analyze.py Q3.
Output: society_journals_check.json   Run: python3 society_journals_check.py   (no API calls)"""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):  # analyze prints its tables on import
    from analyze import FX, FIELD, is_cc, CA_SRC, load_works, BACKFILE
HERE = os.path.dirname(os.path.abspath(__file__))
LISTED_ELSEWHERE = {
    'S99068972', 'S4210186964', 'S2754793730', 'S2764509245', 'S4210230908', 'S71588376', 'S195680251', 'S4210190764',
    'S4210180369', 'S4210205933', 'S197406704', 'S4210229212', 'S163089634', 'S131268793', 'S86954274', 'S4387288063',
    'S179966576', 'S181082468', 'S171358856', 'S4387290929', 'S2764429536', 'S4387290928', 'S4210235029', 'S201291533',
    'S981835755', 'S4387290926', 'S4387290567', 'S41191225', 'S4389157740', 'S4210229088', 'S2764647375', 'S39440278',
    'S7407063483'}
ws = [w for w in load_works(2024) if w['src'] not in BACKFILE and is_cc(w) and w['oa_status'] in ('gold', 'hybrid')
      and w['apc_list_usd']]
out = {'journals_added': len(LISTED_ELSEWHERE), 'names': {}, 'by_field': {}}
for w in ws:
    if w['src'] in LISTED_ELSEWHERE:
        out['names'][w['src']] = w['src_name']
for f in ['SSH', 'STEM', 'Health', 'All']:
    sub = [w for w in ws if f == 'All' or FIELD[w['domain']] == f]
    t = sum(w['apc_list_usd'] for w in sub) * FX
    ca = sum(w['apc_list_usd'] for w in sub if w['src'] in CA_SRC) * FX
    add = sum(w['apc_list_usd'] for w in sub if w['src'] in LISTED_ELSEWHERE and w['src'] not in CA_SRC) * FX
    out['by_field'][f] = {'total_cad': round(t), 'ca_based_cad': round(ca), 'ca_based_pct': round(100 * ca / t, 2),
                          'listed_elsewhere_cad': round(add), 'with_them_pct': round(100 * (ca + add) / t, 2)}
json.dump(out, open(os.path.join(HERE, 'society_journals_check.json'), 'w'), indent=1, ensure_ascii=False)
for f, v in out['by_field'].items():
    print(f, v)
