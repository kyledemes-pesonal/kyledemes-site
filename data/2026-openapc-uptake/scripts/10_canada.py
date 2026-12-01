"""Canadian records in OpenAPC: agreement rows (CRKN), fee-paid rows, and York University's 2018 submission, which sits in
OpenAPC's repository (data/yorku) but not in the fee file. Writes results/canada.json."""
import collections, json
from common import clean_doi, read_csv, result

inst = {r['institution']: r for r in read_csv('institutions.csv')}
ca = lambda r: inst[r['institution']]['country'] == 'CAN'
ta = [r for r in read_csv('ta.csv') if ca(r)]
fee = [r for r in read_csv('apc_de.csv') if ca(r)]
york = read_csv('york-university.csv')
fee_dois = {clean_doi(r['doi']) for r in read_csv('apc_de.csv')}
york_dois = {clean_doi(r['doi']) for r in york} - {''}
out = {'agreement_rows': len(ta), 'agreement_rows_with_cost': sum(r['euro'] not in ('', 'NA') for r in ta),
       'agreement_rows_by_agreement': collections.Counter(r['agreement'] for r in ta).most_common(),
       'agreement_institutions': len({r['institution'] for r in ta}), 'agreement_years': sorted({int(r['period']) for r in ta}),
       'agreement_rows_filed_under_crkn': sum(r['institution'] == 'Canadian Research Knowledge Network' for r in ta),
       'fee_rows': len(fee), 'fee_institutions': sorted({r['institution'] for r in fee}), 'fee_years': [min(int(r['period']) for r in fee), max(int(r['period']) for r in fee)],
       'york_rows': len(york), 'york_distinct_dois': len(york_dois), 'york_years': [min(int(r['period']) for r in york), max(int(r['period']) for r in york)],
       'york_dois_in_fee_file': len(york_dois & fee_dois)}
json.dump(out, open(result('canada.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
