"""Keyword definition of mining research: title or abstract contains a mining-specific phrase.
Phrases drawn from the keywords most over-represented in the 26 mining journals and 14 mining topics (k1_keyword_mining.py,
results/keyword_lift.json), grouped by stage of the mining value chain. OpenAlex search stems words, so bare words that
stem to common roots ("tailings" -> "tail", "mining" -> "mine", "miners") are only used inside phrases."""
SEGMENTS = {
 'exploration': ['mineral exploration','ore deposit','ore deposits','ore genesis','ore-forming','orebody','ore body',
   'porphyry copper','porphyry Cu','porphyry deposit','epithermal','orogenic gold','volcanogenic massive sulfide',
   'massive sulphide','skarn deposit','Mississippi Valley-type','iron oxide-copper-gold','magmatic sulfide deposit',
   'mineral prospectivity','prospectivity mapping','geochemical exploration','stream sediment geochemistry',
   'gold deposit','copper deposit','lead-zinc deposit','uranium deposit','rare earth deposit','lithium deposit',
   'mineral deposit','mineral deposits','gold mineralization','copper mineralization','exploration targeting','metallogenic','metallogeny','ore field','ore district',
   'mining district','ore grade','cut-off grade','chalcopyrite','sphalerite','galena','molybdenite','arsenopyrite','pentlandite',
   'bastnaesite','cassiterite','scheelite','wolframite','iron ore','copper ore','gold ore','ores'],
 'mine_engineering': ['open pit mine','open-pit mine','open pit mining','open-pit mining','underground mine','underground mines',
   'underground mining','mine planning','mine design','production scheduling of open','longwall','room and pillar',
   'block caving','sublevel caving','stope','stoping','rockburst','rock burst','mining-induced','mine roadway','coal roadway',
   'roadway support','mine backfill','cemented paste backfill','pillar stability','mine ventilation','mine haulage',
   'haul truck','mining equipment','mine automation','autonomous haulage','mine subsidence','mining subsidence',
   'coal seam','coal mine','coal mines','coal mining','deep mine','deep mines','deep metal mines','mine blasting','surface mining',
   'goaf','gob-side','hydraulic support','caving mining','drawpoint','run-of-mine'],
 'processing': ['mineral processing','froth flotation','mineral flotation','flotation collector','flotation collectors',
   'flotation reagent','flotation reagents','flotation recovery','flotation kinetics','flotation separation',
   'flotation depressant','reverse flotation','selective flotation','column flotation','coal flotation','flotation of',
   'comminution circuit','ore comminution','comminution energy','grinding circuit','SAG mill','high pressure grinding rolls','mineral liberation',
   'ore beneficiation','beneficiation','gravity separation','ore sorting','iron ore concentrate','coal preparation','flotation',
   'xanthate','geometallurgy','geometallurgical'],
 'extraction': ['hydrometallurgy','hydrometallurgical','heap leaching','heap leach','dump leaching','bioleaching','biomining',
   'biooxidation','cyanide leaching','cyanidation','gold leaching','copper leaching','chalcopyrite leaching',
   'leaching of chalcopyrite','gold extraction','gold recovery','copper recovery','nickel laterite','laterite ore',
   'ore leaching','refractory gold','extractive metallurgy','concentrate leaching','pressure oxidation'],
 'waste_water_closure': ['mine tailings','tailings dam','tailings dams','tailings storage','tailings management',
   'tailings pond','tailings ponds','tailings facility','tailings disposal','tailings reprocessing','gold tailings',
   'copper tailings','iron ore tailings','acid mine drainage','acid rock drainage','mine drainage','mine water',
   'tailings','mine waste','mining waste','waste rock','mine closure','mine reclamation','mine rehabilitation','mined land',
   'post-mining','mining-affected','mine-impacted','abandoned mine','abandoned mines','mining area','mining areas',
   'mine site','mine sites','deep-sea mining','seabed mining'],
 'society_policy': ['mining industry','mining companies','mining company','mining sector','mining communities',
   'mining community','mining conflict','mining conflicts','artisanal mining','artisanal and small-scale mining',
   'small-scale mining','small-scale gold mining','illegal mining','galamsey','mining policy','mining law','mining regulation',
   'mining royalties','mining taxation','social licence to operate','social license to operate','extractive industries',
   'extractive industry','mining investment','mining project','mining projects','mining boom','mining towns','mining town',
   'critical minerals','critical raw materials','mineral supply chain','mining region','mining regions'],
 'health_safety': ['mine safety','mining safety','mining accident','mining accidents','mine accident','mine accidents',
   'coal and gas outburst','gas outburst',"coal workers' pneumoconiosis",'mine rescue','mine fire','mine fires',
   'mine workers','mineworkers','gold miners','coal miners','underground miners','mining workers'],
}
EXCLUDE = ['data mining','text mining','process mining','opinion mining','web mining','graph mining','pattern mining',
           'bitcoin','cryptocurrency','blockchain','proof-of-work','crypto mining','cryptocurrencies','rule mining','association rule',
           'itemset','genome mining','gene mining','literature mining','battery recycling','spent lithium','e-waste','electronic waste']
def q(phrases): return ' OR '.join(f'"{p}"' for p in phrases)
def seg_filter(name): return f'title_and_abstract.search:({q(SEGMENTS[name])}) NOT ({q(EXCLUDE)})'
ALL_PHRASES = [p for v in SEGMENTS.values() for p in v]
def kw_filter(phrases=None): return f'title_and_abstract.search:({q(phrases or ALL_PHRASES)}) NOT ({q(EXCLUDE)})'
# Journals that map to a value-chain segment (articles in other listed journals count as mining but get no segment).
JOURNAL_SEGMENT = {
 'exploration':['S4210182989','S30657385','S29724373','S27960984','S183209598'],
 'mine_engineering':['S129124101','S2764755457','S206834481','S72171858','S107246200'],
 'processing':['S181849944','S45356120','S115542642','S146233897'],
 'extraction':['S143946080'],
 'waste_water_closure':['S107251254','S48643595'],
 'society_policy':['S2765074323','S4210197456'],
}

from defs import JOURNALS
# ---- v3 (25 Nov): contextual phrases count only in the TITLE; specific phrases anywhere in title or abstract ----
WEAK = {'mining industry','mining companies','mining company','mining sector','mining area','mining areas','mining region',
 'mining regions','mining project','mining projects','mining town','mining towns','mining boom','mine site','mine sites',
 'mining district','mineral deposit','mineral deposits','ore field','ore district','mine water','post-mining','mining-affected',
 'mine-impacted','mining communities','mining community','critical minerals','critical raw materials','extractive industries',
 'extractive industry','mining investment','mining policy','mining law','mining regulation','iron ore','ores','galena',
 'cassiterite','tailings','beneficiation','flotation','coal seam','hydraulic support','surface mining','abandoned mine',
 'abandoned mines','mineral supply chain','mining conflict','mining conflicts','small-scale mining','metallogenic','metallogeny',
 'gold recovery','copper recovery','mining royalties','mining taxation','mining equipment','gold deposit','copper deposit',
 'waste rock','gold ore','copper ore','ore grade','mining method','coal mines','coal mine','mine workers','mining workers'}
EXTRA_TITLE = ['quarry','quarrying','jaw crusher','cone crusher','impact crusher']  # bare 'mining' dropped 25 Nov: 24 of 33 false hits
STRONG = [p for p in ALL_PHRASES if p not in WEAK]
TITLE_TERMS = sorted(WEAK) + EXTRA_TITLE
def kw_strong_filter(): return f'title_and_abstract.search:({q(STRONG)}) NOT ({q(EXCLUDE)})'
def kw_title_filter(): return f'title.search:({q(TITLE_TERMS)}) NOT ({q(EXCLUDE)})'
# journal set minus recycling and oil-and-gas papers, and without IJRMMS (mostly general rock mechanics)
J_EXCLUDE = EXCLUDE + ['oil and gas','petroleum','hydrocarbon','shale gas','printed circuit','lithium-ion batter','spent batter']
JOURNALS_V3 = {k:v for k,v in JOURNALS.items() if k!='S129124101'}
JOUR3_F = 'primary_location.source.id:' + '|'.join(JOURNALS_V3)
def jexcl_filter(): return f'title_and_abstract.search:({q(J_EXCLUDE)})'
# D = S OR T OR (J3 AND NOT jexcl). Counts by inclusion-exclusion over S, T, J3' (see s8 helpers).

# ---- v3b: drop phrases that the search engine treats as duplicates (hyphen = space; plurals stem together) ----
def _key(p):
    k=p.lower().replace('-',' ').replace("'",'')
    return ' '.join(w[:-1] if w.endswith('s') and len(w)>4 and not w.endswith('ss') else w for w in k.split())
def dedupe(ps):
    seen=set(); out=[]
    for p in ps:
        k=_key(p)
        if k not in seen: seen.add(k); out.append(p)
    return out
STRONG = dedupe(STRONG); TITLE_TERMS = dedupe(TITLE_TERMS)
# 3 Dec 2026: the API began stemming single words inside quotes ("stoping" = "stop"); the .exact variant keeps the
# 24-25 Nov behaviour (quoted words and phrases matched as written), so all keyword filters use it.
def kw_strong_filter(): return f'title_and_abstract.search.exact:({q(STRONG)}) NOT ({q(EXCLUDE)})'
def kw_title_filter(): return f'title.search.exact:({q(TITLE_TERMS)}) NOT ({q(EXCLUDE)})'
