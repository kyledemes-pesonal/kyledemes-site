---
layout: post
title: "Could BC become a global centre for mining research?"
date: 2026-12-06 21:00:00 -0700
tags: [research-strategy, international-collaboration]
image: /data/2026-bc-mining-research/figures/1-regions.png
image_alt: "Bar chart of mining research articles from 2016 to 2025 in 25 mining regions: British Columbia has 1,111, 15th of the 25, against 3,098 for Ontario; Beijing, Jiangsu and Hunan run off the scale"
image_in_post: false
excerpt: "BC's new government wants BC to be a global centre for mining research and technology. A first look at the starting line: BC is mid-table among mining regions, strong around the mine rather than in it, and thin in critical minerals."
---

## The short version

- BC's new government wants BC to be "a global centre for mining research and technology". Today it's mid-table: about 1,100 mining research articles from 2016 to 2025, half of one percent of the world's and just over a third of Ontario's. Of 25 mining regions I compared, it ranks 15th.
- BC's strength is around the mine rather than in it. BC does three to 21 times its usual share of work on tailings, storing carbon in mine waste, Indigenous communities and social licence, and 22% of its mining articles are highly cited, against 13% for mining articles worldwide that list an institution.
- One university (UBC) is on 72% of BC's mining articles, companies on 20%, and China is now BC's biggest partner abroad.
- Extra investment looks most likely to buy a lead in mine waste, in mining with communities, and in sensing and data for copper. The gap is critical minerals: BC's output there stayed flat while the world's grew 68%.

## Why I looked

On 24 November 2026, BC's new government published mandate letters for its ministers. Two of them, the [Minister of Post-Secondary Education and Labour](https://www2.gov.bc.ca/assets/gov/government/ministries-organizations/premier-cabinet-mlas/minister-letter/mandate_letter_korky_neufeld.pdf) and the [Minister of State for Mining](https://www2.gov.bc.ca/assets/gov/government/ministries-organizations/premier-cabinet-mlas/minister-letter/mandate_letter_pete_davis.pdf), were given the same line: "Work with post-secondary institutions and the industry to make B.C. a global centre for mining research and technology."

That goal is the only place the word "research" appears in any of the 24 letters. Every letter also asks ministers to set out "how we will measure results". So this is a first look at the starting line: where BC's mining research stands today, who it works with, and where extra investment might buy a lead.

The idea isn't new. A [2018 provincial task force](https://www2.gov.bc.ca/assets/gov/business/natural-resource-industries/mineral-exploration-and-mining/memp_10535_task_force_report_final-rev.pdf) called for "a global hub for research and innovation" in mining, and I couldn't find an evaluation of what followed.

## How do you define mining research?

I counted an article as mining research if any one of four things was true. Together they find 212,826 articles published from 2016 to 2025, and about four in five of them are about mining.

1. Its title or abstract uses one of 169 mining-specific phrases, such as "acid mine drainage", "froth flotation", "porphyry copper", "heap leaching" or "social licence to operate".
2. Its title uses one of 64 broader terms that only signal mining when they lead, such as "mining industry", "tailings", "critical minerals" or "mine site".
3. OpenAlex files it under one of 14 mining topics, from mine planning and flotation to tailings, mine drainage and mining and society.
4. It appears in one of 25 specialist journals, such as *Minerals Engineering*, *Hydrometallurgy*, *Economic Geology* or *The Extractive Industries and Society*.

I left out data, text and process mining, cryptocurrency mining, and battery and e-waste recycling.

**How good is it?** I had random samples read title by title. About 85% of the keyword matches were mining papers. Of the papers found only through a topic or a journal, 71 to 75% were, and most of the misses were tunnelling, general geology, or oil and gas. Overall that is about four in five. The keywords alone are more precise but miss many papers, so I used all four.

## Where does BC stand?

BC is a mid-sized mining research region. From 2016 to 2025, about 1,100 mining research articles had at least one author at a BC institution. That is about half of one percent of the world's mining research, and just over a third of Ontario's.

![Bar chart of mining research articles from 2016 to 2025 in 25 mining regions. British Columbia has 1,111, 15th of 25, against 3,098 for Ontario, 1,892 for Quebec and 1,237 for Alberta. Beijing (23,495), Jiangsu (10,158) and Hunan (6,308) run off the scale.](/data/2026-bc-mining-research/figures/1-regions.png)
<p class="figure-source">Source: OpenAlex API, pulled 6 Dec 2026 · articles 2016 to 2025 matching mining keywords, topics or journals · script: s12_regions_all.py, chart_data.py · numbers: results/chart_data.json</p>

Canada as a whole is sixth in the world, with 7,332 articles, after China, Russia, the United States, Indonesia and Australia. Chinese mining universities dwarf everyone: institutions in Beijing alone published 23,495.

**Assumptions and caveats.** OpenAlex places each institution in a region, and each region counts every institution placed in it. The 25 regions are my pick of known mining regions, so some regions left off the list, including other Chinese provinces, are likely ahead of BC too. The exact rank moves with the definition. BC's share of world output is 0.48% with topics alone, 0.64% with keywords alone and 1.27% in the specialist journals.

## Where does BC stand out?

BC's mining research leans toward what happens around a mine: its waste, its water and its neighbours. In those areas BC does three to 21 times its usual share of the world's work.

![Dot chart of BC's focus in 15 areas of mining research, 2016 to 2025, on a doubling scale, where 1 is BC's usual share. Storing carbon in mine waste is 21 times BC's usual share, ore sorting and geometallurgy 5.0, tailings dam safety 4.3, Indigenous peoples 4.1, northern and cold-climate mining 3.9 and social licence 2.9. Critical minerals is 1.3, rockbursts 0.75 and coal 0.54.](/data/2026-bc-mining-research/figures/2-focus-areas.png)
<p class="figure-source">Source: OpenAlex API, pulled 6 Dec 2026 · each area = mining research articles that also use that area's terms in the title or abstract · scripts: s10_world_union.py, s11_bc_union.py, a3_opportunity_union.py, chart_data.py · numbers: results/chart_data.json</p>

The work also travels. Of BC's mining articles from 2016 to 2023, 22% are among the 10% most cited in their field and year, against 10% for mining research overall and 13% for mining articles that list an institution, as every BC article does. Some of the most-cited examples: [apatite chemistry as a tool for finding deposits](https://openalex.org/W2403584518), [whether the Extractive Industries Transparency Initiative has worked](https://openalex.org/W2561751964), [mercury losses in artisanal gold mining](https://openalex.org/W3179167405) and [sensor-based sorting of copper ore](https://openalex.org/W4397039789).

BC is thin where China dominates: coal (half its usual share) and rockbursts. More surprising given the mandate, critical minerals sit near average, and BC's output there didn't grow (60 articles in 2016 to 2020, 59 in 2021 to 2025) while the world's grew 68%.

**Assumptions and caveats.** Each area is a set of words searched inside the mining set, so the areas are rough and overlap. Some have fewer than 35 BC articles, where a handful of papers moves the dot.

## Who does BC work with?

BC's mining research rests on one university, a handful of Vancouver-based companies and a fast-growing tie to China. Across 1,111 BC mining articles from 2016 to 2025:

- **UBC is on 72% of them.** Over a third come through its mining engineering institute and its mineral deposit research unit. The University of Victoria (63 articles), Simon Fraser (64) and UNBC (40) are much smaller.
- **Companies are on 20%**, more than three times the rate for mining articles worldwide that list an institution. Most are Vancouver-based: Teck (30), SRK Consulting (28), BGC Engineering (20), Goldcorp, now part of Newmont (19), and Klohn Crippen Berger (12). Three of them are engineering firms that design and review tailings dams.
- **Other Canadian institutions are on 27%.** The biggest are the University of Alberta (67), Waterloo (32), Queen's (31) and the Geological Survey of Canada (29).
- **Co-authors abroad are on 55%.** China is now the largest partner: 71 joint articles in 2016 to 2020, 110 in 2021 to 2025, mostly with Chinese mining universities in Beijing and Jiangsu. Joint work with the United States slipped from 74 to 65, and Australia rose from 43 to 50.

## Where could investment buy leadership?

This is my exploratory read. The best bets look like places where BC already has depth, where the world's output is growing, and where BC companies are already co-authors.

1. **Mine waste.** BC's tailings-safety work went from 10 to 30 articles while world output grew 88%, and four in ten of those articles are highly cited. BC companies, including firms that design tailings dams, co-author 17 of the 40. BC was also early on storing carbon in mine waste, with 19 of the world's 170 articles. But its output there fell from 14 to 5 while the world's grew 74%: a lead that's slipping.
2. **Mining with communities and Indigenous nations.** BC does three to four times its usual share of this work, and it's among BC's most-cited mining research: 33 to 43% lands in the world's top tenth. Articles on Indigenous communities went from 9 to 25.
3. **Sensing and data for copper.** Copper is BC's [biggest metal by value](https://cmscontent.nrs.gov.bc.ca/geoscience/publicationcatalogue/Paper/BCGS_P2026-02.pdf). BC does about five times its usual share of ore sorting and geometallurgy. Yet in AI and digital mining, where world output more than tripled, BC does only about one and a half times its usual share.

The clearest gap is **critical minerals**. If the goal is about the minerals the energy transition needs, this is where BC's research looks thinnest next to the ambition: flat output while the world's grew 68%. I'd leave coal and rockbursts alone, since Chinese universities publish most of that work.

The base is also narrow. One university is on seven in ten articles, and [BCIT suspended](https://www.bcit.ca/programs/mining-and-mineral-resource-engineering-bachelor-of-engineering-full-time-8610beng/) its mining engineering degree from its September 2026 intake, leaving UBC's as the only one in BC.

## What none of this can tell us

- **Technology isn't papers.** The goal says "research and technology". Patents, pilots, start-ups and what mines actually adopt don't show up here. A 2019 [WIPO working paper](https://www.wipo.int/edocs/pubdocs/en/wipo_pub_econstat_wp_56.pdf) found that 46% of first filings for mining technology patents had a Chinese origin.
- **Much mining knowledge never becomes a journal article.** Conference papers, technical reports and consultants' studies are missing, and that matters in an industry this applied.
- **Some of the world is undercounted.** About one in four mining articles in OpenAlex has no institution recorded, many of them in national-language journals. China, Russia and Indonesia are likely bigger than shown.
- **Size isn't quality, and citations are a rough proxy for it.** Six of the 15 areas hold fewer than 50 BC articles, so a few papers can swing a percentage.
- **None of this says whether new money would work.** I couldn't find an evaluation of any past BC mining research program to learn from.

## How I did it

- **Data.** [OpenAlex](https://openalex.org), pulled through its API on 6 December 2026. Journal articles published from 2016 to 2025.
- **One definition from four parts.** OpenAlex lets you combine values with OR inside one filter, but not across different filters. So a single link can't hold keywords, topics and journals together. I counted each of the 15 ways the four parts overlap and added and subtracted them, which gives the exact size of the combined set. You can check two of the parts yourself: the [14 topics](https://api.openalex.org/works?filter=primary_topic.id:T12157|T13065|T13772|T13941|T13619|T14392|T13857|T14091|T12282|T11401|T11073|T12865|T11923|T11933,type:article,publication_year:2016-2025) and the [25 journals](https://api.openalex.org/works?filter=primary_location.source.id:S181849944|S143946080|S45356120|S4210203134|S4210182989|S30657385|S29724373|S48643595|S2765074323|S107251254|S4210219240|S2764755457|S72171858|S146233897|S110258470|S27960984|S183209598|S4210197456|S115542642|S4210180762|S206834481|S2764831130|S107246200|S4210178371|S2764551302,type:article,publication_year:2016-2025). The keyword lists run to several thousand characters and are in the data folder. They use OpenAlex's exact-phrase search (`title_and_abstract.search.exact`); the ordinary search now matches word stems, which roughly triples the keyword counts.
- **Checks.** Separate random samples of about 90 to 150 titles per part were read and marked mining or not, which gives the precision figures above.
- **Regions.** OpenAlex places each institution in a province or state. For each region I counted articles with at least one author at any institution placed there.
- **Focus.** BC's share of the world's articles in an area, divided by BC's share of all mining research (0.52%).
- **Highly cited.** OpenAlex's citation percentile, which compares each article with others of the same field and year. I used articles to 2023 so they've had time to be cited.
- **Data and code:** every query, count and script is in the [data folder for this note](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-bc-mining-research).
