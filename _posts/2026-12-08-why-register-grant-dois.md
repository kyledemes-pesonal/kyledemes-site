---
layout: post
title: "Why register grant DOIs? Checking the arguments against the data"
date: 2026-12-08 17:30:00 -0700
tags: [funding-data]
image: /data/2026-grant-doi-arguments/figures/1-grant-dois-in-acknowledgements.png
image_alt: "Bar chart of 16 funders' 2025-26 papers: grant DOIs appear in the acknowledgements of 41% at FWF, 39% at FCT and 32% at WWTF, and under 10% at the other 13"
image_in_post: false
excerpt: "Funders are told that grant DOIs will link papers to grants, end confusion between grant numbers and keep working when websites move. I checked each argument against OpenAlex and the DOI records themselves. Mostly, what does the work is the funder's own data."
---

More and more funders register a DOI for each grant, and they're encouraged to: grant DOIs are said to link papers to grants, end confusion between funders' numbers, make grants easier to cite, publish the funder's own record and keep working when websites move. I checked each of those claims against OpenAlex and against the grant DOI records themselves.

**Short version.**

- **Citing.** Researchers mostly don't put grant DOIs in their acknowledgements unless the funder pushes for it: 32% to 41% of papers at FWF, FCT and WWTF, under 10% everywhere else, and close to zero for Wellcome seven years in.
- **Linking.** Grant numbers already link 89% to 99% of cited grants to the right record at most funders. Cited DOIs link no better. Until a fix on 8 December, OpenAlex linked only 9% of cited WWTF grant DOIs to the right grant, because it didn't match a cited DOI to the grant record that carries it; now it links 92%, against 96% for WWTF's grant numbers. 99% of Crossref's own grant-to-paper links come from numbers.
- **Persistence.** Grant DOIs mostly work today (90% of those I could check reach a page showing the grant; about 1% reach a dead page, about the same as Crossref DOIs in general), because funders keep their pages up or forward old addresses. Where the pages go, the DOIs break: 241 at CFI.
- **Source of truth.** Checked against each funder's own data, about a quarter of grant DOI records had something substantive wrong or missing (a third counting format slips such as a missing currency), against 1.6% where the funders' own data was wrong, most of that one display glitch.
- **Collisions.** Some grant numbers are shared between funders, but papers name their funder, so it rarely matters. Numbers repeat inside a funder mainly at the US Department of Energy's user facilities, something DOE handles in its own systems, DOI or not.

Across all five, what does the work is the funder: unique numbers in its own systems, open grant data, and pages it keeps up. With those, the format of the identifier matters little to building the graph of who funded what. Without them, a DOI mainly helps by putting a grant list in the open where the funder publishes none of its own, and its records are only as good as what the funder deposits.

## Why are funders told to register grant DOIs? {#why-are-funders-told-to-register-grant-dois}

The case was first set out in full by [Crossref in December 2017](https://www.crossref.org/blog/global-persistent-identifiers-for-grants-awards-and-facilities/), and it has been repeated, with small changes, ever since. Looking across about 116 public documents, these seem to be the main arguments, with the number of documents making each one.

Five make a claim the data can test. Each has its own section below, headed with the same short name:

1. **[Citing](#citing)** (28 documents). One exact reference is easier for researchers to cite correctly than a long grant number, and it makes a grant citable like a paper.
2. **[Linking](#linking)** (33). A grant DOI lets a funder find the papers and data that came from each grant, even after it ends.
3. **[Persistence](#persistence)** (14). A DOI keeps working when a funder reorganizes or moves its website, where a bare grant number isn't a link at all.
4. **[Source of truth](#source-of-truth)** (23). Registering a DOI publishes the funder's own record of each grant in a standard, open form, so the funder becomes the source of truth.
5. **[Collisions](#collisions)** (28). Grant numbers collide between funders, and sometimes within one; a DOI is globally unique and carries its funder with it.

Eight more mostly follow from those, and I take them [together near the end](#what-about-the-other-arguments): connecting grants to people, institutions and other identifiers (23), less reporting for researchers (25), evaluation and compliance monitoring (25), transparency and research integrity (26), discoverability (15), publishers capturing grants at submission (19), policy and best practice (19), and low cost (12).

**How I looked.** I gathered public statements about why grant DOIs matter: registration agency blogs, guides and talks; funders' announcements and policies; national persistent identifier strategies; and papers and reports, dated 2013 to 7 December 2026. Each quote was checked against the source. I grouped the reasons into arguments and noted what evidence, if any, each source offered.

**What stands out.**

- Most of the case has been made by the people building the system: Crossref and DataCite, and funders writing on their own sites or as guests on Crossref's and DataCite's blogs. Some funders register them without a public rationale that I could find.
- The one real-world example offered comes from Wellcome in 2018, repeated by Europe PMC in 2020: grant number 207467 belongs to both Wellcome and the European Research Council. I come back to it [under Collisions](#collisions).
- Almost none of the arguments come with a measurement. The figures offered are mostly about how few grants get linked today, plus Crossref's 2022 count of colliding grant numbers and modelled savings, mostly for persistent identifiers in general. None of the documents offered a measurement for persistence, discoverability, integrity or checking grants at submission.
- People inside the effort are candid about the gaps. A [2022 Knowledge Exchange case study](https://strathprints.strath.ac.uk/85579/1/de_Castro_etal_2022_The_role_of_research_funders_in_the_consolidation_of_the_pid_landscape.pdf) granted that "the combination of funder name + full grant number will typically be unique". The Barcelona Declaration's working group on funding metadata, coordinated by staff at three funders, wrote in [May 2026](https://doi.org/10.5281/zenodo.20189998) of "a lack of clear and compelling value propositions for Grant DOIs and rich grant metadata", one of the barriers raised at a roundtable it held with Crossref. In a [2019 survey of 13 funders](https://doi.org/10.23640/07243.9149240.v1), grant DOIs ranked last of five developments.

**Assumptions and caveats.** These are the public arguments. Funders may have reasons they don't publish, such as their own reporting. One document often makes several arguments, so the counts overlap, and they measure how often an argument is made, not how strong it is.

## Citing: do researchers put the grant DOI in their acknowledgements? {#citing}

Mostly not, unless the funder tells them to. In 2025 and 2026, about 4 in 10 papers funded by FWF (Austria) and FCT (Portugal) carried a grant DOI in their acknowledgements, and 3 in 10 for WWTF (Vienna). For every other funder I looked at it was under 1 in 10, and for Wellcome, NWO (Netherlands), the EU, JST (Japan) and ANR (France) it was close to zero. Wellcome has registered grant DOIs since 2019.

![Bar chart of 16 funders' 2025-26 papers: grant DOIs appear in the acknowledgements of 41% at FWF, 39% at FCT and 32% at WWTF, under 10% at the other 13 and 0% at Wellcome, JST and ANR; 28% to 77% of papers identify the grant by DOI or real grant number](/data/2026-grant-doi-arguments/figures/1-grant-dois-in-acknowledgements.png)
<p class="figure-source">Source: OpenAlex full text (GROBID), random samples drawn 7 Dec 2026; script oa_summarise.py</p>

**How I looked.** For 16 funders that register grant DOIs, I took a random 100 research articles and reviews per year that OpenAlex links to the funder and holds full text for (2014, 2017, 2020 and every year from 2022 to 2026; 12,610 papers). I searched the acknowledgement and funding text for the funder's grant DOIs and for its real grant numbers near the funder's name. A real grant number is one on the funder's own grant list.

**What stands out.**

- The DOI shows up where the funder asks for it in so many words. FWF made it mandatory, replacing the number, at the end of November 2023. FCT told funded institutions it was essential two weeks later.
- The DOI mostly replaces the number rather than adding to it, except at FCT, where it's mostly added next to the number. At FWF and WWTF the share of papers citing a grant number fell from about 7 in 10 to 4 or 5 in 10, while the share that identify the grant one way or the other barely moved (FWF 68% before DOIs, 73% in 2025 and 2026; WWTF 74% and 77%, or 70% counting only DOIs WWTF has registered).
- Grant numbers did well without DOIs. Wellcome papers citing a correct grant number went from 38% (2014 and 2017) to 63% (2025 and 2026).
- Grant DOIs essentially never appear in reference lists.

**Assumptions and caveats.** Samples of about 200 papers per funder mean each share is give or take about 7 points. OpenAlex holds full text only for open access papers: 64% to 90% of each funder's papers, across all fields. Reweighting the samples to each funder's full mix of publishers moves the shares by 4 points or less. Some funders' grant lists are incomplete in earlier years (JST, Quebec's FRQ, the American Cancer Society, the American Heart Association), which understates their early number shares.

## Linking: do grant DOIs make it easier to link papers to grants? {#linking}

Not yet, and where they did worse, the cause was OpenAlex's matching rather than the DOIs. Until 8 December, when a paper cited a WWTF grant by its DOI, OpenAlex linked the paper to that grant 9% of the time; when it cited the number, 88% to 97% of the time. Most of that gap was ours: for 83% of the DOI citations OpenAlex did link the paper, but to an empty award named after the DOI text rather than to WWTF's grant record, which carries the same DOI. A fix that went live on 8 December matches them to that record, and cited WWTF DOIs now link 92% of the time, about as well as numbers. Crossref, which runs the larger of the two grant DOI systems, [reported in October 2025](https://www.crossref.org/blog/piecing-together-the-research-nexus-uncovering-relationships-with-open-funding-metadata/) that about 1% of the 250,163 grant-to-paper links it had found came from a grant DOI. The other 99% came from matching a grant number and its funder, and in [September 2026](https://www.crossref.org/blog/improving-how-funding-connects-to-research-outputs/) it said its next step would be matching grant numbers to registered grant DOIs.

![Line chart, 2014 to 2026, of the share of papers OpenAlex links to a real grant of their funder: WWTF reached about 84% by 2022, fell to 47% in 2025 and 2026 before OpenAlex's 8 December fix and is 72% after it; FWF slid from about 90% to 77% and the EU, which registers no grant DOIs, from 70% in 2022 to 51% in 2026](/data/2026-grant-doi-arguments/figures/2-openalex-links-by-year.png)
<p class="figure-source">Source: OpenAlex API, random samples drawn 7 Dec 2026 (before the fix) and 8 Dec 2026 (after); script oa_award_links.py</p>

**How I looked.** For each grant cited by a registered DOI in the acknowledgements of the 12,610 sampled papers, and each real grant number in papers that cite no DOI, I checked whether OpenAlex links the paper to that grant's record, on 7 December and again on 8 December. For each funder I also tracked the share of its papers that OpenAlex links to one of its real grants, year by year, in samples of 600 papers.

**What stands out.**

- Grant numbers link reliably: for 11 of 16 funders, 89% to 99% of cited numbers end up on the right grant record, and for the other five (the Human Frontier Science Program, the EU, the US Department of Energy, JST, FRQ) 74% to 85%.
- Before the fix, grant DOIs linked well for FCT (94%) and FWF (86%) but badly for WWTF (9%), FRQ (19%) and Templeton World Charity Foundation (27%). The difference was in OpenAlex's matching, not the DOIs. OpenAlex read FWF's and FCT's DOIs back into grant numbers, which works because the part after the prefix is the number itself (10.55776/P34188 is grant P34188). There was no such rule for WWTF, FRQ or Templeton, and WWTF's and Templeton's DOIs don't spell the number anyway (10.47379/ict25032 is grant ICT25-032), so their DOIs became new, empty awards named after the DOI text. OpenAlex now matches a cited DOI to the DOI on the funder's own grant record. On 8 December, cited DOIs linked for 95% of FCT's citations, 93% of FWF's and 92% of WWTF's, though most FCT papers that cite the DOI also give the number. FRQ's are still at 19%, because its grants reach OpenAlex only as DOI records, which the fix doesn't use yet, and Templeton's are at 36%.
- That match needs two sources. Wellcome's open grant data and WWTF's downloadable project list give each grant by its number with no DOI (WWTF shows the DOI only on each project's own page), so OpenAlex adds the DOIs from the funders' records at Crossref. When a funder's downloadable grant data leaves out the DOI it asks researchers to cite, anyone linking papers to grants has to collect both and join them.
- The effect showed up in WWTF's numbers (chart above). OpenAlex links almost 9 in 10 WWTF papers to some WWTF award, but before the fix the share linked to a real WWTF grant fell from 84% in 2022 to under half in 2025 and 2026, as more of the links went to empty awards made from DOI text. Now it's 72%. Some of what's left is papers linked only to an award named after WWTF's bare DOI prefix (10.47379). The rest looks like a lag that shows up at every funder, DOIs or not: the EU's share fell from 70% in 2022 to 51% in 2026, and FWF's smaller slide is mostly papers with no FWF award at all.
- Long identifiers break across lines, and text matching has to join them back up. In the full text, 18% of the registered FCT grant DOIs cited and 8% of FWF's are split by a line break, which shows up as a space (10.54499/UIDB/ 50020/2020). Long grant numbers break too: OpenAlex links 81% of real grant numbers split across a line, against 93% of those written in one piece. Joined back up, 3% to 4% of the grant DOIs cited for FCT and FWF still match no registered DOI, and about a quarter of WWTF's, mostly DOIs built from a real grant number that WWTF never registered.

**Assumptions and caveats.** Several funders had fewer than 25 DOI citations in the sample, so their linking rates are rough. A citation counts as linked if OpenAlex links the paper to that grant by any route, so a paper that gives both the DOI and the number counts for the DOI too. This tests OpenAlex's own linking of papers, not datasets or other aggregators. The linking gap was a fixable bug, not a property of DOIs, and most of it is now fixed. The point it makes is about any new kind of identifier: every system downstream has to learn to handle it, while grant numbers already work.

## Persistence: do grant DOIs keep working when funders' websites change? {#persistence}

Mostly they work today, but the funder's own website is what keeps them working. Of the sampled grant DOIs a website let me check, 90% led to a page showing the grant and about 1% to a dead page. Where a page had moved, the funder's site was forwarding the old address, which would keep any ordinary link working too. Where the page is gone, the DOI broke with it. A grant number doesn't point to a web page at all: it keeps identifying the grant for as long as the funder keeps its records, which is the same condition a DOI's landing page depends on.

**How I looked.** I took a random 40 grant DOIs from each registrant (all of them where there were fewer), 1,966 DOIs from 73 registrants, and on 8 December 2026 followed each one from doi.org to the page it lands on. I counted the page as showing the grant if its text carried the grant's number or title. I also asked the DOI system for the web address each DOI stores and compared it with where the DOI ended up. For CFI, I had checked in early December the pages of every grant DOI that didn't match CFI's own list of funded projects.

**What stands out.**

- Most work today. Of the 1,734 DOIs whose website answered, 90% led to a page showing the grant, 9% to a page that loads but where I couldn't confirm the grant (search pages, PDFs, pages drawn by JavaScript), and 1.2% (20 DOIs at 10 registrants) to a dead page.
- That's about the same as DOIs in general. The same check on a random 1,500 Crossref DOIs found 1.2% led to a missing page, counting sites that blocked the check as working and leaving out server errors; counted the same way, grant DOIs came to 1.0%. Crossref's own check of 5,000 DOIs in 2024 found [about 3% didn't load](https://www.crossref.org/blog/what-do-we-know-about-dois/).
- The dead pages are the funder's pages gone. 6 of the 40 sampled James S. McDonnell Foundation DOIs lead nowhere, all of them for grants from 1987 to 1996. Others are recent ANR and EU grants with no page, and projects removed from a funder's site.
- At the Canada Foundation for Innovation (CFI), 241 grant DOIs, describing C$74.8 million in grants, lead to pages that no longer exist. None of these grants is in CFI's own published list of funded projects either.
- Where a site moved, the funder's forwarding did the work. 154 of the 1,734 DOIs (9%), at 12 registrants, still store an address the funder no longer uses, and 150 of them work only because the old address forwards to the new one. FRQ moved its whole grants site to a new web address; Templeton World Charity Foundation, the Chan Zuckerberg Initiative, the Australian Research Data Commons and the Simons Foundation reorganized theirs.
- Another 619 (36%) point at a forwarding service in proposalCENTRAL, the grant management system many health charities use, which sends the DOI on to the grant's current page.
- What a DOI does keep when the page goes is its record at Crossref or DataCite: the 241 CFI DOIs still describe their grants. That record is only as good as what was deposited (see the source-of-truth section).

**Assumptions and caveats.** 12% of the sampled DOIs landed on sites that blocked an automated check (Wellcome's grant pages on Europe PMC, the Moore Foundation and some others), so I can't say whether those work. A page drawn by JavaScript can show the grant without my check seeing it. A check today says nothing about twenty years from now, which is the time scale the persistence argument is about. Publishers' sites blocked far more of the general Crossref sample (37%) than funders' sites did (12%), so the comparison above counts blocked pages as working in both.

## Source of truth: is the DOI record more reliable than the funder's own data? {#source-of-truth}

Not by this measure. Taking each funder's own open grant data as the reference, the DOI record is nearly always the side that's wrong or missing something. Across 271,495 grant DOIs from 71 registrants, 88,129 (32%) had at least one field that was wrong or missing in the DOI record, against 4,268 (1.6%) where the funder's own data was wrong, nearly all of those one display glitch at one funder. DOI records also tend to carry less.

**How I looked.** In early December I compared every grant DOI record in Crossref and DataCite, field by field, with what each funder publishes about the same grant on its own website or open data. Where they differed, I checked which side was wrong against the funder's live pages and the original deposit. I also counted which fields the DOI records carry, and compared that with a random 200 grants per funder from the funder's own open data, as loaded into OpenAlex.

**What stands out.**

- 63 of the 71 registrants had at least one error in their DOI records. Leaving out format issues (a missing currency, a publication year that differs from the award year, markup in a description), 62,148 records (23%) still had a substantive error, at 61 registrants.
- Some errors look like a copy step gone wrong: ROR ids counting up by one down a spreadsheet, award amounts rising by $1 a row, running totals filed as the grant amount, project leads filed as plain investigators (11,883 grants at one funder), "&" turned into "and" ("RandD").
- 27,565 DOI records were out of date (17,228 of them on top of the errors above): the funder had changed the grant in its own system and the DOI record hadn't followed.
- DOI records are thinner. Across all 271,515 grant DOIs, 58% give an amount with its currency, 52% name an investigator and 24% give an institution's ROR. For FWF, NWO and ANR, the DOI records name no investigators, while each funder's own open data names them for 97% to 100% of grants.
- For a few funders (JST, FRQ, the American Cancer Society), the DOI records are OpenAlex's only source for their grants. There, registering DOIs did put a machine-readable grant list in the open (whether the funder could have published that list another way is a separate question).

**Assumptions and caveats.** The comparison only covers grants where the funder publishes its own data; where it doesn't, there is nothing to check the DOI record against. Because the funder's own data was the reference, a field missing from the DOI record counted as an error while one missing from the funder's data usually didn't, and the funder's side could only be caught out where it contradicted its own pages. So this measures how faithfully the DOI copy follows the funder, not how accurate the funder's data is. A funder's own data can also be wrong in ways both copies share. Some funders have since fixed the errors I sent them. The point here isn't that any funder is careless: a second copy of the same data, kept by a separate process, drifts.

## Collisions: do grant numbers collide in ways a DOI would fix? {#collisions}

Rarely, because a grant number almost never travels without its funder's name. Some numbers do collide across funders: 7.6% of FRQ's grant numbers are also EU grant numbers, since both use six digits. But in papers OpenAlex links to a funder, the funder's name is within a few lines of its grant number 97.8% of the time, and a number is only matched against the funder that's named.

**How I looked.** I took the grant numbers of 19 funders that register grant DOIs, from each funder's own data as loaded into OpenAlex (for JST, FRQ and the American Cancer Society, from their grant DOI records, their only source), and counted the numbers that also belong to another of these funders. In the 12,610 sampled acknowledgements, I checked how often a funder's real grant number appears with no mention of the funder within 300 characters. I also looked for numbers that name more than one grant within the same funder.

**What stands out.**

- Collisions across funders are concentrated where funders use short, plain numbers: FRQ (7.7% of its numbers), the EU (2.9%), the James S. McDonnell Foundation (2.6%). For most funders it's under 1%, and it's zero for funders whose numbers carry their own prefix (ANR-24-... and JST's JPMJ...).
- That example shows why that rarely matters. Grant 207467 exists at both Wellcome and the European Research Council. In OpenAlex, the ERC's 207467 is linked to 16 works, all on the deep Earth and how its core formed, and Wellcome's to 28, mostly on infection and immunity in fruit flies. None crossed over: each paper names its funder, and Wellcome's full number is 207467/Z/17/Z.
- Papers name their funders: 85% of the sampled papers name, in their acknowledgements, the funder OpenAlex links them to (about 90% of those with an acknowledgement section).
- The mix-up that does happen is a different one: a paper names several funders and lists several numbers, and a number gets filed under the wrong funder. Publishers' deposits do this, and so did OpenAlex's own text matching and the way we read in Europe PMC's grant lists, which we've been untangling this autumn. A cited DOI carries its funder, so it would avoid that. So does a number with a funder prefix, and so does matching that checks whose number it is.
- Within a funder, grant numbers are almost always unique. The exception is the US Department of Energy, whose user facilities reuse proposal numbers: proposal 5398 exists at two facilities.
- Crossref found the same in 2022. Of 37,608 award numbers on registered grants, 716 belonged to more than one grant: 12 across funders, and 704 within a single funder, [700 of them at DOE](https://www.crossref.org/blog/follow-the-money-or-how-to-link-grants-to-research-outputs/).
- DOE's grant DOIs are for those facility proposals, and they tell them apart by adding the facility to the number, as a facility prefix on the number would. Keeping them apart is something DOE needs in its own systems anyway, DOI or not.

**Assumptions and caveats.** I only compared 19 funders' numbers with each other, not with every funder in the world, so cross-funder collisions are undercounted. The sample is papers OpenAlex already links to each funder, which favours papers that name it. Across every full-text paper carrying one of 160 distinctive Wellcome, American Heart Association, JST or HFSP grant numbers, linked or not, 2.4% don't name the funder anywhere. I couldn't run that check for plain six-digit numbers like FRQ's or the EU's. "Within 300 characters" is a rough stand-in for "the paper says whose grant this is".

## What about the other arguments? {#what-about-the-other-arguments}

Most of them rest on the ones above. Less reporting for researchers, evaluating programs, checking compliance with open access policies and showing the public where money goes all need papers linked to grants, and where papers cite a grant number, that linking already works. The rest are about publishing workflows, cost and policy, and the evidence there is thin either way.

**How I looked.** For each remaining argument I looked for a measurement in the sources that make it, and set the evidence beside the sections above.

**What stands out.**

- **Reporting, evaluation, compliance and transparency** all depend on linking. Wellcome said in [December 2025](https://www.crossref.org/blog/wellcome-and-europe-pmc-supporting-open-research-through-open-metadata/) that it will stop asking researchers to report their publications, because it can collect them from open metadata. That rests on open metadata in general, not on grant DOIs.
- **Publishers capturing grant DOIs at submission** is the step that would make them pay off, and it has barely started. At the end of 2025, Crossref counted 856 grant DOIs asserted in research outputs' records, against 185,230 registered grants ([March 2026](https://doi.org/10.13003/009958ivbfvj)). NWO counted 250 of its grant DOIs in papers' acknowledgements, but in only 13 papers did they reach the Crossref or DataCite funding metadata ([October 2026](https://doi.org/10.5281/zenodo.24680468)).
- A grant DOI that a publisher deposits is still the publisher's assertion. The funders and grant numbers in papers' Crossref records are mostly inferred by software from the acknowledgements, and the text they came from isn't deposited, so nobody downstream can confirm them ([OpenAlex blog, November 2026](https://blog.openalex.org/who-funded-this-paper-lets-ask-the-authors/)). A grant DOI added the same way would carry the same doubt.
- Checking grants at submission would catch real problems: about a quarter of the WWTF grant DOIs in acknowledgements match no registered DOI, mostly DOIs built from a real grant number but never registered. Checking grant numbers against the funder's open grant list would catch mistyped numbers the same way.
- **Discoverability** wasn't measured by any source. A registered grant has a landing page and an open record. So does a grant in a funder's open data; what the DOI adds is one place to look across funders, which an aggregator can also provide.
- **Low cost** is true of the fee, now US$1 per grant at Crossref ([January 2026](https://www.crossref.org/blog/reduction-of-grant-doi-registration-fees-a-boost-for-the-research-nexus/)). The larger costs are elsewhere. NWO took about 18 months from start to launch and, on legal advice, registered only the required fields ([2024](https://www.crossref.org/pdfs/crossref2024-hansdejonge-NWO.pdf)). Keeping a second copy of every grant record accurate is the cost the source-of-truth section shows.
- **Policy** asks for persistent identifiers more than for DOIs. The [2022 US OSTP memo](https://bidenwhitehouse.archives.gov/wp-content/uploads/2022/08/08-2022-OSTP-Public-Access-Memo.pdf) asked agencies to give awards "unique digital persistent identifiers" without naming DOIs; the Barcelona Declaration's [2026 call to action](https://doi.org/10.5281/zenodo.20190156) does ask funders to register grant DOIs.

**Assumptions and caveats.** These arguments describe what could happen once grant DOIs are common. Low uptake today can't show they would fail at scale, only that they haven't paid off yet.

## So why do people still make this case? {#so-why-do-people-still-make-this-case}

Looking back, the case made sense when it was first set out in 2017. The goal was the one OpenAlex works toward today: one open record of who funded what, across every funder. At the time, the most practical route seemed to be for funders themselves to put their grant data into one standard format, and a DOI with a shared metadata schema was that format. Commercial databases were starting to gather grants from a few hundred funders, but an open bridge from every funder's own systems into a common record seemed out of reach.

But that asks every funder in the world to change how it publishes, and OpenAlex alone lists about 40,000 of them. The research community has some pull with the big national agencies. It has very little with most of the rest: private foundations, charities, companies, provincial and city programs. Seven years after the first grant DOIs were registered, fewer than 100 organizations register them.

What has changed is the cost of the bridge. Writing a loader that reads one funder's grant list, in whatever form it comes, and maps it into a standard record is now a small job. OpenAlex already reads grants from more than 400 sources of funders' own data, and doing that for thousands or tens of thousands of funders no longer sounds far-fetched.

That flips the ask. A funder can keep its grant data in the shape that fits its own context, including things a DOI record tends to leave out. Aggregators then do the work of putting it in a common form. An aggregator's copy can drift too, as OpenAlex's own linking shows, but it can fix a mistake in one place without asking every funder to redeposit. What a funder has to do is the part only it can do: give each grant a number that's unique in its own systems, publish its grants openly, and keep its pages up.

I think the arguments for grant DOIs keep being made because they were written for a world where those bridges couldn't be built, and the infrastructure, policies and habits built on them carry on. Where a funder already registers them, they still lead to its grant pages, and nearly all of those pages load. But I really do think the future is funders publishing their own data their own way, with organizations like OpenAlex meeting them where they are. I guess we'll see.

## What none of this can tell us {#what-none-of-this-can-tell-us}

- **Whether it gets better with time.** Crossref only added a dedicated grant DOI field to publishers' metadata in December 2025, and few submission systems yet ask for anything but a grant number. If publishers start asking authors for the DOI, the picture could change. This is a snapshot of year one to seven, depending on the funder.
- **What DOIs do inside a funder.** A funder may value DOIs for its own reporting, or as a nudge to tidy its grant data. None of that shows up in papers.
- **The counterfactual.** I can't tell how the same funders would have done with the same effort spent on open grant data without DOIs.
- **Why researchers don't use them.** Low uptake could mean they don't know, don't care, or are given a form with a number box. The data can't separate these.
- **Persistence over decades.** I can only test whether today's DOIs resolve today. Grant numbers have a decades-long record in acknowledgements; grant DOIs have at most seven years.
- **Papers OpenAlex has no full text for.** OpenAlex holds full text only for open access papers, so 10% to 36% of each funder's papers aren't in the acknowledgement sample: every closed paper, and some open ones.

## How I did it {#how-i-did-it}

Everything about papers comes from OpenAlex: its API, and the full text it holds for papers, which it parses with GROBID. No other bibliographic source was used. Samples were drawn on 7 and 8 December 2026.

- **Acknowledgements.** For 16 funders that register grant DOIs, a random 100 research articles and reviews a year that OpenAlex links to the funder and holds full text for (2014, 2017, 2020, and every year from 2022 to 2026), leaving out papers on funders' own publishing platforms: 12,610 papers. In each acknowledgement and funding section I looked for the funder's grant DOIs, registered or not, and for real grant numbers (on the funder's own grant list) within 300 characters of the funder's name.
- **Linking.** For each grant cited in those papers, whether OpenAlex links the paper to that grant's record, checked on 7 December and again on 8 December 2026, after a fix to how OpenAlex matches cited DOIs. For the trend, random samples of 600 of each funder's papers a year (all of them for WWTF), closed access included. For identifiers broken across a line, grant DOIs and real grant numbers split by a space next to a slash, hyphen or full stop were joined and checked again.
- **Grant DOI records.** Every grant DOI in Crossref and DataCite (271,569, or 271,515 leaving out test records), downloaded on 4 December 2026; all but DataCite's own 20 were compared field by field with each funder's own open grant data where the funder publishes it. Disagreements were checked against the funder's live pages and the original deposit.
- **Collisions.** The grant numbers of 19 funders that register grant DOIs, from their own data or, where that is all there is, their grant DOI records, as loaded into OpenAlex, compared with each other.
- **Persistence.** A random 40 grant DOIs per registrant (all of them where there were fewer): 1,966 DOIs from 73 registrants, followed from doi.org to their landing pages on 8 December 2026, no more than one request a second to any funder's website. The address each DOI stores came from the DOI system's own lookup service. For comparison, the same check on a random 1,500 DOIs from across Crossref, drawn through OpenAlex the same day.
- **Funders and sources.** OpenAlex's count of funders (39,587) and of the sources its grant records come from (434, all but about a dozen of them a funder's own data), from its API on 8 December 2026. Organizations registering grant DOIs: the Crossref and DataCite downloads of 4 December 2026.
- **The arguments.** About 116 public documents dated 2013 to 7 December 2026, each quote checked against its source.

Data and code: [github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-grant-doi-arguments](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-grant-doi-arguments). The folder has the scripts and aggregate results; files that name individual researchers stay private.
