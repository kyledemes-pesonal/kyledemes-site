---
layout: post
title: "What would a year-end Wrapped look like for a university, a publisher and a funder?"
date: 2026-12-10 15:00:00 -0700
tags: [open-infrastructure]
image: /data/2026-openalex-wrapped/figures/hero.png
image_alt: "Four cards, one from each set: the University of Victoria's cover (1,904 journal papers this year), the University of British Columbia's longest friendship (61 years with the University of Alberta), Canadian Science Publishing's home turf (21% of Canadian papers on fish ecology and management studies) and Wellcome's free to read (97%)"
image_in_post: false
excerpt: "Year-end recap cards for two universities, a publisher and a funder, built only from open data in OpenAlex. No user data, nothing about individual researchers, and the code to make a set of your own."
---

<style>
.wrapped-strip { display:flex; gap:14px; overflow-x:auto; scroll-snap-type:x proximity; padding:6px 2px 16px; margin:26px 0 6px; -webkit-overflow-scrolling:touch; }
.wrapped-strip img { flex:none; width:min(70vw, 290px); height:auto; margin:0; border-radius:10px; scroll-snap-align:start; box-shadow:0 1px 2px rgba(0,0,0,.18), 0 8px 22px rgba(0,0,0,.12); }
.wrapped-strip:focus-visible { outline:2px solid #1b6f8f; outline-offset:4px; }
.wrapped-nav { display:flex; gap:8px; justify-content:flex-end; margin:0 0 2px; }
.wrapped-nav button { width:36px; height:36px; border-radius:50%; border:1px solid #c5d2d9; background:#fff; color:#123f52; font:600 17px/1 system-ui, sans-serif; cursor:pointer; }
.wrapped-nav button:hover { background:#eaf3f6; }
</style>

Every December, apps hand their users a recap of the year. This is a try at the same thing for research organizations: year-end cards for two universities in British Columbia, a Canadian publisher and a UK funder, built only from the open scholarly record in OpenAlex. They are mock-ups, not products. Each set is dressed in its organization's colours, and that is all that comes from them: none of the four asked for a set or had any part in making one.

![Four cards, one from each set: the University of Victoria's cover (1,904 journal papers this year), the University of British Columbia's longest friendship (61 years with the University of Alberta), Canadian Science Publishing's home turf (21% of Canadian papers on fish ecology and management studies) and Wellcome's free to read (97%)](/data/2026-openalex-wrapped/figures/hero.png)
<p class="figure-source">One card from each of the four sets. Source: OpenAlex API, pulled 10 Dec 2026; scripts cards.py, render.py and make_hero.py</p>

## The approach

I made one template for each kind of organization: a university, a publisher and a funder. A template is a set of cards, and each card answers one question about the organization's year: what it wrote an outsized share of, who it has written with the longest, where its work was cited, which organization it most resembles. Every number is a count from the OpenAlex API that anyone can run again. There is no user data, and nothing about individual researchers.

Then I filled in the templates for four organizations. Swipe through each set below. Under each one is a table of what its cards count, and the last section says how to make a set for your own organization.

## Universities: what does 2026 look like for UVic and UBC? {#universities}

The University of Victoria (UVic) and the University of British Columbia (UBC) each get ten cards, plus one that says how the numbers were made. Both sets come from the same template, so they can be read side by side.

<div class="wrapped-strip" role="group" aria-label="University of Victoria Wrapped 2026, 11 cards" tabindex="0">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/01-cover.png" alt="Your 2026 in research · University of Victoria · 1,904 journal papers this year. A new one every 4 hours 20 minutes." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/02-signature.png" alt="Your signature · 5.5% · of the world’s papers on Indigenous studies and ecology were yours this year: 10 of 182. That is about 106 times your usual share." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/03-rising.png" alt="Rising topic · 11 · papers on environmental DNA in biodiversity studies, for the second year running. In 2021 there were 3." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/04-open.png" alt="Open access · 79% · of your 2026 papers are open access so far. Of your 2014 papers, 51% are." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/05-friendship.png" alt="Longest friendship · 54 years · You and the University of British Columbia have published together every year since 1973. This year: 294 joint articles." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/06-travelled.png" alt="Where it travelled · 218 · countries and territories. That is where the authors of the 125,391 works that cited UVic research this year are based." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/07-fan.png" alt="Biggest fan · 7.9% · of this year’s papers from the University of Alaska Fairbanks in the United States cite UVic research, joint work aside: 47 of 598. Your biggest fan outside Canada." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/08-twin.png" alt="Your research twin · 71.6% · Simon Fraser University · of your papers and Simon Fraser’s fall in the same subfields. No closer match among the other 2,370 universities." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/09-deep-cuts.png" alt="Deep cuts · 1776 · The Wealth of Nations, 250 years old this year, turned up in one of your reference lists." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/10-recap.png" alt="Your 2026, wrapped · University of Victoria · Papers: 1,904, one every 4 hours 20 minutes; Open access: 79%, so far, against 51% of your 2014 papers; Signature: 5.5%, of the world’s papers on Indigenous studies and ecology; Rising topic: 11, papers on environmental DNA in biodiversity studies; Research twin: 71.6%, Simon Fraser University; Cited from: 218, countries and territories" loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/uvic/phone/11-how.png" alt="Every number here is an OpenAlex query you can rerun. · “Papers” are 2026 articles and reviews in journals on the CWTS core list (the journals behind the core counts of the Leiden Ranking Open Edition), with at least one UVic author." loading="lazy" width="390" height="844">
</div>
<p class="figure-source">University of Victoria: 11 cards, swipe or scroll sideways. Source: OpenAlex API, pulled 10 Dec 2026; scripts university.py, cards.py and render.py</p>

<div class="wrapped-strip" role="group" aria-label="University of British Columbia Wrapped 2026, 11 cards" tabindex="0">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/01-cover.png" alt="Your 2026 in research · University of British Columbia · 11,471 journal papers this year. A new one every 43 minutes." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/02-signature.png" alt="Your signature · 5.7% · of the world’s papers on HIV, drug use and sexual risk were yours this year: 38 of 669. That is 18 times your usual share." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/03-rising.png" alt="Breakout topic · 82 · papers on artificial intelligence in healthcare and education. Last year: 45. In 2021: 14." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/04-open.png" alt="Open access · 74% · of your 2026 papers are open access so far. Of your 2014 papers, 51% are." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/05-friendship.png" alt="Longest friendship · 61 years · You and the University of Alberta have published together every year since 1966. This year: 584 joint articles." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/06-travelled.png" alt="Where it travelled · 232 · countries and territories. That is where the authors of the 645,657 works that cited UBC research this year are based." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/07-fan.png" alt="Biggest fan · 20% · of this year’s papers from Harbin Sport University in China cite UBC research, joint work aside: 31 of 153. Your biggest fan outside Canada." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/08-twin.png" alt="Your research twin · 83.5% · University of Melbourne · of your papers and Melbourne’s fall in the same subfields. No closer match among the other 2,370 universities." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/09-deep-cuts.png" alt="Deep cuts · 1619 · Harmonices Mundi, the book that set out the third law of planetary motion, turned up in one of your reference lists this year." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/10-recap.png" alt="Your 2026, wrapped · University of British Columbia · Papers: 11,471, one every 43 minutes; Open access: 74%, so far, against 51% of your 2014 papers; Signature: 5.7%, of the world’s papers on HIV, drug use and sexual risk; Breakout topic: 82, papers on artificial intelligence in healthcare and education; Research twin: 83.5%, University of Melbourne; Cited from: 232, countries and territories" loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/ubc/phone/11-how.png" alt="Every number here is an OpenAlex query you can rerun. · “Papers” are 2026 articles and reviews in journals on the CWTS core list (the journals behind the core counts of the Leiden Ranking Open Edition), with at least one UBC author." loading="lazy" width="390" height="844">
</div>
<p class="figure-source">University of British Columbia: 11 cards, swipe or scroll sideways. Source: OpenAlex API, pulled 10 Dec 2026; scripts university.py, cards.py and render.py</p>

On these cards, a paper is an article or review published in 2026 in an international journal on the CWTS core list, with an author at the university. The data was pulled on 10 December, so 2026 is not quite complete.

| Card | What it counts |
| --- | --- |
| Signature topic | The topic on which the university wrote the largest share of the world's 2026 papers. |
| Rising or breakout topic | The topic whose share of the university's papers has grown most against the five years before. It is a breakout when this year has at least 1.5 times last year's papers. |
| Open access | The share of its papers that are open access today by any route (gold, hybrid, diamond, green or bronze), by publication year since 2014. |
| Longest friendship | The university it has written a joint article with every calendar year, counting back from 2026. |
| Where it travelled | The 2026 works that cite something it has published since 2016, by the countries of their authors. |
| Biggest fan | The university whose 2026 papers most often cite its recent work, as a share of that university's own papers. Work the two wrote together is left out. |
| Research twin | The university whose papers are spread across 252 subfields most like its own. |
| Deep cuts | The oldest works its 2026 papers cite. |

## Publisher: what does 2026 look like for Canadian Science Publishing? {#publisher}

A publisher's year is about whose work it carried, so some cards change. The signature topic becomes two cards, one for the publisher's place at home and one for its place in the world, and the friendship card becomes the longest run of papers from one organization.

<div class="wrapped-strip" role="group" aria-label="Canadian Science Publishing Wrapped 2026, 11 cards" tabindex="0">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/01-cover.png" alt="Your 2026 in research · publisher edition · Canadian Science Publishing · 1,994 papers in 23 journals this year. A new one every 4 hours 8 minutes." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/02-home-turf.png" alt="Home turf · 21% · of Canada’s papers on fish ecology and management studies appeared in your journals this year: 44 of 210." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/03-world-stage.png" alt="World stage · 6.2% · of the world’s papers on Indigenous studies and ecology appeared in your journals this year: 19 of 304. That is about 210 times your usual share." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/04-open.png" alt="Open access · 45% · of this year’s papers are open access so far. Of your 2021 papers, 76% are." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/05-authors.png" alt="Who writes for you · 100 · countries and territories had an author in your journals this year. 46% of papers have an author in Canada, and 20% have one in China." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/06-contributor.png" alt="Longest run on record · 76 years · Researchers at the University of British Columbia have published in your journals every year since at least 1951. This year: 101 papers." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/07-travelled.png" alt="Where it travelled · 200 · countries and territories. That is where the authors of the 45,527 works that cited your journals this year are based." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/08-twin.png" alt="Your subject twin · 51.1% · CSIRO Publishing · of your papers and theirs fall in the same subfields. Your closest match among the other 882 publishers is the publishing arm of Australia’s national science agency." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/09-deep-cut.png" alt="Deep cut · 1912 · A paper on parasitic copepods from Nanaimo, British Columbia, was cited this year, 114 years after it appeared." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/10-recap.png" alt="Your 2026, wrapped · Canadian Science Publishing · Papers: 1,994, in 23 journals; Home turf: 21%, of Canada’s papers on fish ecology and management studies; World stage: 6.2%, of the world’s papers on Indigenous studies and ecology; Open access: 45%, so far, against 76% of your 2021 papers; Authors from: 100, countries and territories; Subject twin: 51.1%, CSIRO Publishing" loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/csp/phone/11-how.png" alt="Every number here is an OpenAlex query you can rerun. · “Papers” are articles and reviews published in 2026 in Canadian Science Publishing’s journals." loading="lazy" width="390" height="844">
</div>
<p class="figure-source">Canadian Science Publishing: 11 cards, swipe or scroll sideways. Source: OpenAlex API, pulled 10 Dec 2026; scripts publisher.py, cards.py and render.py</p>

Here a paper is an article or review published in 2026 in any of the publisher's journals.

| Card | What it counts |
| --- | --- |
| Home turf | Of the 2026 papers with an author in the publisher's home country, the share that appeared in its journals, by topic. |
| World stage | The publisher's share of the world's 2026 papers on a topic. |
| Open access | The share of its papers that are open access today by any route (gold, hybrid, diamond, green or bronze), by publication year. |
| Who writes for you | Its 2026 papers, by the countries of their authors. |
| Longest run on record | The organization with a paper in its journals every calendar year, counting back from 2026. |
| Where it travelled | The 2026 works that cite a paper it has published since 2016, by the countries of their authors. |
| Subject twin | The publisher whose papers are spread across subfields most like its own. |
| Deep cut | The oldest papers from its own journals that were cited this year. |

## Funder: what does 2026 look like for Wellcome? {#funder}

A funder doesn't publish papers, so its set is built from two other things: the publications that thank it, and its own award records. That makes six cards plus the method card.

<div class="wrapped-strip" role="group" aria-label="Wellcome Wrapped 2026, 7 cards" tabindex="0">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/01-cover.png" alt="Your 2026 in research · funder edition · Wellcome · 11,732 publications thanked you this year. That is 34 a day." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/02-vintage.png" alt="Best vintage · 2021 · Awards that began in 2021 were behind 1,638 of this year’s publications, more than any other start year. 625 of them name one grant: the Wellcome Sanger Institute’s five-year award for 2021 to 2026." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/03-cofunders.png" alt="In good company · 30% · of the publications that thanked you also thanked the Medical Research Council: 3,511 of 11,732." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/04-open.png" alt="Free to read · 97% · of the publications that thanked you this year are free to read so far. 23% are in a repository only, most of them preprints." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/05-reach.png" alt="Where the work happens · 184 · countries and territories have an author on a publication that thanked you this year. 76% include an author in the UK." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/06-twin.png" alt="Portfolio twin · 68.7% · National Institutes of Health · of your new awards and the NIH’s fall in the same subfields. Your closest match among the other 151 funders." loading="lazy" width="390" height="844">
<img src="/data/2026-openalex-wrapped/figures/wellcome/phone/07-how.png" alt="Every number here is an OpenAlex query you can rerun. · “Publications” are works of any type published in 2026 that acknowledge Wellcome as a funder; 75% are articles and reviews. Awards come from Wellcome’s own grant records, as OpenAlex holds them." loading="lazy" width="390" height="844">
</div>
<p class="figure-source">Wellcome: 7 cards, swipe or scroll sideways. Source: OpenAlex API, pulled 10 Dec 2026; scripts funder.py, cards.py and render.py</p>

A publication is a work of any kind published in 2026 that OpenAlex links to the funder.

| Card | What it counts |
| --- | --- |
| Funding spectrum (the cover) | Its research awards starting 2022 to 2026, by the subfield of each award's main topic. |
| Best vintage | Its 2026 publications that name a specific award, by the year that award started. |
| In good company | The other funders thanked in the same publications. |
| Free to read | Its 2026 publications, by open access status. |
| Where the work happens | Its 2026 publications, by the countries of their authors. |
| Portfolio twin | The funder whose new awards are spread across subfields most like its own. |

## Make your own

Everything is in the [data folder](https://github.com/kyledemes-pesonal/kyledemes-site/tree/main/data/2026-openalex-wrapped): the three templates, the code and the numbers behind these four sets. To make a set for another organization:

1. Get a free [OpenAlex API key](https://openalex.org/settings/api) and find the organization's OpenAlex ID.
2. Add the organization to `settings.py`, copying the entry of the same kind.
3. Run `world.py` once, then `university.py`, `publisher.py` or `funder.py`, then `cards.py` and `render.py`.
4. Read the set before you share it. The README lists what to check.

A free key comes with one US dollar of API usage a day. Making all four of these sets took about 6,500 API calls and cost just under that.

<script>
document.querySelectorAll('.wrapped-strip').forEach(function (strip) {
  function move(dir) { strip.scrollBy({ left: dir * (strip.querySelector('img').getBoundingClientRect().width + 14), behavior: 'smooth' }); }
  var nav = document.createElement('div'); nav.className = 'wrapped-nav';
  [['Previous card', -1, '\u2190'], ['Next card', 1, '\u2192']].forEach(function (b) {
    var el = document.createElement('button'); el.type = 'button'; el.setAttribute('aria-label', b[0]); el.textContent = b[2];
    el.addEventListener('click', function () { move(b[1]); }); nav.appendChild(el);
  });
  strip.parentNode.insertBefore(nav, strip.nextSibling);
  strip.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); move(e.key === 'ArrowRight' ? 1 : -1); }
  });
});
</script>
