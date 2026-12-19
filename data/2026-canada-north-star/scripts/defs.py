# Definitions for the North Star x research analysis (OpenAlex API, pulled 18 Dec 2026)
ART = 'type:article'
EU27 = 'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split()
ASEAN = 'BN KH ID LA MY MM PH SG TH VN'.split()
GULF = 'AE SA QA KW BH OM'.split()
AFRICA = ('DZ AO BJ BW BF BI CV CM CF TD KM CD CG CI DJ EG GQ ER SZ ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU MA '
          'MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG TN UG ZM ZW').split()
LATAM = ('MX GT BZ SV HN NI CR PA CU DO HT JM TT BS BB LC VC GD AG DM KN AR BO BR CL CO EC GY PY PE SR UY VE').split()
INDOPAC_ALLIES = 'JP KR AU NZ'.split()
NORDIC = 'DK FI IS NO SE GL FO AX'.split()
BALTIC = 'EE LV LT'.split()
REGIONS = [
    ('US', 'United States', ['US']),
    ('EU27', 'European Union (27)', EU27),
    ('GB', 'United Kingdom', ['GB']),
    ('CN', 'China (mainland)', ['CN']),
    ('IN', 'India', ['IN']),
    ('JKAN', 'Japan, Korea, Australia, NZ', INDOPAC_ALLIES),
    ('ASEAN', 'ASEAN', ASEAN),
    ('GULF', 'Gulf states', GULF),
    ('AFRICA', 'Africa', AFRICA),
    ('LATAM', 'Latin America & Caribbean', LATAM),
]
# The policy's eight strategic capabilities, with "emerging technologies" split into its named parts.
AREAS = [
    ('all', 'All articles', None),
    ('ai', 'AI (incl. computer vision)', 'primary_topic.subfield.id:1702|1707'),
    ('quantum', 'Quantum', 'primary_topic.id:T10020|T10682|T11414'),
    ('semis', 'Semiconductors', 'primary_topic.id:T11853|T10472|T10099|T10361|T11637|T10022'),
    ('telecom', 'Telecom & networks', 'primary_topic.subfield.id:1705'),
    ('space', 'Space & satellite navigation', 'primary_topic.id:T12042|T11701|T11082|T12449|T14214|T10655'),
    ('minerals', 'Critical minerals (mining, processing, geochemistry)', 'primary_topic.id:T11091|T11401|T12282|T11933|T13065|T13772|T12157|T11740'),
    ('batteries', 'Batteries', 'primary_topic.id:T10018|T10281|T10663'),
    ('defence', 'Defence & security studies', 'primary_topic.id:T14086|T12825|T13369|T13120|T14423|T12888'),
    ('energy', 'Energy (conventional, nuclear, renewable)', 'primary_topic.subfield.id:2102|2103|2104|2105'),
    ('transport', 'Transportation', 'primary_topic.subfield.id:3313|2203'),
    ('pharma', 'Pharmacology & pharmaceutics', 'primary_topic.field.id:30'),
    ('biotech', 'Biotechnology', 'primary_topic.subfield.id:1305'),
    ('food', 'Food security & agri-food', 'primary_topic.subfield.id:1102|1106'),
    ('fintech', 'Payments & fintech', 'primary_topic.id:T11995|T10270'),
]
