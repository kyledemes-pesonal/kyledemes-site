# Manifest: which script makes which number

Every card, with the script that makes it and the file and field it lands in. Below the cards are other numbers worth knowing when you read these four sets, and the traps they ran into. Files are in `results/<set>/` unless another folder is named. Numbers on cards are rounded from these files. Everything was pulled on 10 December 2026.

The chain is the same for every card: a data script (`university.py`, `publisher.py` or `funder.py`, after `world.py`) writes `summary.json` and one CSV per card; `cards.py` reads those and writes the card's words to `cards/<set>/cards.json` and its HTML; `render.py` turns the HTML into `figures/<set>/phone/<card>.png` and `figures/<set>/post/<card>.png`.

## Cards

### University of Victoria (`results/uvic/`, made by `university.py uvic`)

| Card | What it says | File and field |
| --- | --- | --- |
| `01-cover` | Cover: 1,904 journal papers this year. A new one every 4 hours 20 minutes. | summary.json: papers, minutes_per_paper, twin.subfields |
| `02-signature` | Your signature 5.5% | summary.json: signature (every topic is in topics.csv) |
| `03-rising` | Rising topic 11 | summary.json: rising.top (every topic is in topics.csv) |
| `04-open` | Open access 79% | summary.json: open (counts by status are in open_access.csv) |
| `05-friendship` | Longest friendship 54 years | summary.json: friendship (also friendships.csv) |
| `06-travelled` | Where it travelled 218 | summary.json: travelled; map from citing_countries.csv |
| `07-fan` | Biggest fan 7.9% | summary.json: fans (every university is in fans.csv) |
| `08-twin` | Your research twin 71.6% Simon Fraser University | summary.json: twin (the full ranking is in twins.csv) |
| `09-deep-cuts` | Deep cuts 1776 | summary.json: deep_cuts (also oldest_cited.csv) |
| `10-recap` | Your 2026, wrapped | the cards before this one |
| `11-how` | Every number here is an OpenAlex query you can rerun. | settings.py: the thresholds |

### University of British Columbia (`results/ubc/`, made by `university.py ubc`)

| Card | What it says | File and field |
| --- | --- | --- |
| `01-cover` | Cover: 11,471 journal papers this year. A new one every 43 minutes. | summary.json: papers, minutes_per_paper, twin.subfields |
| `02-signature` | Your signature 5.7% | summary.json: signature (every topic is in topics.csv) |
| `03-rising` | Breakout topic 82 | summary.json: rising.top (every topic is in topics.csv) |
| `04-open` | Open access 74% | summary.json: open (counts by status are in open_access.csv) |
| `05-friendship` | Longest friendship 61 years | summary.json: friendship (also friendships.csv) |
| `06-travelled` | Where it travelled 232 | summary.json: travelled; map from citing_countries.csv |
| `07-fan` | Biggest fan 20% | summary.json: fans (every university is in fans.csv) |
| `08-twin` | Your research twin 83.5% University of Melbourne | summary.json: twin (the full ranking is in twins.csv) |
| `09-deep-cuts` | Deep cuts 1619 | summary.json: deep_cuts (also oldest_cited.csv) |
| `10-recap` | Your 2026, wrapped | the cards before this one |
| `11-how` | Every number here is an OpenAlex query you can rerun. | settings.py: the thresholds |

### Canadian Science Publishing (`results/csp/`, made by `publisher.py csp`)

| Card | What it says | File and field |
| --- | --- | --- |
| `01-cover` | Cover: 1,994 papers in 23 journals this year. A new one every 4 hours 8 minutes. | summary.json: papers, journals, minutes_per_paper, twin.subfields |
| `02-home-turf` | Home turf 21% | summary.json: home_turf (also home_turf_topics.csv, home_turf_subfields.csv) |
| `03-world-stage` | World stage 6.2% | summary.json: world_stage (also world_stage_topics.csv) |
| `04-open` | Open access 45% | summary.json: open (counts by status are in open_access.csv) |
| `05-authors` | Who writes for you 100 | summary.json: authors; map from author_countries.csv |
| `06-contributor` | Longest run on record 76 years | summary.json: contributors (also contributors.csv, addresses_by_year.csv) |
| `07-travelled` | Where it travelled 200 | summary.json: travelled; map from citing_countries.csv |
| `08-twin` | Your subject twin 51.1% CSIRO Publishing | summary.json: twin (the full ranking is in twins.csv) |
| `09-deep-cut` | Deep cut 1912 | summary.json: archive (also archive_cited.csv) |
| `10-recap` | Your 2026, wrapped | the cards before this one |
| `11-how` | Every number here is an OpenAlex query you can rerun. | settings.py: the thresholds |

### Wellcome (`results/wellcome/`, made by `funder.py wellcome`)

| Card | What it says | File and field |
| --- | --- | --- |
| `01-cover` | Cover: 11,732 publications thanked you this year. That is 34 a day. | summary.json: publications, per_day, twin.subfields |
| `02-vintage` | Best vintage 2021 | summary.json: vintage (also vintage.csv) |
| `03-cofunders` | In good company 30% | summary.json: cofunders (also cofunders.csv) |
| `04-open` | Free to read 97% | summary.json: open (also open_access.csv) |
| `05-reach` | Where the work happens 184 | summary.json: reach; map from author_countries.csv |
| `06-twin` | Portfolio twin 68.7% National Institutes of Health | summary.json: twin (the full ranking is in twins.csv) |
| `07-how` | Every number here is an OpenAlex query you can rerun. | settings.py: the thresholds |

The method card on each set is built from `settings.py` and the same `summary.json`.

## Other numbers behind the four sets

None of these is on a card. They say what a headline rests on, or what it would be under another rule.

| Number | Script | File and field |
| --- | --- | --- |
| Pools: 2,371 universities in 109 countries, 883 publishers, 152 funders (162 before the topic rule); 3,677,620 world papers on the core list, 6,586,336 in any journal | `world.py` | `world/totals.json`; `world/universities_2026.csv`, `publishers_2026.csv`, `funders_2022_2026.csv` |
| "This year" is the first 344 days of 2026 | `university.py` | `summary.json` `days_so_far` |
| The 252 subfields the twins are compared on | `world.py` | `world/subfields.json` |
| UVic 3,344 and UBC 20,111 works of any kind | `university.py` | `summary.json` `works` |
| UBC wrote 14 of the 182 papers on UVic's signature topic | `university.py` | `ubc/topics.csv` |
| The world's papers on UBC's breakout topic: 1,390 in 2021, 14,268 in 2026; UBC's share of them 1.0% then and 0.6% now | `university.py` | `ubc/summary.json` `rising.top.series`, `world_series` |
| Open access for 2014 papers (51% at UVic, 51% at UBC); this year's split by status | `university.py` | `open_access.csv` (`open_access`, and one column per status); `summary.json` `open.this_year` |
| UBC and the University of Washington since 1970; UBC and Alberta since 1961 by count alone; UVic and Alberta since 1988, or 1969 by count alone | `university.py` | `friendships.csv` (`together_every_year_since`, `since_by_count_alone`) |
| UVic's run with Western University (48 years) includes eight years in which one joint article passes the tests | `checks/friendship_years.py uvic` | printed |
| China first, the United States second and Canada fourth among the countries citing each university; 6.0% of the works citing UVic and 5.6% of those citing UBC list no country | `university.py` | `citing_countries.csv`; `summary.json` `travelled.no_country`, `citing_works` |
| 24.7% of UNBC's papers cite UBC and 10.5% cite UVic; 265 of UVic's 1,714 small-team papers cite UBC | `university.py` | `fans.csv` in `ubc/` and `uvic/` |
| With a floor of 300 papers instead of 150, the biggest fans abroad are Southern Cross University for UBC (97 of 693) and University of Alaska Fairbanks for UVic | `university.py` | `summary.json` `fans.abroad_larger` |
| Twin gaps, in percentage points: Lancaster University 0.1 behind Simon Fraser University; Monash University 0.02 behind The University of Melbourne; Multidisciplinary Digital Publishing Institute 0.2 behind CSIRO Publishing; Medical Research Council 0.1 behind National Institutes of Health | the data script of each set | `twins.csv` `overlap` |
| CSP: 15 of 73 and 28 of 167 on the next two home-turf topics; the topics on the card rest on 15 to 44 papers each | `publisher.py` | `csp/home_turf_topics.csv`; `csp/summary.json` `home_turf.topics` |
| The world's papers on the topic of CSP's world stage card and UVic's signature card: 304 in any journal, 182 on the core list | `world.py` | `world/topics_all_journals_2026.csv`, `world/topics_2026.csv` |
| CSP open access: 76% of 2021 papers, 941 of 2,032 of them green; 60% for 2024 and 53% for 2025 | `publisher.py` | `csp/open_access.csv` |
| CSP and the University of Toronto's repository: 877 of the 941 green papers from 2021 have their copy there; the manuscripts it lists by year; 343 of the 1,154 added from December 2024 to February 2026 show in OpenAlex; 65% for 2024 and 69% for 2025 with the missing copies counted; 251 manuscripts for this year's papers | `checks/green_copies.py csp` | printed (1, 2 and 3) |
| CSP papers with an author in Canada (46%), China (20%), United States (20%) | `publisher.py` | `csp/author_countries.csv`; `csp/summary.json` `authors.top` |
| CSP papers that carry an address: 0 of 321 from 1950, 9 of 314 from 1951, 10 of 393 from 1952, 11 of 462 from 1953; fewer than half in every year before 2006 | `publisher.py` | `csp/addresses_by_year.csv`; `csp/summary.json` `contributors.addresses` |
| A UBC paper in CSP journals as early as 1936; eight papers this year in a journal with no record | `checks/traps.py` (5 and 8) | printed |
| Wellcome: 8,853 articles and reviews and 1,690 preprints among the publications; 1,654 of the 2,742 green ones are preprints | `funder.py` | `wellcome/types.csv`; `wellcome/summary.json` `types`, `open` |
| Wellcome: 1,193 publications from 2019 awards, 364 of them naming one grant (31%); the best year's biggest grant is 38% of it, and without it the year has 1,020 | `funder.py` | `wellcome/vintage.csv`; `wellcome/summary.json` `vintage.biggest_grant` |
| The titles of the grants behind each year (the Wellcome Sanger Institute, Darwin Tree of Life) | `checks/vintage_grants.py wellcome` | printed |
| Wellcome: funders thanked alongside, after the first (National Institute for Health and Care Research 2,519, National Institutes of Health 1,759) | `funder.py` | `wellcome/cofunders.csv` |
| Wellcome, articles and reviews alone: 96.4% free to read, 89.4% gold, hybrid or diamond, 6.4% green, 0.7% bronze | `funder.py` | `wellcome/summary.json` `open.articles_and_reviews` |
| Wellcome: 80% of the publications that list a country have an author in the UK (633 list none); 3,094 have an author in the United States | `funder.py` | `wellcome/summary.json` `reach`; `wellcome/author_countries.csv` |

## Traps

What went wrong on the way to these four sets, and the numbers that showed it. "Printed" means the check prints it for a person to read and writes nothing to `results/`.

| Number | Script | Where it lands |
| --- | --- | --- |
| The whole-year list of works UBC's papers cite is answered from a sample, and its oldest work is from 1848; the exact list goes back to 1619, after one untitled record dated 1400 | `checks/traps.py` (6); `university.py` | printed; `ubc/oldest_cited.csv` |
| UVic and UBC by any kind of work: every year since 1967; 1972 is one book-review record with 24 people listed as authors | `checks/traps.py` (3) | printed |
| The articles behind a thin year, and why each one passes or fails; the address text behind the "joint" articles that fail | `checks/friendship_years.py uvic -v` | printed |
| Galaxies at UBC: 31 papers in 2025 and 86 in 2026, 19 of them from small teams | `checks/traps.py` (2); `university.py` | printed; `ubc/summary.json` `rising.set_aside` |
| Particle physics at UVic: 56 papers, 4 of them from small teams | `checks/traps.py` (2); `university.py` | printed; `uvic/summary.json` `signature.set_aside` |
| UBC's eight biggest "fans" before the university rule; UNBC's share with joint work counted (30.7%) and without (24.7%) | `checks/traps.py` (4); `university.py` | printed; `ubc/fans.csv` (the share, and the ceiling before joint work is left out) |
| Queens University (Bangladesh): 695 of 699 works also carry Queen's University (Kingston); Victoria University (Melbourne) and UVic | `checks/traps.py` (1) | printed; the records are named in `settings.py` `LOOKALIKES` |
| CSP papers with any address text: 9 of 314 in 1951 and none of 321 in 1950 | `checks/traps.py` (5); `publisher.py` | printed; `csp/addresses_by_year.csv` |
| CSP's open access for 2025 papers: 53% on the card, 69% with the repository copies OpenAlex does not show | `checks/green_copies.py csp` | printed (3) |
| Wellcome's 2021 awards: 1,638 publications, 625 of them naming one grant | `funder.py`; `checks/vintage_grants.py wellcome` | `wellcome/summary.json` `vintage.biggest_grant`; printed |

## Hand-made choices

All in `scripts/settings.py`: the four organizations (`EDITIONS`); the size floors and topic thresholds; the groupings, institutes and look-alike records left out of the pool of universities (`SYSTEMS`, `NOT_UNIVERSITIES`, `LOOKALIKES`); the years a person can remove from a run (`RUN_BREAKS`, empty for these sets); the library stamps not read as addresses (`ADDRESS_STAMPS`); the repository a publisher's green copies are checked against (`REPOSITORY_CHECK`); the far-away places named on the travelled cards (`FAR_AWAY`); the old works on the deep cuts cards, the sentence above them and the year two of them were printed (`DEEP_PICKS`, `DEEP_LEAD`, `DEEP_DISPLAY`, `DEEP_NOTES`, `YEAR_PRINTED`); the name of the grant on Wellcome's vintage card and the share at which a grant is named (`GRANT_LABELS`, `BIG_GRANT_SHARE`); the sentence of small print on CSP's open access card (`CARD_NOTES`); each set's colours and where they were read (`COLOURS`); and short names for long ones (`SHORT_NAMES`, `TOPIC_LABELS`, `COUNTRY_LABELS`, `TWIN_BLURB`).

A few word lists sit beside the code that uses them: the proper nouns kept in capitals and the countries that take "the" (`cards.py`), the journal-section titles (`university.py`, `SECTION`), the award sources that are not a funder's own data (`world.py`, `NOT_OWN_DATA`), the four field names under the spectrum charts (`cardlib.py`, `FIELD_LABELS`) and the cards on the lead image (`make_hero.py`).
