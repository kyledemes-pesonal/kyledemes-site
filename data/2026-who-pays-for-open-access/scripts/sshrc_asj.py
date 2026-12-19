"""SSHRC Aid to Scholarly Journals, 2025 competition (grants for 2026 to 2029): yearly total and the health-adjacent
journals. Input: sshrc_asj_2025_recipients.csv, one row per row of SSHRC's award-recipients table
(https://sshrc-crsh.canada.ca/en/competition-results/award-recipients/2025/aid-scholarly-journals.aspx).
The table has 178 rows; one journal (The Canadian Journal for the Scholarship of Teaching and Learning, University of
Windsor) appears twice with the same amount, so it is counted once: 177 journals. Yearly amounts are each grant's
total divided by three, as in the post (one grant is for one year; dividing it by three changes the total by $0.03M).
Output: sshrc_asj.json   Run: python3 sshrc_asj.py   (no API calls)"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'sshrc_asj_2025_recipients.csv'), encoding='utf-8')))
seen, uniq = set(), []
for r in rows:
    k = (r['journal'], r['institution'], r['amount_total'])
    if k not in seen:
        seen.add(k); uniq.append(r)
# Health-adjacent journals: titles in SSHRC's list whose scope is mainly health, medical education, nursing or aging
HEALTH = ['Canadian Medical Education Journal', 'Science of Nursing and Health Practices', 'Canadian Journal on Aging',
          'Canadian Journal of Community Mental Health', 'Health Reform Observer', 'Canadian Journal of Bioethics',
          'Anthropologie & Santé', 'Perspectives interdisciplinaires sur le travail et la santé (PISTES)',
          'Revue québécoise de psychologie']
health = [r for r in uniq if any(r['journal'].startswith(h) for h in HEALTH)]
assert len(health) == len(HEALTH), [r['journal'] for r in health]
total = sum(int(r['amount_total']) for r in uniq)
out = {'source': 'https://sshrc-crsh.canada.ca/en/competition-results/award-recipients/2025/aid-scholarly-journals.aspx',
       'rows_in_table': len(rows), 'journals': len(uniq), 'total_cad': total, 'per_year_cad': round(total / 3),
       'per_grant_years': {y: sum(1 for r in uniq if r['years'] == y) for y in sorted({r['years'] for r in uniq})},
       'health_adjacent': {'journals': [r['journal'] for r in health],
                           'total_cad': sum(int(r['amount_total']) for r in health),
                           'per_year_cad': round(sum(int(r['amount_total']) for r in health) / 3)}}
json.dump(out, open(os.path.join(HERE, 'sshrc_asj.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != 'health_adjacent'}, ensure_ascii=False))
print('health-adjacent:', len(health), out['health_adjacent']['total_cad'], out['health_adjacent']['per_year_cad'])
