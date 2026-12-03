"""Where do Canadians publish? Publisher P's share of Canadian papers divided by P's share of US-coauthored papers
(US as the no-national-deal comparison), before vs after the deal start, against the same ratio for the pooled control
publishers. Two Canadian measures: Canadian-led papers (any Canadian corresponding institution, from the download) and
Canadian-coauthored papers (any author, from publisher counts). Ratios in logs; reported as % change.
-> results/did_where.json"""
import json, math, os, collections
from first_look import PUBS
from defs import DEALS, CONTROLS, LAST, publisher_count
from load import DATA
lab2id = {v: k for k, v in PUBS.items()}
pc = json.load(open(os.path.join(DATA, 'publisher_counts.json')))
ic = json.load(open(os.path.join(DATA, 'imprint_counts.json')))
led = collections.Counter(); ledtot = collections.Counter()
for pub, src, y, corr, intl, hj, m, v in json.load(open(os.path.join(DATA, 'agg_journal.json'))):
    if m == 'n' and corr in ('ca', 'mix'):
        led[(pub, y)] += v; ledtot[y] += v
def us(pubs, y):
    return sum(publisher_count(pc, ic, 'auth_us', y, lab2id[p]) for p in pubs) / pc['auth_us'][str(y)]['_total']
def ca_any(pubs, y):
    return sum(publisher_count(pc, ic, 'auth_ca', y, lab2id[p]) for p in pubs) / pc['auth_ca'][str(y)]['_total']
def ca_led(pubs, y):
    return sum(led[(p, y)] for p in pubs) / ledtot[y]
def logratio(f, pubs, yrs):
    return sum(math.log(f(pubs, y) / us(pubs, y)) for y in yrs) / len(yrs)
res = {}
for pub, s in DEALS.items():
    pre = range(s - 3, s); post = range(s, min(s + 3, LAST + 1))
    r = {}
    for name, f in (('led', ca_led), ('any', ca_any)):
        d = logratio(f, [pub], post) - logratio(f, [pub], pre)
        c = logratio(f, CONTROLS, post) - logratio(f, CONTROLS, pre)
        r[name] = {'deal_pct': round(100 * (math.exp(d) - 1), 1), 'control_pct': round(100 * (math.exp(c) - 1), 1),
                   'did_pct': round(100 * (math.exp(d - c) - 1), 1)}
    r['canadian_led_pre_per_year'] = round(sum(led[(pub, y)] for y in pre) / 3)
    res[pub] = r
    print(f"{pub:13s} led: deal {r['led']['deal_pct']:+6.1f}% control {r['led']['control_pct']:+6.1f}% DiD {r['led']['did_pct']:+6.1f}%   "
          f"any: deal {r['any']['deal_pct']:+6.1f}% control {r['any']['control_pct']:+6.1f}% DiD {r['any']['did_pct']:+6.1f}%   led/yr {r['canadian_led_pre_per_year']}")
# placebo: starts 3 years early
print('placebo (3 years early)')
for pub, s0 in DEALS.items():
    s = s0 - 3; pre = range(s - 3, s); post = range(s, s0)
    d = logratio(ca_led, [pub], post) - logratio(ca_led, [pub], pre)
    c = logratio(ca_led, CONTROLS, post) - logratio(ca_led, CONTROLS, pre)
    res[pub]['placebo_led_did_pct'] = round(100 * (math.exp(d - c) - 1), 1)
    print(f"  {pub:13s} DiD {100*(math.exp(d-c)-1):+6.1f}%")
json.dump(res, open(os.path.join(DATA, 'did_where.json'), 'w'), indent=1)
