"""Download every grant DOI in full: Crossref type=grant and DataCite Award (+ older 'grant'/'award' resourceType).
Writes raw/crossref_grants_full.jsonl.gz and raw/datacite_awards_full.jsonl.gz, one full API record per line.
Run: python3 fetch_grant_dois.py [crossref] [datacite]
"""
import gzip, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_get, RAW, MAILTO
os.makedirs(RAW, exist_ok=True)


def get(url, params, tries=8):
    for i in range(tries):
        try:
            r = http_get(url, params=params, timeout=180)
            if r.status_code == 200:
                return r.json()
            print("HTTP", r.status_code, r.text[:200], flush=True)
        except Exception as e:
            print("ERR", e, flush=True)
        time.sleep(5 * (i + 1))
    raise SystemExit(f"gave up on {url} {params}")


def fetch_crossref():
    out = os.path.join(RAW, "crossref_grants_full.jsonl.gz")
    n, cursor = 0, "*"
    with gzip.open(out + ".part", "wt") as fh:
        while True:
            d = get("https://api.crossref.org/types/grant/works",
                    {"rows": 1000, "cursor": cursor, **({"mailto": MAILTO} if MAILTO else {})})["message"]
            items = d.get("items") or []
            for it in items:
                fh.write(json.dumps(it) + "\n")
            n += len(items)
            print(f"crossref {n:,} / {d.get('total-results'):,}", flush=True)
            if not items or not d.get("next-cursor"):
                break
            cursor = d["next-cursor"]
    os.replace(out + ".part", out)
    return n


def fetch_datacite():
    out = os.path.join(RAW, "datacite_awards_full.jsonl.gz")
    seen, n = set(), 0
    with gzip.open(out + ".part", "wt") as fh:
        for q in ({"resource-type-id": "award"},
                  {"query": "types.resourceType:grant OR types.resourceType:Grant OR types.resourceType:award OR types.resourceType:Award"}):
            url = "https://api.datacite.org/dois"
            params = dict(q, **{"page[size]": 1000, "page[cursor]": 1, "disable-facets": "true",
                                "affiliation": "true", "publisher": "true"})
            while True:
                d = get(url, params)
                data = d.get("data") or []
                for rec in data:
                    doi = rec["attributes"]["doi"].lower()
                    if doi in seen:
                        continue
                    seen.add(doi)
                    fh.write(json.dumps(rec) + "\n")
                    n += 1
                print(f"datacite {list(q.values())[0][:30]} {n:,} (total {d['meta'].get('total')})", flush=True)
                nxt = (d.get("links") or {}).get("next")
                if not data or not nxt:
                    break
                url, params = nxt, None
    os.replace(out + ".part", out)
    return n


if __name__ == "__main__":
    which = sys.argv[1:] or ["datacite", "crossref"]
    if "datacite" in which:
        print("datacite done", fetch_datacite(), flush=True)
    if "crossref" in which:
        print("crossref done", fetch_crossref(), flush=True)
