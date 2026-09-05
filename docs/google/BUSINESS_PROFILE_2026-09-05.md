# Google Business Profile listing pack, 2026-09-05

Travis: "can you add my business to google?" Two different things answer that, and
both need his Google account in a browser, which this box does not hold with the
right scopes (gcloud has `cloud-platform` only; the Gmail and Drive connectors are
mail and files only; the Business Profile API needs Google's approval of the project
before anyone may call it). So this file holds everything ready to paste, and the
one command that lets the Search Console half be finished from here.

## A. Google Business Profile (Maps and the knowledge panel)

Create at https://business.google.com with travisedwarddayton@gmail.com, one
profile per location. Both are home offices, so choose **"I deliver goods and
services to my customers"** and **hide the address** (Google's rule for a home
based business without signage); the address is still required for verification
and stays private. Verification for a hidden address is usually a short video
walk through of the premises plus proof of the business (an invoice header, the
website, the domain email).

### Common to both

| Field | Value |
|---|---|
| Business name | Realtime Data Solutions |
| Primary category | Software company |
| Additional categories | Computer consultant; Business management consultant |
| Phone | +34 695 651 093 |
| Website | https://realtimedata.ai/ (Barcelona), https://realtimedata.ai/alanya (Alanya) |
| Email | travis.dayton@realtimedata.ai |
| Opening date | Barcelona: as Travis decides; Alanya: September 2026 |
| Hours | Travis's choice. Nothing on the box states hours. |
| Attributes | Online appointments: yes. Onsite services: yes. Languages: English, Russian (Alanya). |
| Logo | the site mark (blue bars + teal dot) rendered at 720 x 720 on white, `public/img` has no PNG yet: export from the inline SVG in `index.html` |
| Cover / owner photo | `public/img/travis-dayton.jpg` (the circle crop is a CSS effect; upload the square) |

### Location 1: Barcelona

| Field | Value |
|---|---|
| Address (hidden) | Passeig de la Marina 132, 2º 1ª, 08860 Castelldefels, Barcelona, Spain |
| Service areas | Castelldefels; Barcelona; Gavà; Viladecans; El Prat de Llobregat; L'Hospitalet de Llobregat; Sant Cugat del Vallès; Sitges; Province of Barcelona |
| Description (EN, 716 chars) | Realtime Data Solutions builds AI that reaches production. A five phase method for companies whose AI works in a demo and dies before it goes live: someone owns the outcome, the data is found, the definitions are agreed, the real process leaves a record, and only then does anything ship. Twenty-seven production systems delivered, most of them in regulated settings: pharma and life sciences, aerospace, energy, healthcare and higher education. Systems cite their sources, refuse rather than invent, and run on hardware we own so client data does not have to leave the perimeter. Start with the free readiness diagnostic and the free data roadmap. Barcelona studio, in person across Catalonia, remote across the EU. |

### Location 2: Alanya

| Field | Value |
|---|---|
| Address (hidden) | Best Home 34 The Eden Valley, A Blok, Daire 12, Yüzbaşıoğlu Sokak, Oba Mahallesi, 07400 Alanya, Antalya, Türkiye |
| Service areas | Alanya; Oba; Mahmutlar; Kestel; Avsallar; Gazipaşa; Manavgat; Side; Antalya |
| Description (EN + RU, 573 chars) | Bringing AI to Alanya. We help the city's agencies and businesses, real estate first, then hotels, farms, retail and clinics, adopt and adapt AI to drive revenue and efficiency. The first step is a free audit and consultation: where AI pays off first, what it needs, and what to do next. Twenty-seven production systems built. Enquiries in English or Russian. Приводим ИИ в Аланью. Помогаем агентствам недвижимости, отелям, хозяйствам, торговле и клиникам внедрить ИИ так, чтобы росла выручка и уходила рутина. Первый шаг бесплатный: аудит и консультация. Пишите по-русски. |

Both descriptions are under Google's 750 character limit and contain no URL, which
Google rejects in the description field. A Turkish local number would raise trust
on the Alanya listing; none exists yet.

## B. Google Search (the website itself)

The apex has two `google-site-verification` TXT records, so a Search Console
property was verified on some Google account at some point; nothing on the box can
read it. To finish this from here, Travis runs once, in this session:

    ! gcloud auth login --update-adc --scopes=https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/webmasters,https://www.googleapis.com/auth/siteverification

After that the following can be done without him: verify `realtimedata.ai` as a
domain property (Site Verification API issues a TXT token, placed through the
Cloudflare API), submit `https://realtimedata.ai/sitemap.xml`, and read index
coverage for `/locations` and `/alanya`. Google has no API that requests indexing
for ordinary pages, so the two new pages get found through the sitemap and the
links already on the homepage.

## C. Verification, checked against Google's help pages 2026-09-05 (evening)

Sources: "Verify your business with a video recording"
(support.google.com/business/answer/14271705), "Verification methods"
(support.google.com/business/answer/7107242), "Guidelines for representing your
business" (support.google.com/business/answer/3038177).

- Google chooses which methods it offers a given profile; the list is phone or
  SMS, email, live video call, video recording, postcard. Expect video for a new
  service-area profile. Live video calls are only offered inside the profile's
  stated business hours, so set hours before verifying.
- Video recording: "recorded and uploaded from a mobile device through your
  Business Profile", at least 30 seconds, "an unedited, unique, and complete
  recording with no breaks", captured live (pre-recorded files are refused).
  Review "can take up to 5 business days". A rejection allows a resubmission.
- What the video must show for a service-area business: (1) where you operate,
  "street signs, nearby landmarks, or other identifiers"; for a home-based
  business Google says "you can record landmarks and signs in your immediate
  neighborhood to verify the address"; (2) that the business is real, the
  workspace and tools; (3) that you manage it, "performing a service or accessing
  business-only assets".
- Address: the guideline is explicit, "if you're a service-area business, you
  should hide your business address from customers ... if you run your business
  from your residential address, clear the address from your Business Profile."
  The address is still entered privately for verification.
- Assets ready in this folder: `logo-720.png` (mark and wordmark, white),
  `mark-720.png` (mark only). Owner photo: `public/img/travis-dayton.jpg`, 560 x 560.
