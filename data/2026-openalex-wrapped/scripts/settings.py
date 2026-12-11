"""Every choice a person made, in one place: which organizations, the thresholds, and the editor's picks.

The scripts read these. Change a value here and rerun to see what it does.
(A few word lists sit beside the code that uses them: the proper nouns kept in capitals and the countries that take "the" in cards.py,
the journal-section titles in university.py, the award sources that are not a funder's own data in world.py, the four field names under
the spectrum charts in cardlib.py, the cards on the lead image in make_hero.py.)
"""

# The four sets in the note. `kind` picks the script (university.py, publisher.py, funder.py).
EDITIONS = {
    'uvic': dict(kind='university', id='I212119943', name='University of Victoria', short='UVic', home='Canada'),
    'ubc': dict(kind='university', id='I141945490', name='University of British Columbia', short='UBC', home='Canada'),
    'csp': dict(kind='publisher', id='P4310312929', name='Canadian Science Publishing', short='CSP', home='Canada', home_code='CA', home_adj='Canadian'),
    'wellcome': dict(kind='funder', id='F4320311904', name='Wellcome', short='Wellcome', home='the UK', home_code='GB'),
}

# ---- size rules
MIN_PAPERS = 500                 # a set is only made for an organization with this many papers in the year
LARGE = 5000                     # universities with this many papers use the larger thresholds below

# ---- topic cards
SIGNATURE_MIN = (20, 10)         # a topic needs this many of your papers (large, small) to be a signature topic
RISING_MIN = (50, 10)            # ... and this many to be a rising or breakout topic
RISING_STEPS = 4                 # it must have grown in at least this many of the five year-on-year steps
BREAKOUT_JUMP = 1.5              # called "breakout" rather than "rising" when this year is at least 1.5 times last year
SMALL_TEAM = 15                  # a paper with more institutions than this is a big-collaboration paper
RISING_SMALL_TEAM_SHARE = 0.5    # a rising topic is set aside when fewer than half of this year's papers on it are small-team papers
                                 # (one consortium's data release is not a trend)

# ---- publisher cards
HOME_MIN = 10                    # home turf: a topic or subfield needs this many home-country papers in your journals
WORLD_STAGE_MIN = 15             # world stage: a topic needs this many of your papers

# ---- who counts as "a university" on the friendship, fan and twin cards (world.is_university):
# an organization OpenAlex types as "education" that is not a grouping of universities, not a part of another university,
# and not one of the records set aside by hand below.
# Groupings: federations, state systems, governing boards and consortia. Any name ending in "System", and the ones named here.
# Their members count as universities in their own right (University College London, the Université du Québec à Montréal).
# A collegiate university that presents itself as one university (Université PSL, Paris-Saclay, Indiana University) stays in,
# and its colleges and campuses count as parts of it. checks/pool.py prints the records a person should look at.
SYSTEMS = {
    'I124357947': 'University of London',
    'I174216632': 'City University of New York',
    'I1327163397': 'State University of New York',
    'I49663120': 'Université du Québec',
    'I4210141039': 'Mississippi Institutions of Higher Learning',
    'I203339264': 'Université de Lyon',
    'I2800365227': 'Paris-Est Sup',
    'I4210105918': 'Normandie Université',
    'I17866349': 'Université Fédérale de Toulouse Midi-Pyrénées',
    'I4210134562': 'HESAM Université',
    'I190752583': 'ParisTech',
    'I4405292468': 'London and South East University Group',
    'I4210155898': 'National Interuniversity Consortium of Materials Science and Technology',
    'I4390039241': 'The Ritsumeikan Trust',
    'I4405285717': 'Kyoto Prefectural Public University Corporation',
    'I4210120810': 'National Institute of Technology (Japan): 51 colleges under one corporation',
    'I10245363': 'Rajamangala University of Technology: nine separate universities in Thailand',
}
# Typed "education" in OpenAlex but not a university. Set aside when one turned up on a card.
NOT_UNIVERSITIES = {
    'I31888360': 'Wildlife Institute of India: a research institute of the Government of India',
    'I4405258907': "BC Children's Hospital Research Institute: a hospital's research institute",
    'I4210137199': 'Aerospace Information Research Institute: an institute of the Chinese Academy of Sciences',
    'I4405262235': "Bruyere Health Research Institute: a hospital's research institute",
    'I4405267356': "Lady Davis Institute for Medical Research: a hospital's research institute",
}
# Look-alike names. These records receive another university's papers by mistake, so they can't be trusted as a partner or a fan.
LOOKALIKES = {
    'I71270174': "Victoria University (Melbourne): shares papers with the University of Victoria",
    'I4210096394': "Queens University (Bangladesh): 695 of its 699 works in 2026 also carry Queen's University (Kingston)",
}

# ---- friendship card
FRIEND_POOL = 200                # friendships are looked for among the 200 institutions with the most joint articles this year
FRIEND_CHECKED = 45              # ... the first 45 universities among them,
FRIEND_BACK = 20                 # ... and every university with a joint article in each of the seven years ending this many years ago
                                 # (2000 to 2006 for 2026), so that no run that began by then is missed
FRIEND_ROWS = 12                 # rows kept in summary.json (the card draws 8)
FRIEND_TRUST = 10                # a year with more joint articles than this counts as it stands; a year with this many or fewer counts only
                                 # when one of them has an author at each university (university.py: joint_articles lists the tests)
# Editor's breaks, for a year that counts by the rules but that a person then read and found empty: '<your id>+<their id>': year.
# The run then starts the year after. checks/friendship_years.py prints what there is to read. Also used by the publisher's contributor card.
RUN_BREAKS = {}
# Text that turns up as an address on scanned journals but is a library's or publisher's stamp. Read as an address it puts
# Harvard (whose library is named as the holder of the scanned Canadian Field-Naturalist volumes) on every article in them.
ADDRESS_STAMPS = ('Holding Institution', 'Ernst Mayr', 'Information Centre', 'Library', 'Libraries', 'Informa Ltd', 'Downloaded from')

# ---- open access card: a repository to check a publisher's green copies against (checks/green_copies.py; nothing on a card reads this)
# name: as printed; api: the repository's public search API (DSpace 7 or later); scope: the id of the publisher's collection there;
# source: the repository's source id in OpenAlex.
REPOSITORY_CHECK = {
    'csp': dict(name='TSpace (University of Toronto)', api='https://utoronto.scholaris.ca/server/api/discover',
                scope='16841075-dc35-4914-b578-9ccd21755065', source='S4306400261'),
}

# ---- travelled card
CITED_SINCE = 2016               # counts works citing something you published from this year on
                                 # (the all-years version of this query runs past the API's time limit for a university the size of UBC)

# ---- fan card
FAN_CITED_SINCE = 2021           # citations to what you published since 2021
FAN_MIN_PAPERS = 150             # a fan needs this many small-team papers in the year
FAN_MIN_CITING = 20              # ... and this many of them citing you
FAN_CHECK_JOINT = 10             # a "secret admirer" is looked for among the ten biggest fans abroad

# ---- deep cuts card
DEEP_BEFORE = 1910               # cited works published before this year
# Editor's notes on single records, after opening each one. A note starting "skip" drops the record from the card (it stays in the CSV).
DEEP_NOTES = {}
# The year a work was printed, where the year on record is the first year on its volume's label. Two reports of the Biological Board of Canada:
# the volume "Contributions to Canadian Biology 1906-1910" was printed in Ottawa in 1912, and the volume for 1914-1915 in 1916
# (the volume's title page at archive.org/details/contributionstoc19141915biol; the World Register of Marine Species dates the first paper 1912).
# The card and the sort use this year; the CSV keeps both.
YEAR_PRINTED = {'W2071637388': 1912, 'W2740230148': 1916}
# Editor's picks for the list under the oldest work (work ids, in card order). Without picks the card lists the next five oldest.
DEEP_PICKS = {
    'ubc': ['W4246451368', 'W4230900352', 'W2111711781', 'W2052775775', 'W1971863219'],
    'uvic': ['W4232927738', 'W4299541734', 'W1569151285', 'W2132142633', 'W4253959761'],
    'csp': ['W2740230148', 'W2229439431', 'W2228554559', 'W2074566370'],
}

# ---- travelled card: editor's picks for the "all the way to" line (country codes). Without picks: the two with the fewest works.
FAR_AWAY = {'ubc': ['GL', 'BT'], 'uvic': ['SJ', 'PW'], 'csp': ['FO', 'FK']}

# ---- colours on the cards. Without an entry a set gets the house colours (cardlib.HOUSE), which are nobody's brand.
# An entry gives each of the four card backgrounds as (background, text, accent): 'dark' (cover, twin, recap), 'light', 'strong', 'bright';
# and optionally 'pair', two colours for the twin card's spectra (yours, your twin's), drawn on the dark background.
# cardlib mixes the quiet shades from these, and cards.py stops if any text would be hard to read.
#
# The four sets here wear each organization's own colours, read on 10 December 2026 from the source named beside each. Colours only:
# no logo, crest or wordmark is used, and every card says "OpenAlex Wrapped" at the top and "Mock-up" at the foot.
# Which colour sits where is this project's choice, not the organization's; where its guide gives advice on that, the choice follows it.
COLOURS = {
    # University of Victoria, brand guide, "Core colour palette" (uvic.ca/brand/brand-guidelines/colours-fonts): the Digital values.
    # Primary blue #0073BC and dark blue #002958, secondary green #26A739, accent yellow #FDB813 and blue #57B7E7.
    # The guide's advice: dark blue for backgrounds and text, greens for backgrounds and shapes, yellow for shapes and never a background.
    'uvic': dict(dark=('#002958', '#FFFFFF', '#FDB813'), light=('#FFFFFF', '#002958', '#0073BC'), strong=('#0073BC', '#FFFFFF', '#FFFFFF'),
                 bright=('#26A739', '#002958', '#002958'), pair=('#FDB813', '#57B7E7')),
    # University of British Columbia, brand site, "Primary & Secondary Colours" (brand.ubc.ca/guidelines/downloads/ubc-colour-and-fonts):
    # UBC Blue #002145 and white, and the secondary blues #0055B7, #40B4E5, #6EC4E8, #97D4E9. Every text pairing is one the page lists as accessible.
    'ubc': dict(dark=('#002145', '#FFFFFF', '#6EC4E8'), light=('#FFFFFF', '#002145', '#0055B7'), strong=('#0055B7', '#FFFFFF', '#97D4E9'),
                bright=('#40B4E5', '#002145', '#002145'), pair=('#6EC4E8', '#FFFFFF')),
    # Canadian Science Publishing publishes no brand guide that I could find. These are the colours its website uses, read from the site's
    # stylesheet (cdnsciencepub.com, the copy the Internet Archive took on 10 October 2026): red #B51218, black, white, grey #F0F0F0, text #333333.
    'csp': dict(dark=('#B51218', '#FFFFFF', '#FFFFFF'), light=('#F0F0F0', '#333333', '#B51218'), strong=('#000000', '#FFFFFF', '#B51218'),
                bright=('#FFFFFF', '#000000', '#B51218'), pair=('#FFFFFF', '#000000')),
    # Wellcome's brand guide is not public. These are from the design tokens it publishes (github.com/wellcometrust/wellcome-design-system, theme.css),
    # which are the colours wellcome.org uses: neutral-70 #223438, neutral-10 #F5F6EE, neutral-80 #111A1C, indigo-30 #A194F4, indigo-50 #3B44BA, orange-40 #F2824A.
    'wellcome': dict(dark=('#223438', '#F5F6EE', '#F2824A'), light=('#F5F6EE', '#223438', '#3B44BA'), strong=('#A194F4', '#111A1C', '#111A1C'),
                     bright=('#F2824A', '#111A1C', '#111A1C'), pair=('#F2824A', '#A194F4')),
}

# ---- wording on the cards: the editor's choices. Every number on a card comes from the results files; these only shape the words.
NOTE_URL = 'kyledemes.com/notes/2026/openalex-wrapped'       # printed on the recap and method cards
# Short names for running text, where the rule (drop "The", "University of" and "University") is not enough.
SHORT_NAMES = {
    'I118347636': 'Australian National University',
    'P4310310987': 'MDPI',
    'P4310319900': 'Springer',
    'P4310320990': 'Elsevier',
    'F4320332161': 'NIH',
    'F4320334626': 'MRC',
    'F4320334629': 'BBSRC',
}
# Topic names are shown in sentence case. Put a topic id here to set its label by hand.
TOPIC_LABELS = {}
# Country names for the "all the way to" line, where OpenAlex's name reads badly in a sentence.
COUNTRY_LABELS = {'SJ': 'Svalbard', 'FO': 'the Faroe Islands', 'FK': 'the Falkland Islands'}
# The sentence on the deep-cuts card. Without one the card says "The oldest work your papers cited this year: <title>."
# {age} is filled in with the number of years between the work and this year.
DEEP_LEAD = {
    'uvic': 'The Wealth of Nations, {age} years old this year, turned up in one of your reference lists.',
    'ubc': 'Harmonices Mundi, the book that set out the third law of planetary motion, turned up in one of your reference lists this year.',
    'csp': 'A paper on parasitic copepods from Nanaimo, British Columbia, was cited this year, {age} years after it appeared.',
}
# Titles as printed on the deep-cuts card (work id: title, source). OpenAlex titles for old works carry volume numbers and capitals.
DEEP_DISPLAY = {
    'W4232927738': ('Die Infusionsthierchen als vollkommene Organismen', ''),
    'W4299541734': ('On the Origin of Species by Means of Natural Selection', ''),
    'W1569151285': ('The Naturalist in Vancouver Island and British Columbia', ''),
    'W2132142633': ('On the Equilibrium of Heterogeneous Substances', 'American Journal of Science'),
    'W4253959761': ('Statistics of Mental Imagery', 'Mind'),
    'W4246451368': ('Epistle Dedicatory', 'Philosophical Transactions, volume 1'),
    'W4230900352': ('An Essay towards Solving a Problem in the Doctrine of Chances', 'Philosophical Transactions'),
    'W2111711781': ('On Fluid Chlorine', 'Philosophical Transactions'),
    'W2052775775': ('Notiz über die Spectrallinien des Wasserstoffs', 'Annalen der Physik'),
    'W1971863219': ('Nereocystis and Pelagophycus', 'Botanical Gazette'),
    'W2740230148': ('The commercial value of the kelp-beds of the Canadian Pacific coast', 'Contributions to Canadian Biology'),
    'W2229439431': ('A study of the lumpfish (Cyclopterus lumpus)', 'Contributions to Canadian Biology'),
    'W2228554559': ('The life history of the shad (Alosa sapidissima)', 'Contributions to Canadian Biology'),
    'W2074566370': ('The discoloration of halibut', 'Canadian Journal of Research'),
}
# Funder cards: a name for a grant that many of the best year's publications share. Only for a grant to an organization or a programme,
# after a person has read its title (checks/vintage_grants.py prints them): '<funder id>': {'<grant number>': name}.
# Without a name the card gives the count and no more, and the grant's number is not saved.
GRANT_LABELS = {
    'F4320311904': {'220540': 'the Wellcome Sanger Institute’s five-year award for 2021 to 2026'},     # its record's title: "Wellcome Sanger Institute Quinquennial Review 2021-2026"
}
BIG_GRANT_SHARE = 0.25           # the best-vintage card names the year's biggest grant when it is behind at least this share of the year's publications
# A sentence an editor adds to one card's small print, for something the numbers cannot say on their own: '<set>': {'<card>': sentence}.
# The card is the name in its file, without the number ('open', 'travelled').
CARD_NOTES = {
    # checks/green_copies.py csp, 10 Dec 2026: 97 papers of 2024 and 344 of 2025 that OpenAlex has as closed have an accepted manuscript in TSpace
    'csp': {'open': 'OpenAlex has yet to pick up most of the accepted manuscripts added to the University of Toronto’s repository since December 2024. '
                    'With them, 2024 reads 65% and 2025 reads 69%.'},
}
# A few words about the twin, to finish "Your closest match among the other N publishers is ...". Without one: "No closer match among ..."
TWIN_BLURB = {'csp': 'the publishing arm of Australia’s national science agency'}
