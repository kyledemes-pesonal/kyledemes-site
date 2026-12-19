"""Rough options for agency support of Canadian Science Publishing (CSP), from public inputs only: OpenAlex counts for
the 22 journals CSP published throughout 2025, CSP's 2026 list prices (CAD, for Canadian authors) and its published
average cost of about $3,600 an article (blog.cdnsciencepub.com, December 2025).
Output: csp_options.json   Run: python3 csp_options.py"""
import os, sys, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get, url

HERE = os.path.dirname(os.path.abspath(__file__))
# The 22 journals CSP published throughout 2025 (OpenAlex source IDs). Left out: the Journal of Psychiatry and
# Neuroscience (acquired September 2025) and three open access journals launched in 2025.
CSP22 = ('S4210213787|S57183551|S9189650|S146329739|S4210197217|S115310785|S159551863|S182870142|S173941543|S82722058|'
         'S118554560|S4305354|S170991295|S105963835|S34720450|S79420083|S204002359|S173335977|S3690700|S54036783|'
         'S10380613|S4220651326')
BASE = f'primary_location.source.id:{CSP22},publication_year:2025,type:article|review|letter,is_paratext:false'
# Tri-agency funders: NSERC (+CANRIMT), SSHRC, CIHR (+units), Canada Research Chairs, CERC, CFREF, MRC Canada
TRI = {'F4320334593', 'F4320321487', 'F4320334617', 'F7697234222', 'F4320334506', 'F4320321563', 'F3340254956',
       'F8543264415', 'F4320320994', 'F4320321481', 'F4320326644', 'F4320324195'}
# Other federal science funders (departments and agencies whose open access policies cover their scientists' articles)
FED_FUNDERS = {'F4320334595', 'F4320334596', 'F4320334620', 'F4320325263', 'F4320319880', 'F4320315156', 'F4320338140',
               'F4320334392', 'F4320334601', 'F4320313408', 'F4320315159', 'F4320311580', 'F4320312568', 'F4320328251',
               'F4320334436', 'F6289146581', 'F4320334600', 'F4320332714', 'F4320334602', 'F4320323028', 'F4320321716',
               'F4320325254'}
GOC = 'I2802286613'  # Government of Canada: parent institution of federal science departments in OpenAlex
FED_INST = {'I4210159778', 'I2800026062', 'I125932930', 'I177235860', 'I1288894424', 'I1307613440', 'I4210110259',
            'I1319815248', 'I1334704838', 'I1317414158'}
NOT_FED = {'I2801862477'}  # 'Canada Research Chairs' parsed as an affiliation
# CSP 2026 APCs for Canadian authors (CAD), from cdnsciencepub.com/journal/<code>/publication-fees, read 9 Oct 2026
# (same table as analyze.py). The CJPS, CJAS, CJSS and TCSME page fees are not counted.
APC = {'Canadian Journal of Fisheries and Aquatic Sciences': 3950, 'Canadian Journal of Zoology': 3900,
       'Canadian Journal of Forest Research': 3750, 'Environmental Reviews': 3750, 'Canadian Journal of Civil Engineering': 3700,
       'Canadian Geotechnical Journal': 3700, 'Applied Physiology, Nutrition, and Metabolism': 3650, 'Biochemistry and Cell Biology': 3600,
       'Botany': 3500, 'Canadian Journal of Microbiology': 3500, 'Canadian Journal of Physiology and Pharmacology': 3500,
       'Canadian Journal of Chemistry': 3400, 'Canadian Journal of Earth Sciences': 3400, 'Canadian Journal of Physics': 3400,
       'Genome': 3400, 'Canadian Journal of Plant Science': 1350, 'Canadian Journal of Animal Science': 1350,
       'Canadian Journal of Soil Science': 1350, 'Transactions of the Canadian Society for Mechanical Engineering': 1350,
       'FACETS': 2650, 'Arctic Science': 2400, 'Drone Systems and Applications': 1600}
norm = lambda s: re.sub(r'[^a-z]', '', (s or '').lower())
APC_N = {norm(k): v for k, v in APC.items()}
COST = 3600   # CSP's published average cost an article, 2025
CAP = 52000   # SSHRC Aid to Scholarly Journals cap a journal a year
sid = lambda x: x.split('/')[-1]

rows, cursor = [], '*'
while cursor:
    d = get('works', filter=BASE, select='id,funders,authorships,open_access,primary_location', per_page=200, cursor=cursor)
    for w in d['results']:
        j = ((w['primary_location'] or {}).get('source') or {}).get('display_name')
        f = {sid(x['id']) for x in (w.get('funders') or [])}
        fed_auth = ca = False
        for a in w.get('authorships') or []:
            if 'CA' in (a.get('countries') or []):
                ca = True
            for i in a.get('institutions') or []:
                if i.get('country_code') == 'CA':
                    ca = True
                ii = sid(i['id']); lin = {sid(x) for x in i.get('lineage') or []}
                if ii in NOT_FED:
                    continue
                if ii in FED_INST or GOC in lin:
                    fed_auth = True
        rows.append(dict(j=j, oa=w['open_access']['oa_status'], tri=bool(f & TRI), fed=fed_auth or bool(f & FED_FUNDERS), ca=ca))
    cursor = d['meta'].get('next_cursor')
    if not d['results']:
        break

price = lambda r: APC_N.get(norm(r['j']), 0)
byj = collections.defaultdict(lambda: [0, 0])
for r in rows:
    byj[r['j']][0] += 1; byj[r['j']][1] += r['ca']
OA3 = ['FACETS', 'Arctic Science', 'Drone Systems and Applications']
mostly_ca = sorted(j for j, (n, c) in byj.items() if c / n > 0.5)
paid = [r for r in rows if (r['tri'] or r['fed']) and r['oa'] in ('gold', 'hybrid')]
res = dict(pulled_by='csp_options.py', check_url=url('works', filter=BASE), n=len(rows), n_journals=len(byj),
           cost_per_article=COST, tri=sum(r['tri'] for r in rows), covered=sum(r['tri'] or r['fed'] for r in rows),
           n_paid_tri=sum(r['tri'] for r in paid), paid_tri_cad=sum(price(r) for r in paid if r['tri']),
           covered_paid_list_apc_cad=sum(price(r) for r in paid),
           journals_without_apc=sorted({r['j'] for r in rows if not price(r)}),
           oa3={j: byj[j][0] for j in OA3}, oa3_n=sum(byj[j][0] for j in OA3), oa3_cost=COST * sum(byj[j][0] for j in OA3),
           mostly_ca_journals=mostly_ca, mostly_ca_n=sum(byj[j][0] for j in mostly_ca),
           mostly_ca_cost=COST * sum(byj[j][0] for j in mostly_ca), all_cost=COST * len(rows),
           sshrc_style_grant=len(byj) * CAP,
           by_journal={j: {'n': n, 'ca': c, 'ca_pct': round(100 * c / n, 1)} for j, (n, c) in sorted(byj.items(), key=lambda kv: -kv[1][0])})
json.dump(res, open(os.path.join(HERE, 'csp_options.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'by_journal'}, indent=1))
