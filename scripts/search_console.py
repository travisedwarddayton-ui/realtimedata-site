#!/usr/bin/env python3
"""What Google knows about realtimedata.ai, from Search Console.

    scripts/search_console.py                # sitemap status, index status of the key pages, 90 days of search performance
    scripts/search_console.py --days 28
    scripts/search_console.py --submit       # (re)submit the sitemap

Auth: Application Default Credentials for travisedwarddayton@gmail.com with the
webmasters scope (created 2026-09-05 with ~/bin/google-search-login; the credential
is also in Proton Pass, "Google ADC (Search Console + Site Verification)"). The
domain property sc-domain:realtimedata.ai already existed and the account owns it.
Google offers no API that requests indexing for ordinary pages; that button lives
in the Search Console UI only.
"""
import argparse, datetime, json, subprocess, urllib.request, urllib.parse, sys

SITE = "sc-domain:realtimedata.ai"
PROJECT = "our-dominion-405118"
PAGES = ["/", "/work", "/diagnostic", "/roadmap", "/apostles", "/partners", "/locations", "/alanya"]


def token() -> str:
    return subprocess.run(["gcloud", "auth", "application-default", "print-access-token"],
                          capture_output=True, text=True, check=True).stdout.strip()


def call(method: str, url: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {token()}", "x-goog-user-project": PROJECT,
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        return {"error": json.loads(e.read())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--submit", action="store_true")
    a = ap.parse_args()
    s = urllib.parse.quote(SITE, safe="")
    base = f"https://searchconsole.googleapis.com/webmasters/v3/sites/{s}"
    if a.submit:
        print("submit sitemap:", call("PUT", base + "/sitemaps/" + urllib.parse.quote("https://realtimedata.ai/sitemap.xml", safe="")) or "ok")
    print("SITEMAPS")
    for sm in call("GET", base + "/sitemaps").get("sitemap", []):
        print(f"  {sm.get('path')}  submitted {sm.get('lastSubmitted','-')[:16]}  downloaded {sm.get('lastDownloaded','-')[:16]}  pending={sm.get('isPending')}  errors={sm.get('errors')}  warnings={sm.get('warnings')}")
    print("INDEX STATUS")
    for p in PAGES:
        r = call("POST", "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                 {"inspectionUrl": "https://realtimedata.ai" + p, "siteUrl": SITE})
        i = r.get("inspectionResult", {}).get("indexStatusResult", {})
        print(f"  {p:<12} {i.get('coverageState', r.get('error', {}).get('message', '?')):<40} last crawl {(i.get('lastCrawlTime') or '-')[:10]}")
    end = datetime.date.today() - datetime.timedelta(days=1)
    start = end - datetime.timedelta(days=a.days)
    for dim in ("page", "query", "country"):
        rows = call("POST", base + "/searchAnalytics/query",
                    {"startDate": start.isoformat(), "endDate": end.isoformat(), "dimensions": [dim], "rowLimit": 25}).get("rows", [])
        print(f"SEARCH PERFORMANCE by {dim}, {start} to {end}: {len(rows)} rows")
        for r in rows:
            print(f"  clicks {r['clicks']:>4}  impressions {r['impressions']:>6}  position {r['position']:>5.1f}  {r['keys'][0]}")


if __name__ == "__main__":
    main()
