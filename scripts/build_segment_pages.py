#!/usr/bin/env python3
"""Six landing pages, one per search segment, generated from data.

The words people type into Google (measured 2026-09-05: ai agents, ai
automation, ai customer service, ai receptionist, workflow automation, invoice
automation, ai for accounting, healthcare automation, ai for real estate agents)
did not appear on any page of the site. These pages carry them, in the house
style of /locations, each with the matching services from the seven on the
offices page, the builds from /work that prove the segment, and the free
diagnostic as the one call to action.

    scripts/build_segment_pages.py            # writes public/<slug>.html for each segment
    scripts/build_segment_pages.py --check    # reports without writing

After writing it re-runs the site installers (visitor beacon, floating buttons,
Google tag) so the new pages carry everything every other page carries. The
sitemap is updated in place.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
TODAY = dt.date.today().isoformat()

TRUST = [
    ("Cites its sources", "Every answer an agent gives points at the document, record or rule it came from. If it cannot cite it, it does not say it."),
    ("Refuses to invent", "When the data is missing or the question is outside what it knows, the agent says so and stops, instead of producing a confident guess."),
    ("Stops and asks a person", "Anything uncertain, unusual or expensive goes to a named person with the evidence attached. The agent never acts on a hunch."),
    ("Leaves an evidence trail", "Every step records the source, the definition used, the confidence, who approved it and the outcome, so a reviewer or an auditor can see why it acted."),
    ("Runs inside your perimeter", "Models and data run on hardware we own or on yours. Client data does not have to leave the building to be worked on."),
]

SEGMENTS = [
    dict(
        slug="ai-agents",
        eyebrow="AI agents and automation",
        title="AI agents for business, built for production · Realtime Data",
        h1="AI agents and automation for your business",
        description="AI agents and AI automation services for businesses in Barcelona, Alanya and across the EU. Grounded agents that cite their sources and reach production.",
        lede="AI agents that run real work: enquiries, documents, bookings, reconciliations and reports. Built by an AI automation agency that has shipped twenty-seven production systems, most of them where shipping is hardest.",
        phrases=["ai agents for business", "ai automation agency", "ai automation services", "ai consulting", "agentic ai"],
        problem=("Most AI automation stops at a demo. A chatbot answers a test question, a workflow runs once on clean data, and then it meets the real "
                 "inbox, the real spreadsheet and the real exception, and dies before it goes live. The gap is rarely the model. It is that nobody "
                 "owns the outcome, the data was never found, the definitions were never agreed, and the real process never left a record."),
        build=[
            ("Operations agents", "Agents that take an enquiry, a document or a booking, find the data it needs, check what the terms mean in your business, act, and log what they did. The <a href=\"/work#builds\">agentic operations platform</a> reconciles and posts deposits against a ledger every day, with every node that can move money behind a gate that fails closed."),
            ("Assistants that answer from your own documents", "Customer, staff and client assistants that answer from your files and records and cite the passage they used. The <a href=\"/work#builds\">requirements assistant</a> on our homepage records what you stated separately from what it inferred, and hands you to a person rather than inventing an answer."),
            ("Document intelligence", "Invoices, contracts, forms, listings and reports read into structured records with the source line kept beside every field, so a number can always be traced back."),
            ("The ground it stands on", "Where the data is not ready, the work starts there: <a href=\"/locations#svc-data\">data governance and data platforms</a>, then <a href=\"/locations#svc-requirements\">requirements and specification</a> written as a brief a build can be checked against."),
        ],
        services=["svc-diagnostic", "svc-requirements", "svc-systems", "svc-data", "svc-governance", "svc-fractional"],
        faq=[
            ("What is the difference between an AI agent and a chatbot?", "A chatbot answers questions. An AI agent does work: it reads the enquiry, looks up the record, decides, acts in your systems, and reports back. Ours also stop and ask a person when they are not certain, and they write down every step."),
            ("Do you build with our tools or replace them?", "With yours. Agents sit beside the CRM, the mailbox, the accounting system and the booking engine you already run. Nothing is rewritten to make room for them."),
            ("How long before something is in production?", "That depends on the phase you are in, which is what the free diagnostic tells you in six minutes. A company with owned data and agreed definitions ships in weeks; one without starts with the data."),
            ("What does it cost?", "Nothing is priced on this site on purpose. Every engagement is scoped in writing after the free diagnostic, so the number reflects your phase and not a menu."),
        ],
        related=["ai-customer-service", "workflow-automation", "finance-automation"],
        service_type="AI agents and automation",
    ),
    dict(
        slug="ai-customer-service",
        eyebrow="Customer service automation",
        title="AI customer service agents that cite sources · Realtime Data",
        h1="AI customer service agents you can put in front of customers",
        description="AI customer service automation: agents that answer from your own documents, cite the source, and hand off to a person when unsure. Barcelona, EU.",
        lede="Customer service automation with AI agents that answer enquiries, book appointments and handle documents from your own records. No invented answers, and a person one step away whenever the agent is not certain.",
        phrases=["ai customer service", "ai customer support", "customer service automation", "ai receptionist", "ai answering service", "chatbot for website"],
        problem=("The risk in AI customer service is not a slow answer. It is a confident wrong one, in writing, to a paying customer. Generic chatbots "
                 "make things up because nothing forces them to ground an answer. That is why so many pilots never get switched on."),
        build=[
            ("Enquiry agents for email, web chat and WhatsApp", "An agent reads the enquiry, finds the answer in your policies, prices, availability and past conversations, replies with the source, and escalates anything it cannot ground. The <a href=\"/work#builds\">read only messaging tap</a> lands WhatsApp business conversations in the warehouse without ever writing to the account, so the agent learns from real threads."),
            ("AI receptionist and booking", "Booking, rescheduling, reminders and billing questions handled in the customer's language. The <a href=\"/work#builds\">clinic front desk</a> was built once and configured per clinic, with each node answering a specific complaint quoted from real reviews."),
            ("Call handling", "Transcribe a call while you are still in it, summarise it and file it, without disturbing the call. The <a href=\"/work#builds\">live call transcription</a> build only ever adds read streams to the audio server."),
            ("Hand off that actually works", "Every escalation reaches a named person with the customer's question, the sources the agent found, and what it was unsure about, so the person answers in one reply instead of starting over."),
        ],
        services=["svc-diagnostic", "svc-audit", "svc-systems", "svc-governance"],
        faq=[
            ("Can the agent answer from our own documents and prices?", "Yes, and only from them. It cites the passage or record it used in every answer. If the answer is not in your material, it says so and hands off."),
            ("What channels does it cover?", "Email, website chat, WhatsApp and phone. WhatsApp is read through a tap that never writes to the account, which is the only safe way to do it."),
            ("Does it speak our customers' languages?", "It answers in the language of the enquiry. The clinic front desk build messages patients in their own language."),
            ("What happens when it is wrong?", "It is designed not to answer at all when it cannot ground the answer, and every reply carries its source, so a wrong one is visible and traceable rather than silent."),
        ],
        related=["ai-agents", "ai-for-clinics", "ai-for-real-estate"],
        service_type="AI customer service automation",
    ),
    dict(
        slug="workflow-automation",
        eyebrow="Workflow and IT automation",
        title="Workflow automation with AI agents that last · Realtime Data",
        h1="Workflow automation and IT automation with AI agents",
        description="Workflow automation, IT automation and business process automation with AI agents that leave an evidence trail, pass review, and outlast their builder.",
        lede="Business process automation that goes past RPA: agents that find the data, check what the terms mean, act, and record every step. Built to pass review and to survive the person who built it leaving.",
        phrases=["workflow automation", "it automation", "business process automation", "rpa", "intelligent automation", "it process automation"],
        problem=("Classic RPA breaks the day a screen changes, and a script nobody documented becomes a risk the day its author leaves. Intelligent "
                 "automation fails differently: an agent that improvises on an unusual case does damage confidently. Both problems have the same "
                 "fix, an agent that is grounded in a recorded picture of the system it drives and that stops when the picture and the screen disagree."),
        build=[
            ("Operations agents behind gates", "The <a href=\"/work#builds\">agentic operations platform</a> reconciles deposits and posts them to a ledger every single day. Every node that can move money sits behind a gate that fails closed, and the robot driving the vendor console is grounded in a stored atlas of that interface rather than guessing at the screen."),
            ("Requirements before automation", "Every automation starts as a requirements graph whose leaves each name one function and one test. Nothing ships without an assertion that proves it. See <a href=\"/locations#svc-requirements\">requirements and specification</a>."),
            ("Determinism where it matters", "Steps that must produce the same answer twice are computed, not generated. Models describe, decide and draft; arithmetic, posting and filing are code with tests."),
            ("Runs on your side of the wall", "A <a href=\"/work#builds\">local model gateway</a> serves models on hardware we own, so the automation does not depend on a third party API or send your operational data through one."),
        ],
        services=["svc-diagnostic", "svc-requirements", "svc-systems", "svc-data", "svc-governance"],
        faq=[
            ("Is this RPA?", "It includes what RPA does, driving screens and moving records, but the driver is grounded in a recorded atlas of the interface and stops when the screen disagrees with it. And the decisions around the driving are made by agents that cite their inputs."),
            ("Which systems can it work with?", "Anything with an API, a database, a mailbox or a screen. The deposit platform drives a vendor console that has no API at all."),
            ("How do you keep it from breaking silently?", "Gates that fail closed, tests that assert the outcome of every step, and an evidence trail that a person reviews. Silence is treated as a failure, not a success."),
            ("Who maintains it after you leave?", "It is built to survive that. Specification, tests and the evidence trail are the handover, and a fractional retainer is available if you want the architect on call."),
        ],
        related=["ai-agents", "finance-automation", "ai-customer-service"],
        service_type="Workflow and IT automation",
    ),
    dict(
        slug="finance-automation",
        eyebrow="Finance and back office automation",
        title="Invoice and accounts payable automation with AI · Realtime Data",
        h1="Finance automation: invoices, accounts payable and bookkeeping with AI",
        description="Invoice automation, accounts payable automation and AI bookkeeping where every number traces back to its source and an auditor can see why. GDPR built in.",
        lede="Invoice automation, accounts payable automation and AI for accounting that an auditor can follow: every figure keeps the document line it came from, every posting keeps who approved it, and the arithmetic is code, not a guess.",
        phrases=["invoice automation", "accounts payable automation", "ai bookkeeping", "ai for accounting", "document automation", "data entry automation"],
        problem=("Finance is where a made up number costs the most. An AI that reads an invoice and confidently transposes two digits, or posts to the "
                 "wrong period, creates work for the accountant and a finding for the auditor. Back office automation only pays when every number "
                 "can be traced back and every posting can be explained."),
        build=[
            ("Invoice and document processing", "Invoices, receipts, statements and contracts read into structured records with the source line kept beside every field. Amounts are extracted, then recomputed and checked, never trusted from a single read."),
            ("Posting and reconciliation", "The <a href=\"/work#builds\">agentic operations platform</a> reconciles deposits against a ledger every day and posts them behind gates that fail closed, with two ledgers checked against each other."),
            ("Numbers computed, not described", "In the <a href=\"/work#builds\">tax and accounting canon</a>, the euro impact of each legal lever is computed arithmetically rather than described by a model, beside a citation aware corpus of the law. The same rule applies to every finance agent we build."),
            ("Audit readiness by construction", "Every automated posting carries its source document, the rule applied, the confidence and the approver. See <a href=\"/locations#svc-governance\">AI governance and audit readiness</a>."),
        ],
        services=["svc-diagnostic", "svc-systems", "svc-data", "svc-governance"],
        faq=[
            ("Does it work with our accounting software?", "It works beside it. Extracted and checked records are posted through the software's API or import, and the software stays the system of record."),
            ("How accurate is the extraction?", "Every amount is read, recomputed and cross checked, and anything that does not reconcile goes to a person with the document attached. Accuracy is measured on your documents during the free diagnostic phase, not claimed in advance."),
            ("Is it GDPR compliant?", "Data governance is part of the build: who owns each dataset, where it lives, what it is used for, and that it stays inside your perimeter. The sector regimes that apply to you are written into the specification."),
            ("Can an auditor follow it?", "That is the point. Each posting can show the source, the rule, the approver and the time. Systems that can show a reviewer why they answered the way they did are what we build."),
        ],
        related=["workflow-automation", "ai-agents", "ai-for-clinics"],
        service_type="Finance and back office automation",
    ),
    dict(
        slug="ai-for-clinics",
        eyebrow="Healthcare and clinics",
        title="AI for clinics and healthcare automation · Realtime Data",
        h1="AI for clinics and healthcare practices",
        description="Healthcare automation for clinics: patient scheduling, intake, reminders and billing questions in the patient's language. Records stay in your perimeter.",
        lede="Healthcare automation built for a regulated setting: patient scheduling, intake, reminders and billing questions handled in the patient's language, every answer grounded in your own records, and nothing leaving your perimeter.",
        phrases=["ai for clinics", "healthcare automation", "patient scheduling automation", "ai for doctors", "clinic automation"],
        problem=("A clinic loses hours to the phone, the inbox and the forms, and loses patients to the hold music. AI for doctors and clinics has to do "
                 "that work without ever inventing a medical answer, without leaking a record, and while showing a regulator exactly what it did."),
        build=[
            ("Clinic front desk", "The <a href=\"/work#builds\">clinic front desk</a> handles patient intake: booking, messaging in the patient's language, reminders and billing questions. Built once and configured per clinic, with each node answering a specific complaint quoted from real patient reviews."),
            ("The care journey as one system", "The <a href=\"/work#builds\">virtual care platform</a> models the journey as an explicit stepper from pre visit through to follow up, so every surface knows where the person actually is in their care."),
            ("Administrative, never clinical", "Agents book, remind, explain a bill and file a form. They do not diagnose. Any clinical question goes to a clinician with the patient's message attached."),
            ("Records stay in the building", "Models run on hardware we own or on yours. The evidence trail of every action is kept inside your perimeter, which is what the regulator will ask to see."),
        ],
        services=["svc-diagnostic", "svc-audit", "svc-systems", "svc-data", "svc-governance"],
        faq=[
            ("Does the AI give medical advice?", "No. It handles the administrative work around care. Anything clinical is routed to a clinician with the context attached."),
            ("Which languages does it handle?", "It messages patients in their own language. The clinic front desk was built for multilingual patient populations."),
            ("Where does patient data go?", "Nowhere. Models and data run inside your perimeter, and the evidence trail is stored with you. Data governance is part of the build, under GDPR and the health regimes that apply."),
            ("Can it work with our practice management system?", "It works beside it through its API or import. The practice system stays the record; the agent does the phone, the inbox and the forms."),
        ],
        related=["ai-customer-service", "finance-automation", "ai-agents"],
        service_type="Healthcare and clinic automation",
    ),
    dict(
        slug="ai-for-real-estate",
        eyebrow="Real estate agencies",
        title="AI for real estate agents and agencies, grounded · Realtime Data",
        h1="AI for real estate agents and agencies",
        description="AI for real estate agents: enquiry and viewing automation, listing intelligence and documents from your own data, no invented answers. Barcelona, Alanya.",
        lede="Real estate automation with AI agents that answer enquiries, schedule viewings, keep listings honest and read documents, all from your own data. Offices in Barcelona and Alanya, the first vertical we serve in both.",
        phrases=["ai for real estate agents", "real estate automation", "ai in real estate", "real estate chatbot", "ai for estate agents"],
        problem=("An agency runs on enquiries that arrive at all hours, listings that never quite agree across portals, and documents that have to be right. "
                 "A real estate chatbot that invents a price or a floor area costs a deal. The useful version answers from the listing record, "
                 "cites it, and books the viewing."),
        build=[
            ("Enquiry and viewing agents", "An agent reads the enquiry from the portal, the website, email or WhatsApp, answers from the listing record with the source, proposes viewing slots, and hands anything unusual to the agent on duty with the thread attached."),
            ("Listing intelligence", "The <a href=\"/work#builds\">real estate intelligence</a> build resolves one physical property across several portals that never agree, then joins it to the public administrative record, so an asking price can be tested against what is actually registered."),
            ("The inventory underneath", "The <a href=\"/work#builds\">property inventory crawler</a> builds the full data inventory that matching, investor packs and comparables are later assembled from, under a hard storage ceiling."),
            ("Documents and packs", "Contracts, mandates and investor packs read and drafted with every figure traced to its source record."),
        ],
        services=["svc-diagnostic", "svc-audit", "svc-systems", "svc-data"],
        faq=[
            ("Does it work with the portals we list on?", "Yes. Listings are read from the portals and the website, resolved to one physical property, and kept in one inventory the agents answer from."),
            ("Can it answer in Russian or English as well as Spanish and Turkish?", "It answers in the language of the enquiry. The Alanya office works with agencies whose clients write in Russian and English."),
            ("Is the first step really free?", "In Alanya the audit and consultation is free: where AI pays off first, what it needs, and what to do next. Everywhere else the six minute readiness diagnostic is free and needs no sign up."),
            ("What about lead generation?", "Agents qualify and answer the leads you already receive within minutes, at any hour, which is where most agencies lose them. Advertising is not something we sell."),
        ],
        related=["ai-customer-service", "ai-agents", "workflow-automation"],
        service_type="Real estate automation",
    ),
]

SERVICE_NAMES = {
    "svc-diagnostic": "AI readiness diagnostic and data roadmap",
    "svc-audit": "AI audit and consultation",
    "svc-requirements": "Requirements and specification",
    "svc-systems": "Production AI systems",
    "svc-data": "Data governance and data platforms",
    "svc-governance": "AI governance and audit readiness",
    "svc-fractional": "Fractional data and AI leadership",
}

CSS = """
:root{
  --blue:#0078d4; --blue-hover:#106ebe; --blue-press:#005a9e; --blue-link:#0067b8;
  --ink:#0e1726; --text:#262626; --muted:#616161;
  --chip-bg:#e6effd; --chip-line:#2a446f;
  --surface:#fff; --tint:#eff6fb; --line:#e3e3e3; --line-strong:#8a8886;
  --display:"Segoe UI Variable Display","Segoe UI",SegoeUI,Selawik,"Open Sans","Helvetica Neue",Helvetica,Arial,sans-serif;
  --sans:"Segoe UI Variable Text","Segoe UI",SegoeUI,Selawik,"Open Sans","Helvetica Neue",Helvetica,Arial,sans-serif;
}
*{box-sizing:border-box;border-radius:0}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--surface);color:var(--text);font-family:var(--sans);font-size:16px;line-height:1.5;letter-spacing:-.03em}
h1,h2,h3,h4{font-family:var(--display);color:var(--ink);letter-spacing:-.02em;margin:0}
a{color:var(--blue-link)}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
.topbar{border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--surface);z-index:20}
.topbar .wrap{display:flex;align-items:center;gap:16px;height:56px}
.brand{font-family:var(--display);font-weight:600;color:var(--ink);text-decoration:none;font-size:15px}
.brand span{color:var(--blue)}
.topbar nav{margin-left:auto;font-size:14px;display:flex;gap:18px;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
.topbar nav::-webkit-scrollbar{display:none}
.topbar nav a{color:var(--muted);text-decoration:none}
.topbar nav a:hover{color:var(--blue-link)}
.topbar nav a.on{color:var(--ink);font-weight:600}
.rule4{display:flex;height:5px}
.rule4 i{flex:1}
.masthead{text-align:center;padding:44px 0 26px}
.masthead .eyebrow{font-size:12px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--blue-link);margin-bottom:12px}
.masthead h1{font-size:40px;line-height:1.1;font-weight:600;display:inline-block;max-width:22ch}
.masthead h1:after{content:"";display:block;height:3px;background:var(--blue);margin:14px auto 0;width:64px}
.masthead p{max-width:66ch;margin:16px auto 0;color:var(--text);font-size:17px}
.masthead .acts{justify-content:center;margin-top:22px}
.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:18px}
.chip{font-size:12.5px;font-weight:600;color:var(--chip-line);background:var(--chip-bg);padding:5px 11px}
.btn{display:inline-flex;align-items:center;gap:8px;font-family:var(--sans);font-size:15px;font-weight:600;padding:11px 17px;border:1px solid transparent;cursor:pointer;text-decoration:none}
.btn-primary{background:var(--blue);color:#fff}
.btn-primary:hover{background:var(--blue-hover);color:#fff}
.btn-secondary{background:transparent;color:var(--ink);border-color:var(--line-strong)}
.btn-secondary:hover{background:#f3f3f3;border-color:var(--ink)}
.acts{display:flex;flex-wrap:wrap;gap:10px}
.body{padding-bottom:56px}
.body h2{font-size:23px;font-weight:600;margin:38px 0 6px}
.body h2 .bar{display:block;width:36px;height:3px;background:var(--blue);margin-bottom:10px}
.body p{margin:0 0 12px;max-width:66ch}
.two{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:32px;align-items:start}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px}
.card{border:1px solid var(--line);padding:16px 18px}
.card h3{font-size:16px;font-weight:600;margin-bottom:6px}
.card p{margin:0;font-size:14.5px;max-width:none}
.trust{display:grid;grid-template-columns:1fr 1fr;gap:12px 22px;margin-top:8px}
.trust div{border-left:3px solid var(--blue);padding-left:12px}
.trust b{display:block;color:var(--ink);font-size:15px;margin-bottom:3px}
.trust span{font-size:14px;color:var(--text)}
.svclist{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:6px}
.svclist a{text-decoration:underline;text-underline-offset:2px;text-decoration-color:rgba(0,103,184,.45)}
.faq details{border-top:1px solid var(--line);padding:12px 0}
.faq details:last-of-type{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;font-weight:600;color:var(--ink);font-size:16px;list-style:none;display:flex;justify-content:space-between;gap:12px}
.faq summary::-webkit-details-marker{display:none}
.faq summary:after{content:"+";color:var(--blue);font-weight:400}
.faq details[open] summary:after{content:"\\2212"}
.faq details p{margin:8px 0 0;max-width:70ch}
.cta{background:var(--ink);color:#c6d2e2;padding:22px;position:sticky;top:72px}
.cta h3{color:#fff;font-size:18px;margin-bottom:8px}
.cta p{font-size:14px;margin:0 0 16px}
.cta .btn{display:block;text-align:center}
.cta .btn+.btn{margin-top:10px}
.cta .btn-secondary{color:#fff;border-color:#5a6b85}
.cta .btn-secondary:hover{background:#1b2942;border-color:#fff;color:#fff}
.related{margin-top:22px;font-size:14px}
.related{border-top:1px solid #5a6b85;padding-top:8px}
.related a{display:block;padding:7px 0;color:#c6d2e2;text-decoration:none;font-weight:600}
.related a:before{content:"Also: ";font-weight:400;color:#8fb8e8}
.related a:hover{color:#fff}
footer{border-top:1px solid var(--line);padding:26px 0 46px;font-size:13px;color:var(--muted)}
footer a{color:var(--muted)}
@media(max-width:900px){
  .two,.cards,.trust{grid-template-columns:1fr}
  .cta{position:static}
  .masthead h1{font-size:30px}
  .topbar nav{gap:12px;font-size:13px}
  .topbar nav a.m-hide{display:none}
}
"""

NAV = ('<nav><a href="/diagnostic">Free diagnostic</a><a href="/roadmap" class="m-hide">The roadmap</a>'
       '<a href="/work" class="m-hide">The work</a><a href="/locations">Offices</a><a href="/ai-agents" class="on">AI agents</a></nav>')

FOOTER = """<footer><div class="wrap">
  Realtime Data Solutions · <a href="/locations#barcelona">Barcelona</a> · <a href="/locations#alanya">Alanya</a> ·
  <a href="/roadmap">The roadmap</a> ·
  <a href="/diagnostic">Free diagnostic</a> ·
  <a href="/work">The work</a> ·
  <a href="/#contact">Contact</a> ·
  <a href="https://www.instagram.com/real_time_data_solutions/" target="_blank" rel="noopener">Instagram</a>
</div></footer>"""

ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='4' fill='%23ffffff'/%3E"
        "%3Cg fill='%230078d4'%3E%3Crect x='4' y='18' width='4' height='10' rx='1'/%3E%3Crect x='11' y='11' width='4' height='17' rx='1'/%3E"
        "%3Crect x='18' y='4' width='4' height='24' rx='1'/%3E%3C/g%3E%3Ccircle cx='26.5' cy='6.5' r='2.6' fill='%233ec3c9'/%3E%3C/svg%3E")

BY_SLUG = {s["slug"]: s for s in SEGMENTS}


def esc(t: str) -> str:
    return html.escape(t, quote=True)


def strip_tags(t: str) -> str:
    return re.sub(r"<[^>]+>", "", t)


def schema(seg: dict) -> str:
    url = f"https://realtimedata.ai/{seg['slug']}"
    g = [
        {"@type": "WebPage", "@id": url, "url": url, "name": strip_tags(seg["title"]),
         "description": seg["description"], "isPartOf": {"@id": "https://realtimedata.ai/#site"},
         "about": {"@id": "https://realtimedata.ai/#org"}, "dateModified": TODAY, "inLanguage": "en"},
        {"@type": "Service", "@id": url + "#service", "name": seg["h1"], "serviceType": seg["service_type"],
         "description": seg["description"], "url": url,
         "provider": {"@id": "https://realtimedata.ai/#org"},
         "areaServed": [{"@type": "Country", "name": "Spain"}, {"@type": "Country", "name": "Türkiye"},
                        {"@type": "AdministrativeArea", "name": "European Union"}],
         "availableChannel": {"@type": "ServiceChannel", "serviceUrl": "https://realtimedata.ai/diagnostic", "name": "Free AI readiness diagnostic"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Realtime Data", "item": "https://realtimedata.ai/"},
            {"@type": "ListItem", "position": 2, "name": seg["h1"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in seg["faq"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, indent=1)


def render(seg: dict) -> str:
    url = f"https://realtimedata.ai/{seg['slug']}"
    chips = "".join(f'<span class="chip">{esc(p)}</span>' for p in seg["phrases"])
    cards = "".join(f'<div class="card"><h3>{esc(h)}</h3><p>{p}</p></div>' for h, p in seg["build"])
    trust = "".join(f"<div><b>{esc(b)}</b><span>{esc(t)}</span></div>" for b, t in TRUST)
    svcs = "".join(f'<li><a href="/locations#{s}">{esc(SERVICE_NAMES[s])}</a></li>' for s in seg["services"])
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in seg["faq"])
    related = "".join(f'<a href="/{r}">{esc(BY_SLUG[r]["h1"])}</a>' for r in seg["related"])
    nav = NAV.replace(' class="on"', "").replace('<a href="/ai-agents">', '<a href="/ai-agents" class="on">') if seg["slug"] == "ai-agents" else NAV.replace(' class="on"', "")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(seg['title'])}</title>
<meta name="description" content="{esc(seg['description'])}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0078d4">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(seg['title'])}">
<meta property="og:description" content="{esc(seg['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://realtimedata.ai/img/og-realtimedata.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Realtime Data: AI agents and automation for your business. Barcelona and Alanya.">
<meta property="og:site_name" content="Realtime Data">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(seg['title'])}">
<meta name="twitter:description" content="{esc(seg['description'])}">
<meta name="twitter:image" content="https://realtimedata.ai/img/og-realtimedata.png">
<link rel="icon" href="{ICON}">
<script type="application/ld+json">
{schema(seg)}
</script>
<style>{CSS}</style>
</head>
<body>
<header class="topbar"><div class="wrap">
  <a class="brand" href="/">Realtime<span>Data</span></a>
  {nav}
</div></header>
<div class="rule4"><i style="background:#F25022"></i><i style="background:#7FBA00"></i><i style="background:#00A4EF"></i><i style="background:#FFB900"></i></div>

<div class="wrap">
  <div class="masthead">
    <div class="eyebrow">{esc(seg['eyebrow'])}</div>
    <h1>{esc(seg['h1'])}</h1>
    <p>{esc(seg['lede'])}</p>
    <div class="chips">{chips}</div>
    <div class="acts">
      <a class="btn btn-primary" href="/diagnostic">Start the free diagnostic</a>
      <a class="btn btn-secondary" href="/#contact">Talk to the architect</a>
    </div>
  </div>

  <div class="body">
    <div class="two">
      <main>
        <h2><span class="bar"></span>Why most of it never goes live</h2>
        <p>{esc(seg['problem'])}</p>
        <p>The fix is the same five phase method behind every one of the twenty-seven systems on <a href="/work">the work page</a>: someone owns the outcome, the data is found, the definitions are agreed, the real process leaves a record, and only then does anything ship. The free <a href="/diagnostic">AI readiness diagnostic</a> tells you which phase you are in.</p>

        <h2><span class="bar"></span>What we build for this</h2>
        <div class="cards">{cards}</div>

        <h2><span class="bar"></span>How it stays trustworthy</h2>
        <p>Grounded, trustworthy AI is not a slogan here. It is five rules every agent we ship has to pass.</p>
        <div class="trust">{trust}</div>

        <h2><span class="bar"></span>The services behind it</h2>
        <p>From the seven <a href="/locations#services">AI consultancy services</a> offered from Barcelona and Alanya, these are the ones this work draws on.</p>
        <ul class="svclist">{svcs}</ul>

        <h2><span class="bar"></span>Questions people ask</h2>
        <div class="faq">{faq}</div>
      </main>

      <aside>
        <div class="cta">
          <h3>Start free, in six minutes</h3>
          <p>Fourteen questions at most, no sign up. The diagnostic names the phase you are in and what to fix first, and every engagement is scoped in writing after it.</p>
          <a class="btn btn-primary" href="/diagnostic">Get my roadmap position</a>
          <a class="btn btn-secondary" href="/locations">Barcelona and Alanya offices</a>
          <div class="related">{related}</div>
        </div>
      </aside>
    </div>
  </div>
</div>

{FOOTER}
</body>
</html>
"""


def update_sitemap(slugs: list[str]) -> None:
    p = PUBLIC / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    for slug in slugs:
        loc = f"https://realtimedata.ai/{slug}"
        block = f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
        if loc + "</loc>" in s:
            s = re.sub(r"  <url>\n    <loc>" + re.escape(loc) + r"</loc>.*?</url>\n", block, s, flags=re.S)
        else:
            s = s.replace("</urlset>", block + "</urlset>")
    p.write_text(s, encoding="utf-8")


def reinstall(name: str) -> None:
    installer = ROOT / "scripts" / name
    r = subprocess.run([sys.executable, str(installer), "--install"], capture_output=True, text=True)
    print(f"  {name}: " + (r.stdout.strip().splitlines() or ["no output"])[-1])
    if r.returncode:
        print("! " + r.stderr.strip()[:300])


def check(seg: dict, out: str) -> list[str]:
    bad = []
    if len(seg["title"]) > 66:
        bad.append(f"title {len(seg['title'])} chars")
    if len(seg["description"]) > 155:
        bad.append(f"description {len(seg['description'])} chars")
    text = strip_tags(out)
    for ch in "—–|":
        if ch in text:
            bad.append(f"contains {ch!r}")
    words = len(re.findall(r"\w+", strip_tags(re.sub(r"<script.*?</script>|<style.*?</style>", " ", out, flags=re.S))))
    if words < 500:
        bad.append(f"only {words} words")
    for ph in seg["phrases"][:3]:
        if ph.lower() not in text.lower():
            bad.append(f"phrase missing from body: {ph}")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    problems = 0
    for seg in SEGMENTS:
        out = render(seg)
        bad = check(seg, out)
        words = len(re.findall(r"\w+", strip_tags(re.sub(r"<script.*?</script>|<style.*?</style>", " ", out, flags=re.S))))
        print(f"/{seg['slug']:20} title={len(seg['title'])} desc={len(seg['description'])} words={words} " + ("OK" if not bad else "; ".join(bad)))
        problems += bool(bad)
        if not a.check:
            (PUBLIC / f"{seg['slug']}.html").write_text(out, encoding="utf-8")
    if a.check:
        sys.exit(1 if problems else 0)
    update_sitemap([s["slug"] for s in SEGMENTS])
    for name in ("visitor_beacon.py", "social_fabs.py", "google_tag.py"):
        reinstall(name)


if __name__ == "__main__":
    main()
