"""One row per OpenAPC fee-paid article with its OpenAlex record: list price in euros (from its own currency at the ECB average
rate for the year paid), whether that list price is for the article's own publication year, and fee paid / list price.
Writes cache/joined.csv (article-level, not published)."""
import json
from common import cache, clean_doi, ecb_rates, read_csv, to_eur, write_csv

fx = ecb_rates()
inst = {r['institution']: r for r in read_csv('institutions.csv')}
oa, how = {}, {}
for l in open(cache('openalex_match.jsonl')):
    w = json.loads(l)
    if 'id' in w and w['doi']:
        oa.setdefault(w['doi'], w); how.setdefault(w['doi'], 'same_doi')
for l in open(cache('openalex_merged.jsonl')):
    m = json.loads(l)
    if m.get('accepted') and m['asked'] not in oa:
        oa[m['asked']] = m['work']; how[m['asked']] = 'merged'
src = {}
for l in open(cache('sources_apc.jsonl')):
    s = json.loads(l); src[s['id'].rsplit('/', 1)[-1]] = s
rows = []
for r in read_csv('apc_de.csv'):
    d = clean_doi(r['doi']); w = oa.get(d); y = int(r['period'])
    o = {'institution': r['institution'], 'country': inst[r['institution']]['country'], 'period': y, 'euro': r['euro'], 'doi': d,
         'is_hybrid': r['is_hybrid'], 'publisher_openapc': r['publisher'], 'journal': r['journal_full_title'],
         'match': how.get(d, ''), 'openalex_id': '', 'year': '', 'type': '', 'oa_status': '', 'publisher_openalex': '', 'source_id': '',
         'list_value': '', 'list_currency': '', 'list_usd': '', 'list_eur': '', 'list_for_pub_year': '', 'journal_has_year_prices': '',
         'journal_fee_on_record': '', 'paid_value': '', 'paid_currency': '', 'ratio': ''}
    if w:
        al = w.get('apc_list') or {}; ap = w.get('apc_paid') or {}; s = src.get(w.get('source_id') or '', {})
        series = {int(x['year']) for x in (s.get('apc_usd_by_year') or [])}
        le = to_eur(al.get('value'), al.get('currency'), al.get('value_usd'), y, fx)
        o.update({'openalex_id': w['id'], 'year': w['year'], 'type': w['type'], 'oa_status': w['oa_status'],
                  'publisher_openalex': w.get('publisher') or '', 'source_id': w.get('source_id') or '',
                  'list_value': al.get('value', ''), 'list_currency': al.get('currency', ''), 'list_usd': al.get('value_usd', ''),
                  'list_eur': round(le, 2) if le else '', 'list_for_pub_year': int(bool(w['year'] in series)) if al else '',
                  'journal_has_year_prices': int(bool(series)), 'journal_fee_on_record': '' if s.get('apc_usd') is None else s['apc_usd'],
                  'paid_value': ap.get('value', ''), 'paid_currency': ap.get('currency', ''),
                  'ratio': round(float(r['euro']) / le, 4) if le and float(r['euro']) > 0 else ''})
    rows.append(o)
write_csv(cache('joined.csv'), rows)
print('rows', len(rows), 'matched', sum(1 for r in rows if r['match']), 'merged', sum(1 for r in rows if r['match'] == 'merged'))
