"""Definition D (v3): a specific mining phrase anywhere in title or abstract (S) OR a contextual mining term in the
title (T). OpenAlex ANDs filters across fields, so |S or T| = |S| + |T| - |S and T|. Journals are used only to check recall."""
from oa import count, group
from kwdefs import *
from defs import ART
S=kw_strong_filter(); T=kw_title_filter(); TC=kw_title_core()
def seg_S(s): return f'title_and_abstract.search:({q([p for p in SEGMENTS[s] if p not in WEAK])}) NOT ({q(EXCLUDE)})'
def seg_T(s):
    ts=[p for p in SEGMENTS[s] if p in WEAK]
    return f'title.search:({q(ts)}) NOT ({q(EXCLUDE)})' if ts else None
def core_of(b): return b.split(' NOT (')[0]   # drop the repeated exclusion clause inside an intersection
def ucount(a,b,extra):
    if b is None: return count(f'{a},{ART},{extra}')
    return count(f'{a},{ART},{extra}')+count(f'{b},{ART},{extra}')-count(f'{a},{b},{ART},{extra}')
def ugroup(a,b,extra,by):
    out={}
    terms=[(+1,a),(+1,b),(-1,f'{a},{b}')] if b else [(+1,a)]
    for sign,f in terms:
        for g in group(f'{f},{ART},{extra}',by): out[g['key']]=out.get(g['key'],0)+sign*g['count']
    return out
def dcount(extra): return ucount(S,T,extra)
def dgroup(extra,by): return ugroup(S,T,extra,by)
