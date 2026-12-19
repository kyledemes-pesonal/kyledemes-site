---
layout: post
title: "How research supports Canada's new foreign policy"
date: 2026-12-18 18:30:00 -0700
tags: [international-collaboration, research-strategy]
image: /data/2026-canada-north-star/figures/1-exports-vs-research-by-region.png
image_alt: "Paired bar chart by region for 2025: 72.5% of Canada's goods exports go to the US, but a US co-author is on 42.5% of its internationally co-authored research articles; Europe and Central Asia take 12.4% of exports and are on 45.1% of those articles"
image_in_post: false
excerpt: "Canada's new foreign policy, North Star, barely mentions research. But research already has the kind of spread the policy wants for trade: a US co-author is on 42% of Canada's internationally co-authored articles, while 72.5% of its goods exports go to the US."
---

**Short version**

- **Diversifying.** 72.5% of Canada's goods exports go to the US, but a US co-author is on only 42% of its internationally co-authored research articles. A European co-author is on 45% of those articles, while Europe takes 12% of Canada's exports. Research already has the kind of spread the policy's first pillar wants for trade.
- **Autonomy.** A 2026 study using OpenAlex found that high-income countries can build research self-reliance and collaborate widely at the same time. Canada clearly has the collaboration side: 57% of its articles have a co-author abroad.
- **Capabilities.** In 12 of the 14 research areas I matched to the policy's strategic capabilities, more of Canada's international papers from 2021 to 2025 had a co-author from outside the US and China than from either of those two research giants. Only space and batteries lean more on a single partner.
- **Reach.** Canada's 2024 association with Horizon Europe gives it a route to joint research with its "cornerstone partner". Indian co-authors are on 2.3% of Canadian articles, flat since 2023. Global Affairs Canada and IDRC are credited on about 150 and 600 mostly open articles a year, many with African partners.

On 9 December Canada released a new foreign policy, [North Star](https://international.canada.ca/en/global-affairs/corporate/reports/foreign-policy), to ["strengthen Canadian strategic autonomy and national resilience"](https://www.canada.ca/en/global-affairs/news/2026/12/minister-anand-launches-north-star-canadas-foreign-policy-to-strengthen-canadian-strategic-autonomy-and-national-resilience.html). It has three pillars: diversifying Canada's international relationships, deepening cooperation with trusted partners to build strategic capabilities, and leading among middle powers to solve shared challenges. It names eight strategic capabilities: emerging technologies (including cloud and AI compute, quantum computing, space-based communications and navigation, semiconductors and telecommunications), critical minerals, defence, energy, transportation, pharmaceuticals and biotech, food security, and payments, settlement and investment.

Research barely appears in it by name. The word comes up twice: once in a list of things to work on with Europe, and once in a line about Canada's "globally recognised research institutions". There's nothing on universities, science or research security. But almost every capability on that list is a research field, and research ties are relationships too. So I used OpenAlex to look at how Canada's research already supports each part of the strategy, and where it could do more.

I looked at four questions, following the policy's own structure, each with a short label used throughout:

1. **[Diversifying](#diversifying)**. The first pillar: is Canada's research already more diversified than its trade?
2. **[Autonomy](#autonomy)**. The policy's aim: does working with others cost a country its independence in research?
3. **[Capabilities](#capabilities)**. The second pillar: does Canada's research on the strategic capabilities lean on the US and China?
4. **[Reach](#reach)**. The priority partners and shared challenges: where can research help with Europe, India, Africa, international assistance and the Arctic?

## Diversifying: is Canada's research already more diversified than its trade? {#diversifying}

Yes, by a long way. Research already has the kind of spread the first pillar wants for trade. In 2025, 72.5% of Canada's goods exports went to the United States, the lowest share since the early 1980s and the policy aims to double goods and services exports to other countries by 2035. A US co-author was on 42% of Canada's internationally co-authored research articles, and a European one on 45%.

![Paired bar chart by region for 2025: 72.5% of Canada's goods exports go to the US, but a US co-author is on 42.5% of its internationally co-authored research articles; Europe and Central Asia take 12.4% of exports and are on 45.1% of articles, the Indo-Pacific 10.7% and 38.2%, and Latin America, Africa and the Middle East under 3% of exports and 8% to 10% of articles](/data/2026-canada-north-star/figures/1-exports-vs-research-by-region.png)
<p class="figure-source">Exports: Global Affairs Canada, Office of the Chief Economist, Highlights of Canada's merchandise trade performance, 2025 Update (Statistics Canada data, customs basis). Research: OpenAlex articles, pulled 18 Dec 2026; scripts pull_region_papers.py and chart_rows.py</p>

**How I looked.** I counted Canadian research articles in OpenAlex by year, 2010 to 2025, and how many had at least one co-author in each partner country or region. To set research beside trade, I took the articles with at least one co-author abroad and counted the share with a co-author in each region. A paper with US and German co-authors counts for both the US and Europe, so the research shares add up to more than 100%. I grouped countries into the regions Global Affairs Canada uses in its trade reporting, and took export shares from its Chief Economist's 2025 update on merchandise trade.

**What stands out.**

- Most Canadian research is already international: 57% of 2025 articles had a co-author abroad, up from 41% in 2010.
- A US co-author was on 46% of that international work in 2010, 41% in 2020 and 42% in 2025. A European one has been on slightly more since 2016 (45% in 2025), and the Indo-Pacific share grew from 26% to 38%.
- EU co-authors went from 13.0% of all Canadian articles to 19.8%, and Chinese ones from 3.5% to 10.4%. The shares with African, Gulf and Southeast Asian (ASEAN) co-authors grew three to five times over, from small bases.
- India stands out among the policy's named priorities. Indian co-authors are on 2.3% of Canadian articles, and the share hasn't moved since 2023 (nor has the Gulf's).

![Line chart, 2010 to 2025, of the share of Canada's internationally co-authored research articles with a co-author in each region: the US falls from 46.0% to 42.5% and Europe and Central Asia rises from 42.9% to 45.1%, passing the US in 2016; the Indo-Pacific rises from 26% to 38.2%; the Middle East, Latin America and the Caribbean, and Africa end between 8.1% and 10.0%](/data/2026-canada-north-star/figures/2-research-by-region-2010-2025.png)
<p class="figure-source">Source: OpenAlex articles with at least one Canadian institution, pulled 18 Dec 2026; regions as in Global Affairs Canada's trade reporting; scripts pull_region_papers.py and chart_rows.py</p>

The regions the policy names as priorities (India, ASEAN, the Gulf, Africa, Latin America) are where research ties are smallest. I'd read that as room to grow rather than a weakness: these are the places where a push from the policy could add the most.

**Assumptions and caveats.** A co-authored paper is not the same kind of thing as a shipment of goods, and the comparison is about concentration, not value. Exports here are goods only; services trade is left out. Statistics Canada's own trade release puts the 2025 US export share slightly lower, at 71.7% on a balance-of-payments basis. Counting this way is generous to the US: a paper counts for it in full even when it also has co-authors from ten other countries. Splitting each paper evenly across its partner countries, so research shares add up to 100% like exports, gives the US 26% in 2025 and Europe 33%.

## Autonomy: does working with others cost a country its independence in research? {#autonomy}

Not for a country like Canada, according to the best recent evidence I know of, and that matters because strategic autonomy is what the whole policy is for. A team at the University of Virginia asked exactly this question in ["Knowledge sovereignty: A path to independence or isolation?"](https://doi.org/10.1016/j.respol.2026.105557) (*Research Policy*, 2026; [open preprint](https://doi.org/10.2139/ssrn.5551645)), using OpenAlex data for 134 countries. They found that high-income countries can build research self-reliance and international collaboration at the same time, while lower-income countries tend to have to choose.

**How I looked.** I compared their findings with what the policy says about autonomy. They measure self-reliance by how much more a country cites its own researchers' work than you'd expect, which they show tracks other measures of national research capacity closely, and collaboration as the share of a country's papers with a co-author abroad.

**What stands out.**

- The policy treats strategic autonomy and diversified partnerships as two halves of one plan. For research, that is what the Virginia study finds high-income countries can do: in their models, the trade-off between self-reliance and collaboration is clear for low-, lower-middle- and upper-middle-income countries, and doesn't show up for high-income ones.
- In their data, collaboration went with publishing in top journals but didn't explain it on its own. Countries with stronger domestic research, by their measure, published a larger share of their work in top journals, even after accounting for collaboration. Their policy advice is that investing in universities, infrastructure and national research networks is what lets a country get the most from its partnerships.
- Read that way, autonomy in research means building capacity at home, not working with fewer people abroad. Canada clearly has the collaboration side: 57% of its 2025 articles had a co-author abroad, about the same as Germany and France and well above the US (39%).

**Assumptions and caveats.** Their measure is about citations, and mine is about co-authorship, so I'm putting the two side by side, not testing their result. I haven't rerun their self-reliance measure for Canada; that would be a good next step. Their results are associations across countries, not proof that one causes the other.

## Capabilities: does Canada's research on the strategic capabilities lean on the US and China? {#capabilities}

Mostly not. The policy says Canada shouldn't be overly reliant on any one partner, and in research Canada's two biggest partners are the US and China, so I treated the two alike and set each against all other countries together. In 12 of the 14 research areas I matched to the policy's capabilities, more of Canada's international papers from 2021 to 2025 had a co-author from some other country than from the US, or from China. Only in space and satellite navigation, and in batteries, was one partner (China) on more papers than all others combined.

![Dot chart of 14 capability areas, 2021 to 2025: a co-author from a country other than the US or China is on more of Canada's international papers than a US or Chinese co-author in 12 areas, from 76% in defence studies and 74% in pharmaceuticals down to 59% in energy; in batteries (China 58%, others 46%) and space and satellite navigation (China 66%, others 43%), China is on more papers than all other countries combined; across all research, US 42%, China 18%, others 70%](/data/2026-canada-north-star/figures/3-capabilities-us-china-others.png)
<p class="figure-source">Source: OpenAlex research articles with at least one Canadian institution and at least one co-author abroad, 2021 to 2025, pulled 18 Dec 2026; scripts megapartners.py and chart_rows.py</p>

**How I looked.** I matched each capability to OpenAlex research topics, splitting "emerging technologies" into AI, quantum, semiconductors, telecom, and space and satellite navigation, and adding batteries next to critical minerals. For Canadian articles from 2021 to 2025 with at least one co-author abroad, I counted the share in each area with a US co-author, the share with a Chinese co-author, and the share with a co-author from any other country. As in the first section, a paper with US and German co-authors counts for both. The policy names only India and Mexico as trusted partners and doesn't say who the middle powers are, so rather than draw my own lines, I counted every other country together.

**What stands out.**

- Across all of Canada's international research, a co-author from some other country was on 70% of papers, a US one on 42% and a Chinese one on 18%. And 44% had no US or Chinese co-author at all.
- The areas that reach furthest beyond the two giants are pharmaceuticals (74% with a co-author from another country), biotech (72%), food and agriculture, payments and fintech, semiconductors (70% each) and quantum (69%). In semiconductors, biotech, food and critical minerals, more than half of Canada's international papers had no US or Chinese co-author at all.
- Which giant matters more depends on the area. The US is the bigger partner in quantum (45%) and pharmaceuticals (40%), China in space (66%), batteries (58%), telecom (49%) and energy (45%). In batteries and energy that partly reflects China's weight in the field: it is on more than half of the world's battery articles in OpenAlex and over a third of its energy articles.
- Space and batteries are the two areas where one partner was on more papers than all other countries combined: China, on 66% of space papers against 43% for other countries, and 58% of battery papers against 46%. Energy and telecom are next closest (45% against 59%, and 49% against 63%), and energy is one of the areas where the policy itself wants pragmatic engagement with China.

So the second pillar has a broad base to build from: in most capability areas, Canada's research already reaches well beyond the two giants, which is the kind of spread the policy wants. To me, space and batteries are where new ties with other partners, alongside the ones Canada already has, would do the most to spread that weight.

**Assumptions and caveats.** Each area is a set of topics, a slice of the capability rather than all of it, and a paper counts in an area by its main topic. The areas overlap a little: 425 battery-management papers count in both batteries and transportation. Co-authorship isn't a formal partnership: many of these papers will be researchers in Canada writing with former colleagues or students. "Other countries" means every country except Canada, the US and China; Hong Kong, Macao and Taiwan are among them, as OpenAlex records them separately, and counting Hong Kong and Macao with China lowers the share with no US or Chinese co-author by at most 2.2 points. Defence research is mostly published outside the open literature, so the small defence studies count (50 papers) says little. As with anything involving China, this is what shows in the open scholarly record. How research security rules shape these ties is a separate question, which I looked at in an [earlier note on research security](https://kyledemes.com/notes/2026/research-security-and-collaboration/).

## Reach: where can research help with the policy's priority partners and shared challenges? {#reach}

In several places at once. Europe is already Canada's biggest research region and Horizon Europe offers a route to more, ties with Africa are among Canada's fastest-growing, and Canada's international assistance is credited on a steady stream of open research on shared challenges. India is the clearest gap.

**How I looked.** Partner shares come from the same counts as the first section. For international assistance, I counted articles from 2016 to 2025 that credit Global Affairs Canada, the International Development Research Centre (IDRC) or Grand Challenges Canada as a funder in OpenAlex. I also counted Canadian articles that credit Horizon Europe.

**What stands out.**

- **Europe.** The policy calls Europe "a cornerstone partner" and lists research among the things to build with it. A co-author from Europe and Central Asia, mostly the EU and the UK, is on 45% of Canada's internationally co-authored articles, while the region takes 12% of its goods exports. In July 2024 Canada joined Pillar II of Horizon Europe, the collaborative part of the EU's main research and innovation program, which gives Canadian researchers a route to EU funding for joint work with European partners. Canadian articles crediting Horizon Europe rose from 33 in 2021 to 1,041 in 2025, but the program only started in 2021, and US articles show the same rise, so it can't be credited to Canada joining. The policy doesn't mention Horizon Europe.
- **India.** The policy names India as a trusted partner and wants to deepen cooperation, including on innovation and talent mobility. Indian co-authors are on 2.3% of Canadian articles, up from 0.8% in 2010 but flat since 2023. With ties this small and flat, India looks like one of the clearer openings for research in the policy.
- **Africa.** The policy calls Africa of "growing economic, security, and geopolitical importance". African co-authors are on 4.6% of Canadian articles, up from 1.1% in 2010, one of Canada's fastest-growing research ties.
- **International assistance.** The policy keeps assistance focused on poverty reduction and on women and girls, and research is already part of how that works. Global Affairs Canada is credited on 1,496 articles from 2016 to 2025, between 116 and 197 a year since 2017 (141 in 2025). 85% are open access (probably a little high, since OpenAlex finds funder credits more easily in open papers) and 39% have an African co-author, and 56% have no Canadian institution on them at all: research by partners, with Canadian funding credited. The most common topics are maternal and child health, child nutrition and tuberculosis. IDRC, which the policy doesn't mention, is credited on about 600 articles a year (606 in 2025), 44% of them with African co-authors, and Grand Challenges Canada on 1,418 over the ten years.
- **The Arctic.** The policy calls the Arctic and the North "central to Canada's security, economic potential, and identity" but doesn't name the Nordic countries. In an [earlier note on Canada's Nordic ties](https://kyledemes.com/notes/2026/canada-nordic-research-ties/), Nordic co-authors were on 5.0% of Canadian articles in 2025, and on 16.4% of its Arctic and northern articles.

**Assumptions and caveats.** Funder credits come from acknowledgements, which OpenAlex captures more fully for recent papers and those with full text, so rising counts partly reflect better capture. The Canadian International Development Agency was merged into what is now Global Affairs Canada in 2013, so older work may be credited under its name. These are counts of articles, not money, and an article can credit several funders.

## So how does research support North Star? {#so-how-does-research-support-north-star}

To me, research is the part of Canada's international life that already looks most like what North Star is asking for. Trade still runs mostly south. Research doesn't: a US co-author is on 42% of Canada's international papers and a European one on 45%, and the share of Canadian articles with African, Gulf and Southeast Asian co-authors has grown three to five times since 2010. Much of it wasn't planned. Researchers built it one co-authored paper at a time.

Put against the policy, research brings three things. A head start on diversifying. Wide networks in most of the strategic capabilities, where Canada already works with many countries beyond the US and China, plus channels like Horizon Europe to build more. And a quiet part in shared challenges, through the open research that credits Global Affairs Canada and IDRC. The gaps are clear too: India, and space and batteries, the two capability areas where Canada's research leans more on one partner than on everyone else combined.

I can see why a foreign policy doesn't spend many words on research. It's written for trade, defence and diplomacy, and research ties mostly look after themselves. And the Virginia study suggests Canada doesn't have to choose between autonomy and openness.

I really do think research can carry a real share of this strategy, but I guess we'll see whether it gets asked to.

## What none of this can tell us {#what-none-of-this-can-tell-us}

- Whether any of these ties make Canada more resilient or more secure. Co-authorship counts relationships, not their value, depth or risk.
- Whether leaning on one partner is a problem in a given area. Some fields are concentrated because one country does much of the world's work in them, and co-authorship says nothing about who depends on whom.
- Whether the policy will change anything. It's brand new, and papers trail funding by years.
- Whether OpenAlex topics line up with what government means by each capability. They're a reasonable slice, not an official definition.
- Whether Canada is unusual. I didn't compare research and trade concentration for other countries.

## How I did it {#how-i-did-it}

**Data.** OpenAlex, pulled through its API on 18 December 2026. Research articles only, with at least one Canadian institution. A paper counts for every country on it (whole counting); Hong Kong, Macao and Taiwan are separate from China. Regions follow Global Affairs Canada's trade reporting. Capability areas are sets of OpenAlex topics and subfields, listed in the data folder. In the capability areas, other countries means any country except Canada, the US and China. Region shares count a paper for every region with a co-author on it. Funders are matched by OpenAlex funder IDs.

**Trade.** Global Affairs Canada, Office of the Chief Economist, [Highlights of Canada's merchandise trade performance, 2025 Update](https://international.canada.ca/en/global-affairs/corporate/reports/chief-economist/annual/2025) (Statistics Canada data, customs basis).

**Check it yourself.** Canada's 2025 research articles by co-author country (the first row, Canada, is the total), straight from the API: [api.openalex.org](https://api.openalex.org/works?filter=type:article,publication_year:2025,institutions.country_code:CA&group_by=institutions.country_code).

**Data and code.** Scripts, results and a list of where every number comes from are in the [data folder](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-canada-north-star).
