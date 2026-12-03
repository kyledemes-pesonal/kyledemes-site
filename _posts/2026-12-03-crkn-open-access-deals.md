---
layout: post
title: "Did CRKN's open access deals change how Canada publishes?"
date: 2026-12-03 09:00:00 -0700
tags: [open-access]
image: /data/2026-crkn-transformative-agreements/figures/1-uptake.png
image_alt: "Line charts for eight publishers, 2014 to 2025: in each CRKN deal's first year, the share of Canadian-led papers published open jumped from 1 or 2 in 10 to between 6 and 8 in 10, while Springer Nature, with no CRKN deal, shows no jump"
image_in_post: false
excerpt: "Between 2021 and 2025 CRKN signed seven read-and-publish deals that pay the open access fee when a paper's corresponding author is at a Canadian university in the deal. Were the deals used? Yes, at once. Did Canadians publish more with those publishers? Mostly no. Did more Canadians become the corresponding author? Maybe a little, mostly at Wiley."
---

Between 2021 and 2025 the [Canadian Research Knowledge Network](https://www.crkn-rcdr.ca/) (CRKN) signed seven read-and-publish deals that pay the open access fee when a paper's corresponding author is at a Canadian university in the deal. Four questions, four charts, all raw percentages.

1. **Were the deals used?** Yes, at once. In each deal's first year, the share of Canadian-led papers published open jumped from 1 or 2 in 10 to between 6 and 8 in 10.
2. **Did Canadians publish more with those publishers?** Mostly no. Wiley is the one to watch: its share of Canadian-led papers rose from 8.4% to 10.1% in 2024 and 2025, a little above where it was in 2014 to 2016, while its share of US papers barely moved.
3. **Did more Canadians become the corresponding author?** Maybe a little, mostly at Wiley. At Wiley and Elsevier the Canadian share held while it slipped about 3 in 100 at publishers without a deal. Only Wiley's gap is bigger than the gaps between publishers that have no deal, and it comes to about 120 papers a year.
4. **Only at universities in the deal?** For open access, clearly: universities outside a deal published 9 to 29% open, against about 80% inside. Too few universities stayed out to test question 3 this way.

Data: OpenAlex API ([openalex.org](https://openalex.org)), pulled 1 Dec 2026: 1,266,620 articles and reviews with at least one author at a Canadian institution, 2014 to 2025 (2026 left out because the year isn't over). Deal start dates and which universities joined: CRKN licences, news releases and university library pages.

## 1. Were the deals used?

**In each deal's first year, Canadian-led papers went from mostly paywalled to mostly open.** Out of every 100 papers in the publisher's subscription journals, how many were published open access. Papers with at least one author at a Canadian institution, 2014–2025, split by where the corresponding author is.

![Eight small line charts, one per publisher, 2014 to 2025: the share of papers in subscription journals published open, for Canadian-led papers and for papers with a Canadian co-author and a corresponding author outside Canada. At SAGE, Cambridge, IOP, Wiley, Elsevier, Oxford and RSC the Canadian-led line jumps from 1 or 2 in 10 to between 6 and 8 in 10 in the deal's first year; Springer Nature, with no CRKN deal, shows no jump.](/data/2026-crkn-transformative-agreements/figures/1-uptake.png)
<p class="figure-source">Source: OpenAlex API, pulled 1 Dec 2026 · deal dates: CRKN licences · script: chart_data.py · numbers: results/chart_data.json</p>

Notes: Springer Nature has no CRKN deal and shows no jump. The orange line rises too, because other countries have their own deals with the same publishers; it jumps at Cambridge, IOP, Wiley and RSC. In a deal's first year some papers were still accepted under the old terms, so the first-year share understates use. Imprints the deals don't cover are left out (Mary Ann Liebert under SAGE, Hindawi under Wiley, Cell Press, KeAi and The Lancet under Elsevier). Years with fewer than 20 papers are left blank.

## 2. Did Canadians publish more with deal publishers?

**Mostly no. Wiley's share of Canadian-led papers rose from 8.4% to 10.1% after its deal, a little above where it was in 2014 to 2016.** Out of every 100 Canadian-led papers (all publishers), how many this publisher published, 2014–2025. US papers shown for comparison: the US has no national deals (some US universities have their own).

![Eight small line charts, 2014 to 2025, each on its own scale: each publisher's share of Canadian-led papers and of papers with a US author. Only at Wiley does the Canadian-led line rise after the deal while the US line stays flat: from 8.4% to 10.1% in 2024 and 2025.](/data/2026-crkn-transformative-agreements/figures/2-where.png)
<p class="figure-source">Source: OpenAlex API, pulled 1 Dec 2026 · script: chart_data.py · numbers: results/chart_data.json</p>

Notes: each panel has its own scale; read the axis. Every scale starts at 0. If a deal pulled Canadian papers toward a publisher, the blue line would rise after the dashed line while the orange line stays flat. That happens only at Wiley, and part of it may be how often corresponding authors are recorded: from 2022 to 2025 Wiley's share of Canadian papers with one recorded rose from 95% to 98%, while across all publishers it slipped from 87% to 85%. Counting every paper with a Canadian author, not just Canadian-led ones, Wiley's rise against the US is smaller (about 5%).

## 3. Did more Canadians become the corresponding author?

**Maybe a little: Canada's share held at Wiley and Elsevier while it slipped at publishers without a deal; only Wiley's gap stands out.** International papers (authors from 2 or more countries) with at least one Canadian author, in subscription journals: out of every 100 with a recorded corresponding author, how many had it at a Canadian institution only, 2014–2025. Papers with corresponding institutions both in Canada and abroad (about 1 in 6) are left out.

![Four small line charts, 2014 to 2025, for Wiley, Elsevier, SAGE and Cambridge: the share of international papers with a corresponding author in Canada, at the deal publisher and at Springer Nature, Taylor & Francis and ACS combined. Before and after each deal: Wiley 33% to 33%, no-deal publishers 34% to 31%; Elsevier 31% to 30%, against 33% to 31%; SAGE 43% to 42%, against 35% to 33%; Cambridge 41% to 46%, against 35% to 32%.](/data/2026-crkn-transformative-agreements/figures/3-corresponding.png)
<p class="figure-source">Source: OpenAlex API, pulled 1 Dec 2026 · script: chart_data.py</p>

Notes: the comparison uses the three publishers without a CRKN read-and-publish deal that record a corresponding author for at least 80% of these papers every year. Taylor & Francis and ACS give CRKN members small fee discounts, and a few universities and federal labs have their own deals with some of them; Springer Nature alone gives the same picture. Before and after = the 3 years before the deal and up to 3 years from its start. Within the same journals, Canada's share at the deal publisher moved, against the no-deal publishers: Wiley +3, Oxford +2, Elsevier +2 and SAGE +1 in 100. When a publisher without a deal is tested as if it had one, its share moves between 2 down and 2 up, so only Wiley stands out, and only just: about 120 of its roughly 4,200 such papers a year. Across all seven deals the gap is about 280 papers a year, beside about 16,900 Canadian-led papers published open under them. Cambridge (+7) also stands out, but it climbs back from a dip in 2020 and 2021. Oxford, IOP and RSC are in the table only: too few papers, or their corresponding-author records are patchy.

| Deal publisher | Start | Before | After | Deal publisher: % Canadian | No-deal publishers: % Canadian | Papers before | Papers after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wiley | 2023 | 2020–2022 | 2023–2025 | 32.9% → 32.6% | 34.1% → 31.1% | 12,036 | 12,471 |
| Elsevier | 2024 | 2021–2023 | 2024–2025 | 31% → 30% | 33.3% → 30.8% | 28,291 | 19,377 |
| SAGE | 2021 | 2018–2020 | 2021–2023 | 42.5% → 42% | 34.9% → 33.3% | 2,992 | 3,461 |
| Cambridge University Press | 2022 | 2019–2021 | 2022–2024 | 41.3% → 45.5% | 34.6% → 32.3% | 1,052 | 977 |
| Oxford University Press | 2024 | 2021–2023 | 2024–2025 | 32.7% → 31.9% | 33.3% → 30.8% | 3,639 | 2,642 |
| IOP Publishing | 2022 | 2019–2021 | 2022–2024 | 33% → 34.8% | 34.6% → 32.3% | 437 | 400 |
| Royal Society of Chemistry | 2025 | 2022–2024 | 2025 | 41.6% → 38.3% | 32.3% → 30.5% | 560 | 141 |

## 4. Only at universities in the deal?

**Universities outside a deal published 9 to 29% open; the typical university in the deal, about 80%.** Out of every 100 Canadian-led papers from the university in the publisher's subscription journals, how many were published open access, in the years the university was outside the deal.

![Bar chart of six universities in the years they were outside a deal: the share of their Canadian-led papers in the publisher's subscription journals published open was 20% at Memorial (Wiley), 24% at Saskatchewan (Wiley), 29% at Polytechnique (SAGE), 19% at Laval (IOP), 17% at Sherbrooke (Cambridge) and 9% at Regina (Cambridge), against 78% to 82% at the typical university in the deal.](/data/2026-crkn-transformative-agreements/figures/4-universities.png)
<p class="figure-source">Source: OpenAlex API, pulled 1 Dec 2026 · who joined: CRKN licence schedules and library pages · script: chart_data.py</p>

Notes: Laval has never been in IOP's deal (out through 2027). Saskatchewan joined Wiley's deal in 2025, and Sherbrooke and Regina joined Cambridge's in 2025. Laval (16 papers) and Regina (11) are small samples. Each paper counts once per university, with research institutes rolled up to their university. These universities are too few and too small to test question 3 (who corresponds) this way.

| University | Publisher | Years outside the deal | % open | Papers | Typical university in the deal: % open | Universities compared |
| --- | --- | --- | --- | --- | --- | --- |
| Memorial | Wiley | 2023-2025 | 20 | 165 | 82 | 62 |
| Saskatchewan | Wiley | 2023-2024 | 24 | 180 | 78 | 50 |
| Polytechnique Montréal | SAGE | 2021-2025 | 29 | 35 | 80 | 55 |
| Université Laval | IOP Publishing | 2022-2025 | 19 | 16 | 82 | 10 |
| Université de Sherbrooke | Cambridge University Press | 2022-2024 | 17 | 30 | 80 | 24 |
| University of Regina | Cambridge University Press | 2022-2024 | 9 | 11 | 80 | 24 |

## What none of this can tell us

- The papers counted as published open are hybrid papers in subscription journals, not necessarily paid by the deals.
- The corresponding-author shift is too small, and the universities outside a deal too few and small, to test whether it shows only at universities in the deal.
- Corresponding authors come from landing pages and PDFs; recording differs by publisher, year and open status, and keeps changing.
- A Canadian corresponding author in OpenAlex can be one author with a Canadian and a foreign affiliation; about 16% of international papers list corresponding institutions in both.
- Hybrid status depends on licence metadata; journal open access flags and publisher labels are as of the pull, applied to all years.
- RSC has one year since its deal, and its 2025 corresponding-author records dropped (from about 99% to 75% of international papers in subscription journals).

## How I did it

- **Canadian-led paper.** A paper with a corresponding author at an institution OpenAlex places in Canada. That is the author the deals can pay for, if their university takes part in the deal (hospitals, government labs and companies aren't covered).
- **Subscription journals.** Journals that aren't fully open access. Authors can pay to make one paper open ("hybrid"), and the deals pay that fee.
- **Deal start dates.** SAGE 2021, IOP Dec 2021 (shown from 2022), Cambridge 2022, Wiley Jan 2023, Elsevier 2024, Oxford 2024, RSC 2025. Universities join each deal separately; 45 to 73 joined each.
- **Gaps in the data.** OpenAlex records a corresponding author for about 80% of these papers. Percentages about corresponding authors count only papers where one is recorded. Open papers get one recorded more often than paywalled ones, which can make a deal look like it moved corresponding authors when it didn't; the checks behind question 3 allow for this.
- **Not covered.** Canadian Science Publishing's CRKN deal (2023) and PLOS's models also pay fees; they aren't charted here.
- **Data and code:** [kyledemes-site/data/2026-crkn-transformative-agreements](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-crkn-transformative-agreements) (aggregates and scripts; standard-library Python).
