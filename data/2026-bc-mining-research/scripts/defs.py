# Mining research = works whose PRIMARY OpenAlex topic is one of these (each work counted once).
CORE = {  # mining proper: exploration targeting, mine engineering, geomechanics, safety, processing, extraction, mine waste, mining and society
 'T12157':'Mineral exploration (Geochemistry and Geologic Mapping)',
 'T13065':'Mine planning (Mining Techniques and Economics)',
 'T13772':'Mine geomechanics (Geomechanics and Mining Engineering)',
 'T13941':'Mine subsidence (Geotechnical and Mining Engineering)',
 'T13619':'Mine seismicity (Geotechnical and Geomechanical Engineering)',
 'T14392':'Coal mine hazards (Geoscience and Mining Technology)',
 'T13857':'Mine equipment (Mining and Industrial Processes)',
 'T14091':'Mine safety (Industrial and Mining Safety)',
 'T12282':'Comminution (Mineral Processing and Grinding)',
 'T11401':'Flotation (Minerals Flotation and Separation Techniques)',
 'T11073':'Bioleaching and metal extraction (Metal Extraction and Bioleaching)',
 'T12865':'Tailings (Tailings Management and Properties)',
 'T11923':'Mine drainage (Mine drainage and remediation techniques)',
 'T11933':'Mining and society (Mining and Resource Management)',
}
BROAD_EXTRA = {  # adjacent fields that serve mining but also other industries
 'T13442':'Ore deposits (Geochemistry and Geochronology of Asian Mineral Deposits)',
 'T10161':'Rock Mechanics and Modeling',
 'T12482':'Tunneling and Rock Mechanics',
 'T14456':'Blasting Impact and Analysis',
 'T11091':'Hydrometallurgy and recycling (Extraction and Separation Processes)',
 'T11284':'Coal Properties and Utilization','T14428':'Coal and Coke Industries Research',
 'T12218':'Coal and Its By-products','T13584':'Coal Combustion and Slurry Processing','T13094':'Mining and Gasification Technologies',
}
def tf(ids): return 'primary_topic.id:' + '|'.join(ids)
CORE_F = tf(CORE)
BROAD_F = tf(list(CORE) + list(BROAD_EXTRA))
ART = 'type:article'
Y10 = 'publication_year:2016-2025'
Y5 = 'publication_year:2021-2025'
# Second definition: articles in specialist mining journals (any topic). Excludes broad venues (Resources Policy, MDPI Minerals, Powder Technology).
JOURNALS = {
 'S181849944':'Minerals Engineering','S143946080':'Hydrometallurgy','S45356120':'International Journal of Mineral Processing',
 'S4210203134':'Mining, Metallurgy & Exploration','S129124101':'International Journal of Rock Mechanics and Mining Sciences',
 'S4210182989':'Economic Geology','S30657385':'Mineralium Deposita','S29724373':'Ore Geology Reviews',
 'S48643595':'International Journal of Mining, Reclamation and Environment','S2765074323':'The Extractive Industries and Society',
 'S107251254':'Mine Water and the Environment','S4210219240':'CIM Journal','S2764755457':'International Journal of Mining Science and Technology',
 'S72171858':'Mining Technology','S146233897':'Mineral Processing and Extractive Metallurgy Review',
 'S110258470':'Journal of the Southern African Institute of Mining and Metallurgy','S27960984':'Geochemistry: Exploration, Environment, Analysis',
 'S183209598':'Journal of Geochemical Exploration','S4210197456':'Mineral Economics','S115542642':'Physicochemical Problems of Mineral Processing',
 'S4210180762':'Applied Earth Science','S206834481':'Journal of Mining Science','S2764831130':'Journal of Sustainable Mining',
 'S107246200':'International Journal of Mining and Mineral Engineering','S4210178371':'Journal of Mining Institute','S2764551302':'Gornyi Zhurnal',
}
JOUR_F = 'primary_location.source.id:' + '|'.join(JOURNALS)
