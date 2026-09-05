# 2026-09-05: the homepage headline follows the market

Travis: "can you challenge 'AI that reaches production' represents the population
that are searching for ai services?" then "so update the line according to the
market, clearly we need to have alignment."

## Why
- No published search volume exists for "ai in production", "production ai" or
  "ai readiness diagnostic". The category words people type: agentic ai 110,000
  and ai agents 60,500 a month in the US (lilachbullock.com AI search demand
  report, Jun 2026), ai automation 9,900 (same), ai consulting 8,000 US
  (clicks.so), ai automation agency 2,900 (ideaproof.io, 2026). Google Trends,
  worldwide, 12 months to 2026-09-05: ai agents 50, ai automation 41, agentic ai
  25 against workflow automation 11 and ai consulting 12.
- Search Console: 124 impressions, 0 clicks in 90 days, brand queries only.
- The old headline addressed a buyer with a failed pilot, who arrives by
  referral, not by search. The new one names the category in the words people
  search; the outcome and the proof move to the line beneath.

## What changed (branch feat/market-headline-2026-09-05)
- H1: "AI agents and automation for your business."
- Lede: "Grounded, trustworthy AI that cites its sources, passes audit, and
  actually reaches production. For companies starting out, and for those whose
  AI works in a demo and dies before it goes live."
- Proof line, CTAs, sections, the five phases: unchanged.
- Title, meta description, keywords, og and twitter tags, WebPage schema name,
  the og card image (re-rendered), og:image:alt on all 11 pages that carry it,
  the 404 link label, the offices meta description.
- Ads (docs/google/ads) and the Business Profile description already used the
  category words, so the chain is now search term, ad, landing page, service,
  free diagnostic.

Supersedes decision 1 in STATE_20260901_HOMEPAGE.md. Decisions 2 and 3 stand.
