"""One combined definition of mining research, U = S or T or P or J:
  S  specific mining phrase anywhere in title or abstract   (kwdefs.STRONG, 169 phrases)
  T  contextual mining term in the title                     (kwdefs.TITLE_TERMS, 64 terms)
  P  primary OpenAlex topic is one of 14 mining topics       (defs.CORE)
  J  published in one of 25 specialist mining journals       (kwdefs.JOURNALS_V3)
OpenAlex can OR values within one filter but not across filters, so |U| is computed exactly by inclusion-exclusion
over the 15 intersections of S, T, P, J (each intersection is one API call)."""
from itertools import combinations
from oa import count, group
from defs import ART, CORE_F
from kwdefs import kw_strong_filter, kw_title_filter, JOUR3_F
SETS = {'S':kw_strong_filter(), 'T':kw_title_filter(), 'P':CORE_F, 'J':JOUR3_F}
TERMS = [(1 if len(c)%2 else -1, c) for k in range(1,5) for c in combinations('STPJ',k)]
def _f(c, extra): return ','.join([SETS[x] for x in c]+[ART]+([extra] if extra else []))
def ucount(extra=''):
    return sum(sign*count(_f(c,extra)) for sign,c in TERMS)
def ugroup(extra, by):
    out={}
    for sign,c in TERMS:
        for g in group(_f(c,extra),by): out[g['key']]=out.get(g['key'],0)+sign*g['count']
    return out
def parts(extra=''):
    """sizes of each component alone and of the union: S, T, P, J, keyword part (S or T), U."""
    n={x:count(_f(x,extra)) for x in 'STPJ'}
    k=n['S']+n['T']-count(_f('ST',extra))
    return {**n,'K':k,'U':ucount(extra)}
