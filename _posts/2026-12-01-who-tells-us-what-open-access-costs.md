---
layout: post
title: "Who tells us what open access actually costs?"
date: 2026-12-01 09:00:00 -0700
tags: [open-access]
image: /data/2026-openapc-uptake/figures/2-coverage-by-country.png
image_alt: "Bar chart: institutions in Finland reported 48% of Finland's 2023 gold and hybrid articles to OpenAPC, and Germany, Switzerland and Austria about 30%, while 12 of the 20 biggest producers, including China, the UK and India, reported none"
image_in_post: false
excerpt: "OpenAPC records what institutions actually paid to publish open access articles. It covers about 1 in 24 gold and hybrid articles, almost all reported from Europe, and Canada barely appears. Where fees are reported, many land well above or below the list price."
---

## The short version

- OpenAPC holds what 489 institutions and funders paid to publish 273,181 open access articles (€569M). It also lists 264,356 articles published open access under agreements, most of them with no per-article cost.
- That covers about 1 in 24 gold and hybrid articles published in 2023, and about 1 in 55 with a price. Coverage reaches about 30% to 48% in Finland, Germany, Switzerland and Austria, while 12 of the 20 biggest producers report nothing.
- At the institutions that report, the middle fee paid for 2021 to 2025 was 97% of the list price OpenAlex holds, but only 44% of fees came within 10% of it. Before 2019 OpenAlex holds only the latest list price, and fees paid back then were about two-thirds of it, mostly because prices have risen since.
- Canada is nearly absent: one national deal's article list and two university funds that have since closed. CRKN refuses NDAs and posts the total fee in the licences it publishes, but what each member pays, and the article reports publishers send it, stay internal. Most APCs are paid by researchers, often from grants, and no one adds them up nationally.
- OpenAlex already uses the OpenAPC figure as the fee paid for almost all of these articles (271,110). If your library or funder pays publication fees, [sending them to OpenAPC](https://github.com/OpenAPC/openapc-de/wiki/Data-Submission-Handout) swaps an estimate for what was actually paid, in both places.

## What OpenAPC is, and why paid fees matter

[OpenAPC](https://openapc.net/) is an open dataset of what universities and funders actually paid to publish open access articles, one row per article. It is run from Bielefeld University Library and has collected data since 2014, released under an open database licence. As of its 26 November 2026 update it holds **273,181 articles** whose fee was paid article by article, **€569M** in total, reported by **489 institutions and funders** ([OpenAPC on GitHub](https://github.com/OpenAPC/openapc-de)). A second file lists 268,575 articles under open access agreements (4,219 of them where the author opted out of open access), and only 25,219 carry a per-article cost. OpenAPC's own headline, 298,400 articles and €629M, adds those 25,219 to the first file.

The price a journal advertises and the fee an institution pays are not the same thing. The paid figure can include VAT (OpenAPC's amounts do), membership or agreement discounts, waivers, currency swings and price changes between submission and invoice. List prices are what most of us have to go on.

That gap matters for OpenAlex too. Its [`apc_paid` field](https://help.openalex.org/data/works/attributes/#apc_paid) uses the OpenAPC figure for an article when there is one, and falls back to the journal's list price (`apc_list`) for gold and hybrid articles when there isn't. So every fee an institution reports to OpenAPC swaps an estimate for what was actually paid in a dataset many people use to study publishing costs.

## Who reports to OpenAPC?

**How I looked.** I counted every article in OpenAPC's two article files: fees paid article by article, and articles published under open access agreements. Each article is counted by OpenAPC's year and the country of the institution that reported it. Agreement articles where the author opted out of open access are left out.

**What stands out.**

- **Reporting has grown, with a dip around 2020.** 104 institutions sent fees for 2014 and 305 for 2024. Counting institutions named on agreement lists, 512 appear for 2024.
- **It is a European habit, led by Germany.** For 2020 to 2024, 95% of the articles in OpenAPC came from European institutions. German institutions alone account for 131,676, 40% of the total and more than the next four countries combined.
- **Most of what arrives now has no per-article cost.** For 2024, 21,844 articles came with a fee paid by the article. Another 61,074 came through open access agreements, and only 8,735 of those carry a per-article cost. The rest are paid for through the agreement as a whole.
- **Hybrid fees look to be moving into agreements.** Among the 98 institutions that sent fees for both 2014 to 2016 and 2022 to 2024, hybrid articles fell from 22% of their fee-paid articles in 2014 to 11% in 2024. The overall drop, from 56% to 13%, is bigger mainly because UK reports, which were heavy on hybrid, stop in 2019.
- **Outside Europe it is thin.** The Gates Foundation is the main US reporter (12,407 articles, 2015 to 2024). Canada shows up only through one agreement list, which names 89 institutions from 2021, with no per-article costs.
- **The UK stopped in 2019.** UK universities and Wellcome reported 53,452 fee-paid articles up to 2019, most of them passed on by Jisc and Wellcome. Then the reports stop.

![Stacked bar chart, 2010 to 2024: articles reported to OpenAPC each year, split into fees paid by the article, agreement articles with a per-article cost, and agreement articles with no per-article cost. Agreement articles with no cost grow from 2015 and make up 63% of the 82,918 articles reported for 2024.](/data/2026-openapc-uptake/figures/1-reporting-by-year.png)
<p class="figure-source">Source: OpenAPC apc_de.csv and transformative_agreements.csv (commit fb5cb04, downloaded 29 Nov 2026) · scripts/01_openapc_counts.py, results/reporting_by_year.csv</p>

| Country | Institutions in OpenAPC (of those, sent any price) | Articles with a fee paid by the article | Articles under agreements |
| --- | --- | --- | --- |
| Germany | 151 (147) | 49,163 | 82,513 |
| Switzerland | 52 (19) | 9,877 | 30,829 |
| Finland | 48 (29) | 8,723 | 21,745 |
| France | 112 (111) | 25,175 | 3,425 |
| Austria | 49 (5) | 3,151 | 21,810 |
| Sweden | 39 (28) | 11,580 | 3,962 |
| Italy | 9 (8) | 5,436 | 4,395 |
| Spain | 3 (2) | 2,774 | 6,786 |
| Ireland | 17 (0) | 0 | 9,216 |
| United States | 3 (3) | 7,855 | 0 |
| Canada | 89 (0) | 0 | 7,797 |
| Czech Republic | 2 (2) | 2,726 | 819 |
| Netherlands | 2 (2) | 3,008 | 0 |
| Qatar | 1 (1) | 1,685 | 467 |
| Hungary | 1 (1) | 1,687 | 236 |
| Belgium | 1 (1) | 1,119 | 0 |

*Articles OpenAPC records for 2020 to 2024, by the reporting institution's country. "Institutions in OpenAPC" includes those named only on an agreement list; "sent any price" counts those with at least one fee or per-article cost. Agreement articles where the author opted out of open access, and Liechtenstein (35 agreement articles), left out.*

**Assumptions and caveats.**

- OpenAPC's year is the year the fee was paid, or for agreement articles the licence year they fall under. That is usually, but not always, the publication year.
- Recent years are still filling in. 2025 has about half as many articles as 2024, likely because reports arrive a year or more after the fact.
- "Institutions" includes funders (Gates, Wellcome, the Austrian and Swiss science funds). Some send data through a national body, such as Jisc in the UK or Sweden's National Library, but each article is counted under the institution that paid.

## How much of the gold and hybrid record does OpenAPC cover?

**How I looked.** I matched both OpenAPC files to OpenAlex by DOI (99.7% of rows found) and counted the distinct articles OpenAlex calls gold or hybrid open access, by publication year. I compared that with all gold and hybrid articles in OpenAlex for the same year: overall; for each country, counting articles its own institutions reported that have an author there; and for each reporting institution, counting the articles it reported where it is the corresponding author's institution.

**What stands out.**

- **About 1 in 24 gold and hybrid articles is in OpenAPC, and about 1 in 55 has a price.** Of 1.58M gold and hybrid articles published in 2023, 64,883 appear in OpenAPC and 28,909 carry a price.
- **The priced share is shrinking.** Leaving out UK reports, which stop in 2019, it peaked at 2.4% of 2020 articles and was 1.8% for 2023, as output grew and reports moved to agreement lists.
- **Where institutions report, coverage is real.** Institutions in Finland reported 48% of Finland's 2023 gold and hybrid articles. In Germany, Switzerland and Austria it was about 30%, in Ireland 24% and in France 13%.
- **Most of the biggest producers report nothing.** In 12 of the 20 countries with the most gold and hybrid articles, no institution reported any 2023 articles, including China, the UK, India, Japan, Australia and Brazil. Their articles turn up only when a co-author's institution elsewhere reports them: 4% of the UK's, and under 3% for each of the others. US institutions reported 0.4% of US articles, all through the Gates Foundation. Canada is at 3.3%, all from one agreement list with no per-article cost.
- **Reporting institutions don't send everything either.** Take the 215 institutions outside Canada that reported 2023 articles and were the corresponding author's institution on at least 100 gold or hybrid articles that year. For the middle one, about 4 in 10 of those articles are in OpenAPC (41%). The middle German reporter is at 51%, Finnish 68%, Swiss 47% and French 9%. The 40 Canadian institutions appear only through the Sage agreement list, at 5%.

![Bar chart of 15 countries: share of each country's 2023 gold and hybrid articles reported to OpenAPC by its own institutions. Finland 48%; Germany 30%; Switzerland and Austria 29%; Ireland 24%; France 13%; Canada 3.3%; United States 0.4%. China, Indonesia, the UK, India, Australia, Japan, South Korea, Brazil, Saudi Arabia, Russia, Egypt and Poland have no institution reporting.](/data/2026-openapc-uptake/figures/2-coverage-by-country.png)
<p class="figure-source">Source: OpenAPC (commit fb5cb04) matched to OpenAlex by DOI; OpenAlex gold and hybrid articles by author country and author countries per article, pulled 1 Dec 2026 · scripts/09_coverage.py</p>

**Assumptions and caveats.**

- The country base counts an article for every country with an author on it, and a country's institutions won't have paid for all of those, so the shares understate how much of what each country paid for is covered. Funders also report articles with no author in their country: more than a third of the Gates Foundation's 2023 articles have no US author, and those are left out of the US figure.
- OpenAlex has a corresponding institution for 84% of 2023 gold and hybrid articles, and institutions sometimes pay for articles where their author isn't the corresponding one, which the institution figures leave out.
- Not every gold or hybrid article had a fee: some hybrid articles were opened for free, and agreement articles have no per-article invoice. About 10% of OpenAPC rows are left out of both sides: mostly reviews and editorials, plus articles OpenAlex calls diamond, green, bronze or closed, and 0.3% not found.
- 2024 and 2025 are still filling in, so I lean on 2023.

## Why so little from Canada?

**How I looked.** I checked what Canadian data sits in OpenAPC and what the [Canadian Research Knowledge Network](https://www.crkn-rcdr.ca/) (CRKN), which negotiates national licences for Canadian universities, makes public: its principles, signed licences, model licence and annual reports. For comparison, I looked at what peer national consortia publish.

**What stands out.**

- **OpenAPC holds one Canadian deal and two university funds.** All 8,308 Canadian agreement articles in OpenAPC come from CRKN's Sage deal (2021 to 2025), with no cost attached. CRKN [reports](https://annualreport.crkn-rcdr.ca/2026-year-in-review/) 19,753 open access articles under its deals in 2025 across eight publishers; only Sage's show up. For fees paid by the article, the University of Calgary's open access fund sent 929 articles (2008 to 2016). York University's fund sent a list of about 220 articles (2009 to 2018) in 2018. It sits in [OpenAPC's repository](https://github.com/OpenAPC/openapc-de/tree/master/data/yorku) but never made it into the main dataset: OpenAPC asked for a corrected file without duplicates, and none came.
- **CRKN isn't hiding behind confidentiality clauses.** Its [2026 negotiation principles](https://www.crkn-rcdr.ca/sites/default/files/2026-01/NegotiationPrinciples2026.pdf) say "We make all license agreements publicly available and reject non-disclosure clauses." The signed licences it posts carry the total fee: US$109.8M for [Elsevier 2024 to 2026](https://www.crkn-rcdr.ca/sites/default/files/2024-04/CRKN-Elsevier_2024-2026_License%20Amendment_2024-03-28_red.pdf), for example. When it renewed with Elsevier in 2021 it [announced](https://www.crkn-rcdr.ca/en/crkn-meets-bold-negotiation-objectives-elsevier-renewal) a "total contract value of US$95.5 million" and "No confidentiality or non-disclosure clause".
- **What stays inside is the breakdown.** Each licence puts members' fees in an attached spreadsheet, which isn't in the public copies, and CRKN's licensing reports are for members only. Only one posted licence (IOP, 2025 to 2027) gives separate reading and publishing fees. CRKN's [2025 open access model licence](https://www.crkn-rcdr.ca/sites/default/files/2025-04/CRKN%20OA%20Model%20License%202025%20FINAL%20EN.pdf) asks publishers to report each open access article to CRKN, including its "List price, discount and final prices". Signed licences vary: Sage's asks for prices on gold articles only, and Wiley's for none. What CRKN publishes instead is "APC cost avoidance": [US$50.2M in 2025](https://www.crkn-rcdr.ca/en/crkn-licensing-back-basics) across its Sage, Wiley and Elsevier deals, worked out from list prices (an average of US$3,760 an article), not from money paid.
- **So the article data exists; it just isn't shared at the level OpenAPC collects.** The per-article reports CRKN already receives are what OpenAPC's agreements file takes, and the Sage list shows it can be done.
- **Some peers go a step further.** Germany's [DEAL](https://deal-konsortium.de/en/agreements/wiley) publishes a fee per article. Finland's FinELib puts each institution's fee in its [Elsevier contract](https://extra.kansalliskirjasto.fi/finelib_julkinen/Elsevier/FinELib_Elsevier_SD_%20Freedom_2024-2025_redacted.pdf). Sweden's National Library [publishes costs](https://web.archive.org/web/20260608085106/https://www.kb.se/for-bibliotekssektorn/eng/open-science/open-access/costs-of-scholarly-publishing.html) by university and publisher and [sends data to OpenAPC](https://openapc.github.io/general/openapc/2025/04/25/sweden/). On refusing NDAs and posting licences, CRKN is level with them.
- **Most Canadian APCs are paid by researchers, often from grants, and no one adds them up nationally.** The federal research agencies say they "do not currently track how much money is spent on APCs" ([2024 report](https://science.gc.ca/site/science/en/interagency-research-funding/policies-and-guidelines/open-access/what-we-heard-report-engagements-review-tri-agency-open-access-policy-publications-2024)). The revised policy that takes effect in January 2027 keeps APCs as an [eligible grant cost](https://science.gc.ca/site/science/en/interagency-research-funding/policies-and-guidelines/open-access/guidance-and-frequently-asked-questions-2026-tri-agency-open-access-policy-publications). It will report on how many articles are open, not on what they cost. A uOttawa working group [put it plainly](https://www.uottawa.ca/library/sites/g/files/bhrskd381/files/2024-03/open-science-working-group-meeting-4.pdf): "uOttawa, like most institutions, does not track APCs."
- **Library funds that paid fees are closing.** Calgary's library now [says](https://libanswers.ucalgary.ca/faq/201620) it "does not pay article processing charges" for authors. York's fund [ended in 2023](https://www.library.yorku.ca/web/research-learn/research/oapublishing/oafundrequest/), and uOttawa's, which paid over $1.8M in fees, ["has since ceased"](https://www.uottawa.ca/library/scholarly-communication/uottawa-initiatives/history-financial-support). [Memorial's](https://library.mun.ca/news/UpdateOAAuthorFund.html) closed in 2025 and [Mount Royal's](https://library.mtroyal.ca/open/publishing) in September 2026. Funds like these are the natural reporters to OpenAPC.
- **Canada's research libraries backed cost transparency, then went quiet.** The [Canadian Association of Research Libraries](https://www.carl-abrc.ca/) (CARL) set a goal in its [2017 roadmap](https://www.carl-abrc.ca/wp-content/uploads/2017/03/CARL_ScholComm_Roadmap_EN.pdf) to "Publish and share subscription fees and licensing details". Member libraries released their CRKN subscription costs in 2018, 2019 and 2021, and nothing since. In a [2020 report](https://www.carl-abrc.ca/wp-content/uploads/2020/07/CARL_open_investments_report_July2020.pdf), CARL said "Better national tracking of these funds is needed". It added that CARL, CRKN and the agencies had started working together to collect better information on APC spending. I couldn't find what came of that.
- **I couldn't find a plan either way.** Nothing on CRKN's site mentions OpenAPC. Its 2026 negotiation principles are about licences and NDAs, but its standing [licensing principles](https://www.crkn-rcdr.ca/en/crkn-licensing-principles) go further: they promise to "transparently demonstrate the breakdown of fees for participating CRKN members". They don't say whether that breakdown is public, and the member spreadsheets aren't. That looks more like a step few have pushed for than a decision to keep things quiet. With CRKN negotiating with all five big publishers this year, it could be a good moment to ask.

**Assumptions and caveats.**

- This draws only on public pages. Members can see more, and CRKN may already share per-member costs internally.
- It's not clear whether Sage or CRKN supplied the Sage article list; OpenAPC added it in spring 2025 without a note.
- Under read-and-publish deals there is often no separate per-article charge, so the "final price" per article is partly a matter of how the publishing share of the fee gets split.

## Does the list price match what was paid?

**How I looked.** For each fee-paid article in OpenAPC that is also in OpenAlex (271,736 of 273,181, including 615 OpenAlex holds under a merged DOI), I put the fee paid next to OpenAlex's list price for that article (`apc_list`). OpenAPC reports in euros. List prices in other currencies were converted from their own currency at the European Central Bank's average rate for the year of payment. OpenAlex has a list price for each year only from 2019, so I also note whether an article's list price is for its own publication year. A fee counts as "close" when it is within 10% of the list price.

**What stands out.**

- **On average, recent list prices are close.** At the institutions that report, the middle fee paid for 2021 to 2025 was 97% of the list price. Across 112,108 articles, they paid €254M against €271M listed, about 6% less.
- **Article by article, they often are not.** Only 44% of those fees came within 10% of the list price. 36% were more than 10% below it and 20% more than 10% above. Tax explains some of that, but even the Gates Foundation, which pays no VAT, came within 10% only 67% of the time.
- **It depends a lot on the publisher.** At Springer Nature, 58% of fees were close to list, and at PLOS 56%. At MDPI, 48% were more than 10% below list. Fees at BMJ, Copernicus and Taylor & Francis look high, but OpenAlex holds no year-by-year prices for their journals, so the gap may say more about the list price than the fee.
- **Before 2019, OpenAlex only has the latest price.** Its year-by-year list prices start in 2019, so older articles carry the latest price it holds. For articles published 2012 to 2018, the fees actually paid were typically 66% of that, which mostly reflects how much prices have risen since. From 2019, OpenAlex has a price for the right year for 81% of these articles, and most of the gap closes.
- **Some gaps only paid data can fill.** OpenAlex has no list price for 25% of the hybrid articles in OpenAPC. It also labels 3,165 of these fee-paid articles diamond (free to publish), mostly because it has no fee on record for the journal, though the middle fee paid on them was €829. And 615 articles OpenAlex holds under a merged DOI (a preprint folded into its article, say) don't pick up the OpenAPC fee at all.

![Dot chart by publication year, 2012 to 2025: the middle fee paid as a share of OpenAlex's list price. 60% to 69% for 2012 to 2018, when OpenAlex holds only the latest price; 91% to 101% from 2019, when it holds that year's price for most journals.](/data/2026-openapc-uptake/figures/3-paid-vs-list-by-year.png)
<p class="figure-source">Source: OpenAPC apc_de.csv (commit fb5cb04) matched to OpenAlex apc_list, 246,893 articles published 2012 to 2025 with both; OpenAlex pulled 1 Dec 2026 · scripts/08_paid_vs_list.py</p>

![Dot chart of the 12 publishers with the most fee-paid articles, 2021 to 2025: the middle fee paid as a share of list price, and the share of fees within 10% of list. Springer Nature (58%), PLOS (56%) and Oxford University Press (50%) are highest; BMJ (27%) and Copernicus (28%) are lowest, and OpenAlex holds no year-by-year prices for them or for Taylor & Francis.](/data/2026-openapc-uptake/figures/4-paid-vs-list-by-publisher.png)
<p class="figure-source">Source: OpenAPC apc_de.csv (commit fb5cb04) matched to OpenAlex apc_list, 112,108 articles paid 2021 to 2025; OpenAlex pulled 1 Dec 2026 · scripts/08_paid_vs_list.py</p>

**Assumptions and caveats.**

- OpenAPC amounts include VAT when the institution paid it; list prices don't. VAT shows up unevenly: many German fees above list sit right at list plus 19%, while French, Swedish and Finnish fees rarely do. So some of the "paid more" is tax, and fees from different countries aren't quite like for like.
- "Paid less" can be a discount, a membership deal, a waiver, or a price change between submission and invoice. The data can't tell these apart.
- Currency adds a little noise. Many list prices are in Swiss francs (MDPI), US dollars or pounds, and where a publisher sets its own euro price it can differ by a few percent from the converted one.
- The institutions that report are not a random sample: mostly European, many with publisher deals. Fees paid elsewhere may sit closer to, or further from, list.

## What none of this can tell us

- **Whether reporters pay more or less than everyone else.** Most OpenAPC reporters are European libraries with central funds and publisher deals. Their fees may look nothing like a lab paying from a grant in the US or China.
- **What an agreement article really costs.** Most agreement lists carry no per-article price. OpenAPC also holds what 143 institutions, all but one in Germany, paid under 91 agreements, but turning those into a cost per article is a different exercise.
- **Why any one fee differs from list.** A discount, a waiver, VAT, an exchange rate and a wrong list price in OpenAlex all look the same in this data.
- **Whether the drop in priced reports is a choice.** It could be institutions deciding prices don't matter under agreements, or simply that agreements don't produce per-article invoices to report.
- **What was paid for everything that's never reported,** which is most articles.

## How I did it

- **OpenAPC.** The fee file (`apc_de.csv`, 273,181 articles), the agreements file (`transformative_agreements.csv`, 268,575 articles) and the institutions list, from the [OpenAPC repository](https://github.com/OpenAPC/openapc-de) as downloaded on 29 November 2026 (commit fb5cb04: last updated 26 November for fees, 27 November for agreements). Years are OpenAPC's `period` (year paid, or licence year for agreements) for reporting counts and OpenAlex's publication year for coverage.
- **OpenAlex.** Every OpenAPC DOI looked up in the OpenAlex API on 1 December 2026 for its list price (`apc_list`), `apc_paid`, open access status, type, year, journal and publisher, along with journals' list prices, author countries and corresponding institutions for the 2023 articles. DOIs still missing were then looked up one by one (OpenAlex follows merges, so it can return the work under another DOI; I kept those only when the journal and year match). The bases come from OpenAlex counts of gold and hybrid articles by year, by author country and by corresponding institution, pulled the same day. OpenAlex changes nightly, and its fee data moved a lot around this time: an update released on 1 December filled in missing journal fees and moved many works from diamond to gold, so earlier pulls give somewhat different numbers. Reporting institutions were matched to OpenAlex by their ROR ID (761 of 781).
- **Currency.** List prices not in euros were converted from their own currency at the European Central Bank's [average rate](https://data.ecb.europa.eu/data/datasets/EXR/EXR.A.USD.EUR.SP00.A) for the year paid (2025's rate for 2026).
- **"Close to list"** means the fee paid was within 10% of the list price, either way.
- **Check it yourself.** One article where the two differ: [this 2013 article](https://api.openalex.org/works?filter=doi:10.3389/fpsyg.2013.00318&select=id,publication_year,apc_list,apc_paid) was paid €960 and carries today's list price of 3,150 Swiss francs. All [2023 gold and hybrid articles](https://api.openalex.org/works?filter=type:article,oa_status:gold%7Chybrid,publication_year:2023&group_by=oa_status) in OpenAlex (1.58 million when I pulled them; the count drifts as OpenAlex updates).
- **Data and code:** [kyledemes-site/data/2026-openapc-uptake](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-openapc-uptake) (aggregates and scripts; standard-library Python).
