# State 2026-09-05: offices page, the Russian Alanya page, and the Cloudflare geo rule

Branch `feat/locations-alanya-2026-09-05`, branched from the deployed
`feat/visitor-beacon-2026-09-02` (working copy verified byte identical to the live
apex and /roadmap before any edit).

## What Travis asked for, in order

1. "update my website to provide office locations: Barcelona, and Alanya Turkey.
   make a new page for this. make it seo friendly for capturing demand."
2. "make sure cloudflare is capturing statistics."
3. "make sure cloudflare is not blocking traffic from turkey as well. recall we
   filtered geographies." Then: "turkey is okay, continue to block other asia
   countries."
4. "make a page for Alanya specifically in Russian showcasing my consultancy. use
   public images of Alanya and create use cases in the major sectors there."
5. "ground the alanya page in industry facts and figures."
6. "The mission in Alanya is to 'Bringing AI to Alanya' through helping agencies
   (like real estate) to adopt and adapt AI to help drive revenue and efficiencies."
   "Free audits and consultations."

## Pages

- `public/locations.html` -> `/locations` (English). Light secondary page template
  (the one /roadmap and /diagnostic use), two office cards, JSON-LD
  (Organization + two ProfessionalService nodes with city level PostalAddress +
  FAQPage), hreflang pair with /alanya, on page enquiry form posting to
  `ask.realtimedata.ai/contact` with `source = locations-barcelona | locations-alanya`.
- `public/alanya.html` -> `/alanya` (Russian, `lang="ru"`). Hero on a licensed
  aerial photo, "Аланья в цифрах" (8 stat tiles + one paragraph, every figure
  footnoted to a numbered source list in the footer), the free audit section
  (mission line, three steps, CTA), five sector cards each opening with a
  sourced figure (real estate agencies first, then hotels, agriculture, retail
  and transfers, clinics), the five phases in Russian, the architect, the three
  free English tools, FAQ, contact form (`source = alanya-ru`) and WhatsApp link,
  photo credits and the sources. JSON-LD: WebPage(ru) + ProfessionalService
  (same `@id` as on /locations) + FAQPage(ru).
- Nav and footers: "Offices: Barcelona and Alanya" in the mega panel and footer
  of `index.html` and `work.html`, plus a Russian footer link; the footers of
  `roadmap.html` and `diagnostic.html` now link Barcelona and Alanya to
  /locations. The generated `public/roadmap/*.html` pages were NOT touched (their
  nav lives in `ai-readiness-diagnostic/scripts/build_roadmap_pages.py`).
- `sitemap.xml` gained both URLs (with xhtml:link hreflang on /alanya).
- Visitor beacon installed on both new pages with `scripts/visitor_beacon.py --install`
  (idempotent; 2 added, 346 already current).

## Facts and images

- `docs/alanya/FACTS_2026-09-05.md` is the research file: ~45 figures, each with
  the verbatim quote, URL, publication date and a confidence grade. The page uses
  twelve sources; the strongest are TÜİK (population, house sales, AI adoption),
  the Ministry of Culture and Tourism border bulletins (arrivals, Russians via
  Antalya gates), DHMİ, the Antalya provincial agriculture brief (46 percent of
  Turkey's bananas, 55 percent of avocados) and ALTSO's Alanya Ekonomik Rapor 2024.
  Two page figures are local press quoting TÜİK (Alanya population 371,547;
  38,563 foreign residents) because TÜİK's district tables sit behind an auth
  gated SDMX portal. The "~300,000 t bananas in Alanya" claim was NOT used (low
  confidence); the province level figure is on the page instead.
- `docs/alanya/CREDITS.md` lists every photo: Wikimedia Commons, CC0 / CC BY /
  CC BY-SA only, with author, licence and Commons page. Attribution is on the
  page (per photo caption and a footer list). Six of the ten downloaded are used;
  resized to 960 and 1600 px webp in `public/img/alanya/`.

## Cloudflare

- Zone `realtimedata.ai` custom ruleset (phase http_request_firewall_custom):
  rule "Allow only Europe and North America" was
  `(not ip.src.continent in {"EU" "NA"})` -> block, created 2026-09-03 19:05 UTC
  on Travis's instruction ("NO TOR, ONLY EU and North America"). Cloudflare puts
  Turkey in Asia, so it was blocked. Patched 2026-09-05 (ruleset version 8) to
  `(not ip.src.continent in {"EU" "NA"}) and (ip.src.country ne "TR")`, renamed
  "Allow only Europe, North America and Turkey". The Tor block is unchanged.
- ⚠️ Scope: the apex and www are DNS only (Firebase), so the rule never touched
  the pages themselves. It gates the PROXIED hostnames: ask (contact form, the
  interview, the visitor beacon), apostles, cao, invivo, bri, cigartime,
  diagnostic, secplus, sede, nyu, pfg, vonnegit. Before the patch a Turkish
  visitor could read the site but every contact form post and every beacon hit
  from Turkey was blocked at the edge. Firebase Hosting must stay DNS only:
  Firebase documents that proxying breaks certificate provisioning and renewal.
- Web Analytics: NOT installed. The RUM API needs the permission
  Account > Account Settings > Edit; the token in
  `~/.config/cloudflare/apostles.env` does not have it (Authentication error on
  `rum/site_info/list`). Proton Pass holds no other Cloudflare credential.
  `scripts/web_analytics.py --create` is ready once the permission is added,
  or `--token <t>` with a token created in the dashboard. Traffic is measured
  today by our own beacon (`ask.realtimedata.ai/px.gif`, `RealtimeData.visitor_events`).
- The zone analytics GraphQL API is also closed to this token
  (`zone.analytics.read` missing), so blocked request counts by country could not
  be pulled to prove how many Turkish requests were dropped.

## Unverified assumptions, for Travis

- "Alyana" was read as Alanya (Antalya province); Travis confirmed.
- **Alanya address (added the same day, Travis: "find the contract for the
  apartment in alanya and use that address")**: taken from the bilingual lease
  `~/Downloads/Договор Аренды rusça türkçe kira (копия).docx` (three identical
  copies, md5 faa7aaab…): Best Home 34 The Eden Valley, A Blok, Daire 12,
  Yüzbaşıoğlu Sokak, Oba Mahallesi, Alanya. Postal code 07400 from PTT derived
  lookups (NTV, postakod.com.tr, pkodu.com.tr); OpenStreetMap geocodes the street
  at 36.5417, 32.0407 (street centroid, used as `geo`). Lease starts 2 Sep 2026
  for 9 months. ⚠️ The lease's use clause reads "Для проживания (без
  использования в коммерческих целях)": residential, no commercial use. Travis:
  "its okay. i work remotely from there", so it is where he works remotely,
  not a commercial premises, and the full address stays published. Barcelona address (Travis: "my bcn address is
  found in my protonmail pg de la marina 132"): read via Bridge IMAP from the
  lease thread "DLL 180/26 draft Contrat Marina 132 2do 1ra" (Sent, 28 Apr 2026,
  to dulmar@dulmar.es) and the agency notices naming "PASEO MARINA 132,
  CASTELLDEFELS, BARCELONA (08860)": Passeig de la Marina 132, 2º 1ª, 08860
  Castelldefels, Barcelona. OpenStreetMap resolves the house number at
  41.2677, 1.9769. Castelldefels, not Barcelona city; the card keeps the
  "Barcelona" name and shows the town in the address.
- The Russian page says enquiries in Russian are welcome and the schema lists
  `availableLanguage: ru, en`. Nothing on the box says whether Travis reads
  Russian; the pages avoid claiming spoken Russian meetings.
- Phone +34 695 651 093 is the public consulting number from
  `reference_travis_contact`, used for both offices and the WhatsApp links.

## Later the same day (all live)

- Portrait on /alanya is the homepage circle (300px, 168px on phones).
- Citations removed from /alanya at Travis's request ("remove the citations"); the
  figures stay, one attribution line remains, the research file keeps every source.
  ⚠️ The first attempt used a global " ." tidy that ate the space in every CSS
  descendant selector; the page was rebuilt from the pre-citation version.
- "What an office changes" removed from /locations (Travis: adds no value).
- Hormozi audit: `docs/AUDIT_HORMOZI_2026-09-05.md`.
- WhatsApp: the homepage floating button and a green icon button now on /locations
  and /alanya. Instagram `@real_time_data_solutions` (found in Instagram security
  mail to his Gmail, profile verified live) in the follow row, footers and schema.
- Indexability: the catch-all rewrite now covers only `/v/**`; unknown paths are
  real 404s (`public/404.html`, noindex); `index.consultancy.bak.html` no longer
  deploys; /partners in the sitemap; og:image card `public/img/og-realtimedata.png`
  on the main pages; Organization + Person + WebSite JSON-LD on the homepage.
  The 334 `/colleges/*` pages stay out of the sitemap and unlinked (orphans by
  design, near-duplicate partner landing pages).
- Sector images on /alanya now match the industries (round 2 credits in
  `docs/alanya/CREDITS_round2.md`): Kemal Bay resort at Konaklı, Mahmutlar towers,
  banana plantation at Syedra, Obaköy market, and, labelled as such, the Anadolu
  private hospital in Side because no Alanya clinic exists under a free licence.
- Traffic: Cloudflare has nothing on the apex. Our beacon, 2 to 5 Sep: 24 views
  from 2 people, 23 of them one Spanish DuckDuckGo phone (almost certainly Travis),
  no /v/ landings yet. Not enough to inform anything.

## Google, evening of 2026-09-05

- Search Console access from the box: ADC for travisedwarddayton@gmail.com with the
  webmasters + siteverification scopes (`~/bin/google-search-login`; in this gcloud
  the `--scopes` flag belongs to `application-default login`; with Claude Code the
  `!` prompt has no stdin, so a background driver held gcloud open and the code was
  read off a phone screenshot sent by Taildrop). Credential also in Proton Pass.
  Search Console and Site Verification APIs enabled on our-dominion-405118.
- `sc-domain:realtimedata.ai` already existed with this account as owner (the two
  google-site-verification TXT records), so no DNS verification was needed.
- Sitemap submitted 12:17 UTC, downloaded by Google the same minute, 0 errors.
- Index status at submission: only `/` is indexed (crawled 2026-08-21); /work,
  /apostles, /partners, /alanya are "Discovered, currently not indexed"; /roadmap,
  /diagnostic, /locations unknown. 90 days of search: 124 impressions, 0 clicks,
  all on brand-like queries ("real time data services", "realtime data") at
  positions 20 to 100. Google search sends nothing today.
- `scripts/search_console.py` reprints all of this; `--submit` resubmits.
- Google has no API to request indexing of ordinary pages; the "Request indexing"
  button in Search Console is the only lever, one URL at a time.
