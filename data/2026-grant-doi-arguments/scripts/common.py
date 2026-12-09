"""Shared settings and helpers (standard library only).
Focus funders: grant-DOI prefix, date of the first grant DOI (Crossref/DataCite created date, from the 4 Dec 2026
downloads), OpenAlex funder ids, Crossref funder-registry ids."""
import os, json, time, urllib.request, urllib.parse, urllib.error
FUNDERS = {
 'wellcome': dict(name='Wellcome', prefix='10.35802', first_doi='2019-09-25', bulk='2020', oa=['F4320311904'], fr=['100010269','100004440']),
 'eu':       dict(name='European Commission (Horizon 2020 / Horizon Europe)', prefix='10.3030', first_doi='2022-12-12', bulk='2022-12',
                  oa=['F4320320300','F4320332999','F4320334322','F4320338335','F4320334678','F4320338453','F4320338337','F4320338438'],
                  fr=['501100000780','100010661','100018693','100010663','501100000781','100019180','100010665','100018694']),
 'doe':      dict(name='US Department of Energy (OSTI)', prefix='10.46936', first_doi='2021-06-29', bulk='2021',
                  oa=['F4320306084','F4320332359','F4320337480','F4320337509'], fr=['100000015','100006132','100006151','100006206']),
 'jst':      dict(name='Japan Science and Technology Agency', prefix='10.52926', first_doi='2022-02-03', bulk='2022', oa=['F4320334789'], fr=['501100002241']),
 'fct':      dict(name='FCT (Portugal)', prefix='10.54499', first_doi='2023-05-25', bulk='2023', oa=['F4320334779'], fr=['501100001871']),
 'fwf':      dict(name='Austrian Science Fund (FWF)', prefix='10.55776', first_doi='2023-11-20', bulk='2023-11', oa=['F4320321181'], fr=['501100002428']),
 'nwo':      dict(name='Dutch Research Council (NWO)', prefix='10.61686', first_doi='2024-08-22', bulk='2026', oa=['F4320321800'], fr=['501100003246']),
 'frq':      dict(name='Fonds de recherche du Québec', prefix='10.69777', first_doi='2024-06-19', bulk='2025', oa=['F4320331165'], fr=['501100020951','501100000156','100008240','501100003151']),
 'anr':      dict(name='Agence Nationale de la Recherche', prefix='10.67599', first_doi='2026-07-21', bulk='2026-07', oa=['F4320320883'], fr=['501100001665']),
 'hfsp':     dict(name='Human Frontier Science Program', prefix='10.52044', first_doi='2023-07-19', bulk='2026', oa=['F4320320338'], fr=['501100000854','100004412']),
 'aha':      dict(name='American Heart Association', prefix='10.58275', first_doi='2023-03-22', bulk='2023', oa=['F4320306230'], fr=['100000968']),
 'acs':      dict(name='American Cancer Society', prefix='10.53354', first_doi='2021-07-19', bulk='2026', oa=['F4320306095'], fr=['100000048']),
 'dff':      dict(name='Independent Research Fund Denmark', prefix='10.46540', first_doi='2025-12-15', bulk='2025-12', oa=['F4320322928'], fr=['501100004836']),
 'moore':    dict(name='Gordon and Betty Moore Foundation', prefix='10.37807', first_doi='2020-04-20', bulk='2020', oa=['F4320306202'], fr=['100000936']),
 'twcf':     dict(name='Templeton World Charity Foundation', prefix='10.54224', first_doi='2022-03-28', bulk='2022', oa=['F4320327239'], fr=['501100011730']),
 'jsmf':     dict(name='James S. McDonnell Foundation', prefix='10.37717', first_doi='2020-03-30', bulk='2021', oa=['F4320306183'], fr=['100000913']),
 'czi':      dict(name='Chan Zuckerberg Initiative', prefix='10.37921', first_doi='2023-06-02', bulk='2023', oa=['F4320315474'], fr=['100014989']),
 'wwtf':     dict(name='Vienna Science and Technology Fund (WWTF)', prefix='10.47379', first_doi='2023-02-10', bulk='2023', oa=['F4320321003'], fr=['501100001821']),
 'cfi':      dict(name='Canada Foundation for Innovation', prefix='10.82286', first_doi='2026-06-25', bulk='2026-06', oa=['F4320319952','F4320320995'], fr=['501100000196']),
}

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the data folder
RAW = os.environ.get('RAW') or os.path.join(HERE, 'raw')             # grant DOI downloads from fetch_grant_dois.py (not shipped)
KEY = os.environ.get('OPENALEX_API_KEY', '')                         # optional for most calls; needed for full text
MAILTO = os.environ.get('MAILTO', '')                                # optional contact for Crossref's polite pool
UA = 'grant-doi-arguments/1.0' + (f' (mailto:{MAILTO})' if MAILTO else '')

class Resp:
    def __init__(self, status_code, headers, body, url):
        self.status_code, self.headers, self.content, self.url = status_code, headers, body, url
    @property
    def text(self):
        ct = self.headers.get('Content-Type') or ''
        cs = ct.split('charset=')[-1].split(';')[0].strip() if 'charset=' in ct else 'utf-8'
        try: return self.content.decode(cs, errors='replace')
        except LookupError: return self.content.decode('utf-8', errors='replace')
    def json(self): return json.loads(self.content)
    @property
    def is_redirect(self): return self.status_code in (301, 302, 303, 307, 308) and 'Location' in self.headers

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
_opener = urllib.request.build_opener(_NoRedirect)

def http_get(url, params=None, headers=None, timeout=30, follow=True):
    """One GET. follow=False returns 3xx responses instead of following them."""
    if params: url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA, **(headers or {})})
    op = urllib.request.urlopen if follow else _opener.open
    try:
        with op(req, timeout=timeout) as r:
            return Resp(r.status, r.headers, r.read(), r.geturl())
    except urllib.error.HTTPError as e:
        return Resp(e.code, e.headers, e.read() if e.fp else b'', url)

def get(url, headers=None, tries=5, timeout=90):
    for i in range(tries):
        try:
            r = http_get(url, headers=headers, timeout=timeout)
            if r.status_code == 200: return r.content
            if r.status_code == 404: return None
        except Exception:
            pass
        time.sleep(2 * (i + 1))
    return None

def oa(path):
    b = get('https://api.openalex.org/' + path, headers={'Authorization': 'Bearer ' + KEY} if KEY else None)
    return json.loads(b) if b else None
