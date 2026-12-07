"""Cross-cutting themes inside mining research (title or abstract), used to look for where BC leads and where it could."""
THEMES = {
 'critical_minerals': ['critical mineral','critical minerals','critical metal','critical metals','lithium','cobalt','nickel','rare earth','graphite','vanadium','tungsten','antimony','germanium','gallium','indium','battery metals','battery minerals'],
 'copper_porphyry': ['copper','porphyry','chalcopyrite'],
 'gold': ['gold'],
 'coal': ['coal'],
 'ai_digital': ['machine learning','deep learning','artificial intelligence','neural network','digital twin','automation','autonomous','computer vision','random forest'],
 'decarbonization': ['decarbonization','decarbonisation','carbon dioxide','CO2','greenhouse gas','electrification','net zero','carbon footprint','life cycle assessment','renewable energy'],
 'carbon_mineralization': ['carbon mineralization','carbon mineralisation','mineral carbonation','CO2 mineralization','CO2 sequestration in tailings','passive carbonation'],
 'indigenous': ['Indigenous','First Nations','Aboriginal','Native American','Métis','Inuit','traditional owners'],
 'selenium_water_quality': ['selenium','water quality','water treatment'],
 'tailings_safety': ['tailings dam','tailings storage','tailings facility','dam failure','dam breach','tailings stability'],
 'closure_reclamation': ['reclamation','mine closure','rehabilitation','revegetation','restoration','biodiversity'],
 'biomining_microbes': ['microbial','microbiome','bacteria','bacterial','bioleaching','biooxidation','sulfate-reducing','sulphate-reducing'],
 'ore_sorting_geomet': ['ore sorting','sensor-based sorting','geometallurgy','geometallurgical','mineral liberation','bulk ore sorting','preconcentration'],
 'social_licence_community': ['social licence','social license','community','communities','livelihood','livelihoods','conflict'],
 'cold_north': ['permafrost','cold climate','Arctic','subarctic','frozen'],
 'rock_seismicity': ['rockburst','rock burst','mining-induced seismicity','microseismic','seismicity'],
 'deep_sea': ['deep-sea mining','seabed mining','polymetallic nodules','deep sea mining'],
}
# bare "community" also matches microbial and plant communities: those phrases are excluded from the social theme
NOT_THEME = {'social_licence_community': ['microbial community','microbial communities','bacterial community',
             'bacterial communities','plant community','plant communities','fungal community','fungal communities']}


def theme_filter(t):
    from kwdefs import q
    f = f'title_and_abstract.search.exact:({q(THEMES[t])})'
    return f + f' NOT ({q(NOT_THEME[t])})' if t in NOT_THEME else f
