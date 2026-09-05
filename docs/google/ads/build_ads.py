import csv, sys, json
CAMPAIGN = "Search: AI automation (EU)"
BASE = "https://realtimedata.ai/"
GROUPS = {
 "AI agents and automation": dict(url=BASE+"ai-agents", path=("Automation","Barcelona"),
  kw=["ai agents","ai agents for business","ai agent for business","ai automation","ai automation agency","ai automation services","ai automation company","ai automation consulting","agentic ai","ai workflow automation","workflow automation","ai consulting","ai consultant","ai consulting services","ai consulting firm","ai implementation","ai integration services","ai solutions for business","ai for small business"],
  h=["AI Agents for Your Business","AI Automation Agency","AI Automation Services","Agentic AI That Ships","AI Consulting in Barcelona","Grounded, Trustworthy AI","AI That Cites Its Sources","27 Systems in Production","Free AI Readiness Diagnostic","14 Questions, 6 Minutes, Free","Remote Across the EU","AI That Refuses to Invent","Runs Inside Your Perimeter","Start With a Free Roadmap","Talk to the Architect"],
  d=["AI agents that run enquiries, documents and bookings, cite their sources and stop to ask.","27 production systems built, most in regulated industries. Start with the free diagnostic.","Grounded, trustworthy AI for companies whose AI works in a demo and dies before go live.","Barcelona studio, remote across the EU. Scoped in writing after the free diagnostic."]),
 "Customer service automation": dict(url=BASE+"ai-customer-service", path=("Customer","Service"),
  kw=["ai customer service","ai customer support","customer service automation","ai chatbot for business","chatbot for website","ai receptionist","ai phone agent","ai answering service","ai call answering","ai for customer support"],
  h=["AI Customer Service Agents","AI Customer Support That Cites","Customer Service Automation","AI Receptionist for Business","AI Phone Agent, Built for You","Answers Every Enquiry, Cited","Stops and Asks When Unsure","No Made Up Answers, Ever","Free AI Readiness Diagnostic","27 Systems in Production","Built in Barcelona, EU Remote","Chatbot for Your Website","Your Data Stays With You","Start With a Free Diagnostic","Talk to the Architect"],
  d=["Customer service AI that answers from your documents, cites the source, and escalates.","No invented answers in front of customers. Assistants that stop and ask when unsure.","27 production systems built. Free diagnostic first: where AI pays off and what to fix.","Barcelona studio, remote across the EU. Scoped in writing after the free diagnostic."]),
 "IT and operations automation": dict(url=BASE+"workflow-automation", path=("Workflow","Automation"),
  kw=["it automation","it process automation","rpa","robotic process automation","business process automation","process automation","intelligent automation","help desk automation","ai workflow","automation consulting"],
  h=["IT Automation With AI Agents","Workflow Automation That Lasts","Business Process Automation","RPA and AI, Built to Last","IT Process Automation","Agentic Workflows for Ops","Every Step Leaves a Record","Passes Review and Audit","Survives the Builder Leaving","27 Systems in Production","Free AI Readiness Diagnostic","Grounded, Trustworthy AI","Runs Inside Your Perimeter","AI Consulting in Barcelona","Talk to the Architect"],
  d=["AI agents that find the data, check the definitions, act, and leave an evidence trail.","Built to pass review and to survive the person who built it leaving. 27 systems shipped.","Free diagnostic names why your automation is not paying off and what to fix first.","Barcelona studio, remote across the EU. Scoped in writing after the free diagnostic."]),
 "Finance and back office": dict(url=BASE+"finance-automation", path=("Finance","Automation"),
  kw=["ai in finance","finance automation","invoice automation","invoice processing automation","accounts payable automation","ai bookkeeping","ai accounting","document automation","ai document processing","data entry automation"],
  h=["Invoice Automation With AI","Accounts Payable Automation","AI Bookkeeping That Cites","Document Automation With AI","Finance Automation for SMEs","AI in Finance, Audit Ready","Data Entry Automation","Every Number Traces Back","Shows the Auditor Why","27 Systems in Production","Free AI Readiness Diagnostic","Grounded, Trustworthy AI","Your Data Stays With You","Built in Barcelona, EU Remote","Talk to the Architect"],
  d=["Invoice, document and data entry automation where every number traces back to its source.","AI that can show a reviewer or an auditor why it answered the way it did. GDPR built in.","27 production systems built, most in regulated industries. Start with the free diagnostic.","Barcelona studio, remote across the EU. Scoped in writing after the free diagnostic."]),
 "Healthcare and clinics": dict(url=BASE+"ai-for-clinics", path=("Healthcare","AI"),
  kw=["ai in healthcare","healthcare automation","ai for clinics","ai for doctors","patient scheduling automation","ai for dental offices","medical practice automation","clinic automation"],
  h=["AI for Clinics and Practices","Healthcare Automation With AI","AI in Healthcare, Grounded","Patient Scheduling Automation","AI for Doctors, Cited Answers","No Invented Answers, Ever","Built for Regulated Settings","Data Stays in Your Perimeter","27 Systems in Production","Free AI Readiness Diagnostic","Grounded, Trustworthy AI","Shows the Auditor Why","Built in Barcelona, EU Remote","GDPR Built In","Talk to the Architect"],
  d=["Clinic automation for scheduling, documents and enquiries. Answers cite the source.","Healthcare AI for regulated settings: evidence trail kept inside your perimeter. GDPR.","27 production systems built, most in regulated industries. Start with the free diagnostic.","Barcelona studio, remote across the EU. Scoped in writing after the free diagnostic."]),
 "Real estate agencies": dict(url=BASE+"ai-for-real-estate", path=("Real-Estate","AI"),
  kw=["ai in real estate","ai for real estate agents","real estate automation","real estate chatbot","ai for real estate","real estate lead generation ai","ai for estate agents","property management automation"],
  h=["AI for Real Estate Agents","Real Estate Automation With AI","AI in Real Estate, Grounded","Real Estate Chatbot, Cited","Enquiries Answered, Cited","Listings, Leads and Viewings","Stops and Asks When Unsure","Free AI Readiness Diagnostic","Free Audit in Alanya","Barcelona and Alanya Offices","27 Systems in Production","Grounded, Trustworthy AI","Your Data Stays With You","English or Russian","Talk to the Architect"],
  d=["AI agents for agencies: enquiries, listings, viewings and documents, from your own data.","No invented answers in front of clients. Assistants that cite the source or stop and ask.","27 production systems built. Free first step: an audit that says where AI pays off first.","Offices in Barcelona and Alanya, remote across the EU. Enquiries in English or Russian."]),
}
NEG = ["medical diagnosis","diagnosis","jobs","job","salary","career","course","courses","certification","certificate","tutorial","free ai","what is","definition","meaning","pdf","ppt","reddit","github","open source","python","langchain","openai","chatgpt","download","app","apps","stock","stocks","degree","university","wikipedia","youtube"]
BAD = set("—–-|")
errs = []
for g, spec in GROUPS.items():
    assert len(spec["h"]) == 15 and len(spec["d"]) == 4, g
    if len(set(spec["h"])) != 15: errs.append(f"{g}: duplicate headline")
    for h in spec["h"]:
        if len(h) > 30: errs.append(f"{g}: headline {len(h)} chars: {h}")
        if BAD & set(h): errs.append(f"{g}: dash in headline: {h}")
        if "!" in h: errs.append(f"{g}: exclamation in headline: {h}")
    for d in spec["d"]:
        if len(d) > 90: errs.append(f"{g}: description {len(d)} chars: {d}")
        if BAD & set(d): errs.append(f"{g}: dash in description: {d}")
    for p in spec["path"]:
        if len(p) > 15: errs.append(f"{g}: path {p}")
    for k in spec["kw"]:
        if BAD & set(k): errs.append(f"{g}: dash in keyword {k}")
if errs:
    print("\n".join(errs)); sys.exit(1)
# Google Ads Editor style CSV
cols = ["Campaign","Ad Group","Keyword","Criterion Type","Ad type","Final URL","Path 1","Path 2"] + [f"Headline {i}" for i in range(1,16)] + [f"Description {i}" for i in range(1,5)] + ["Status"]
rows = []
for g, spec in GROUPS.items():
    for k in spec["kw"]:
        rows.append({"Campaign":CAMPAIGN,"Ad Group":g,"Keyword":k,"Criterion Type":"Phrase","Status":"Enabled"})
    r = {"Campaign":CAMPAIGN,"Ad Group":g,"Ad type":"Responsive search ad","Final URL":spec["url"],"Path 1":spec["path"][0],"Path 2":spec["path"][1],"Status":"Enabled"}
    for i,h in enumerate(spec["h"],1): r[f"Headline {i}"]=h
    for i,d in enumerate(spec["d"],1): r[f"Description {i}"]=d
    rows.append(r)
for n in NEG:
    rows.append({"Campaign":CAMPAIGN,"Keyword":n,"Criterion Type":"Negative Phrase","Status":"Enabled"})
with open("google_ads_import.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for r in rows: w.writerow({c:r.get(c,"") for c in cols})
# Paste sheet
with open("PASTE_SHEET.md","w") as f:
    f.write(f"# Google Ads paste sheet, {CAMPAIGN}\n\nRename the campaign column in google_ads_import.csv to the exact name of the existing campaign before importing, or import as is to create a new one.\n\n")
    for g, spec in GROUPS.items():
        f.write(f"## Ad group: {g}\nFinal URL: {spec['url']}  Path: {spec['path'][0]} / {spec['path'][1]}\n\n### Keywords (phrase match)\n```\n" + "\n".join(spec["kw"]) + "\n```\n\n### Headlines (15)\n```\n" + "\n".join(spec["h"]) + "\n```\n\n### Descriptions (4)\n```\n" + "\n".join(spec["d"]) + "\n```\n\n")
    f.write("## Campaign negatives (phrase)\n```\n" + "\n".join(NEG) + "\n```\n")
print(f"{len(rows)} rows: {sum(len(s['kw']) for s in GROUPS.values())} keywords, {len(GROUPS)} ads, {len(NEG)} negatives; all headlines 30 or under, descriptions 90 or under, no dashes")
