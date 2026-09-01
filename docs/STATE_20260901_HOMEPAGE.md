# State, 1 September 2026: the homepage stopped being a catalogue

Live at https://realtimedata.ai. Branch `feat/brand-homepage-2026-09-01`,
deployed to Firebase `our-dominion-405118`, site `realtimedata-ai`.

## What changed and why

Travis, today: "my home page is a catalog. Not a brand." It was: twenty seven
builds, four product sections, a research library, an audience carousel. A
catalogue answers what has been made. It never says who the site is for, so a
visitor with a stalled AI project had nothing to recognise themselves in and no
next step that cost nothing.

The apex is now the offer. The catalogue is at **/work**, whole, nothing deleted.

## The layout, and where it came from

acquisition.com, read live in a headless Chromium on 2026-09-01, not recalled.
What that homepage does, in order: an announcement bar carrying the free thing,
a hero that qualifies the visitor with a proof line under it and ONE call to
action, `FREE ADVANCED TRAINING` as the first real section, a custom roadmap
call to action, FAQs, then the founders. Their portfolio companies live on their
own subdomains and never appear on the homepage. That last one is the move made
here.

Our order: hero, free ladder, proof, the architect, the method, questions,
enquiry.

## The decisions Travis made, so they are not relitigated

1. **H1 is the outcome, not the gate.** The hero shipped first as *AI that clears
   an auditor*, the wedge on file in `job-search/fractional_cto_profile.md` since
   2026-08-03, and Travis replaced it the same day, in his own words: "AI that
   reaches production. A five-phase system for companies whose AI works in a demo
   and dies before it goes live. Twenty-seven production systems shipped, most of
   them where shipping is hardest. NOT 'AI that clears an auditor'."

   The auditor line names the gate that stops you. The production line names what
   the buyer wanted in the first place, and it is the same promise the five phase
   roadmap and the diagnostic already make, so the hero, the free block and the
   call to action now say one thing instead of three. The regimes are not gone,
   they carry the About section, which is where a proof list belongs.

   Also offered and declined at the same time: a Hormozi style qualifying question,
   and the narrower life sciences validation sentence from
   `PRODUCTISATION_STRATEGY_2026-08-27.md`, which turns away CAO, Molist, Beta and
   every non regulated visitor the catalogue attracts.
2. **Free ladder only, then apply.** The roadmap, the diagnostic and the
   requirements interview are on the page. No price appears anywhere, and the
   paid ladder is not named. The 12,000 assessment already circulates in four
   job search assets, so publishing it here would commit all of them.
3. **The catalogue is /work, called The work**, not /catalog and not /builds.

## What moved where

| Was on the apex | Now |
|---|---|
| Feature carousel, quick links, four product cards, the library, the coach and studio bands, the twenty seven build gallery, the house rules | `/work` |
| The requirements interview, which sat inside the hero | The free block on the apex, `#ask` |
| Audience segmented control, Education and Operations | Deleted. It drove the carousel, which is no longer on the page |
| Nav: four product anchors | Nav: Free diagnostic, The roadmap, The work, How I build, About, Questions |

The build count is written **twenty-seven** everywhere on the site. Compound
hyphens are allowed under the no dashes rule; em dashes and bars are not.

## Things that will bite the next person

- **The page script had to be split.** It is one long IIFE with no null guards,
  so the carousel handlers throw on a page with no slides and the interview
  handlers throw on a page with no ask box. Each page now loads chrome plus only
  what its own DOM has. Adding a shared script back means adding guards first.
- **The generated roadmap pages carry the nav too.** Their header lives in
  `ai-readiness-diagnostic/scripts/build_roadmap_pages.py`, not here. Editing the
  HTML in `public/roadmap/` is always wrong; it is regenerated.
- `/work` resolves through Firebase `cleanUrls`. A plain `python -m http.server`
  will 404 it, which is a local artefact and not a broken link.

## Verified, not assumed

Headless Chromium at 1440 and 390, against the local build and then against the
live site: zero console errors, zero horizontal overflow, three free cards, six
questions, four carousel slides with four dots, twenty seven gallery cards,
every in page anchor resolving, and every route returning 200 including
`/work`, `/roadmap`, `/roadmap/find-it`, `/diagnostic`, `/apostles`, `/partners`.

## Still open

- **Nothing measures any of this.** `scripts/web_analytics.py --check` reports
  the Cloudflare beacon on zero of 347 pages. The script was committed on
  2026-08-27 but never run with a token, so the funnel this page now exists to
  drive is unmeasured. Installing needs a site token, or `--create` with the
  Cloudflare API token in `~/.config/cloudflare/apostles.env`.
- The apex still has no FAQ schema or Organization JSON-LD.
- The promo bar now advertises the diagnostic on every page, including
  `/apostles`, which is a different audience.
