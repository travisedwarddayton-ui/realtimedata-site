#!/usr/bin/env python3
"""Put the Google tag for the Google Ads account (AW-326386370) on every page of
the site, immediately after <head>, and keep it there.

Same shape as visitor_beacon.py and social_fabs.py: one canonical block between
two marker comments. Idempotent: a page already carrying the current block is
left alone; a page carrying an older variant has it replaced.

    scripts/google_tag.py --install
    scripts/google_tag.py --check
    scripts/google_tag.py --remove

Google's instruction (Ads > Goals > Conversions > Google tag > Install manually,
2026-09-05): "Copy and paste it in the code of every page of your website,
immediately after the <head> element. Don't add more than one Google tag to each
page."

What differs from the snippet Google hands out: a Consent Mode v2 default that
denies cookies for visitors in the EEA, the UK and Switzerland, called before the
tag loads, which is the order Google's own guide requires. The site has no cookie
banner, so without that default the tag would set advertising cookies on Spanish
and EU visitors with no consent. With it, the tag still fires cookieless pings and
Google models the conversions. Visitors elsewhere get the tag as Google ships it.
Drop the region list from CONSENT_REGIONS to apply the denial everywhere, or empty
the block to remove it, then re-run --install.

The roadmap generator in ai-readiness-diagnostic calls --install after it writes
its pages, as it does for the beacon and the buttons, so regenerated pages never
lose the tag.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
TAG_ID = "AW-326386370"
MARK_OPEN, MARK_CLOSE = "<!--google-tag-->", "<!--/google-tag-->"

# EU 27, then the three other EEA states, then the UK and Switzerland.
CONSENT_REGIONS = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU",
    "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES",
    "SE", "IS", "LI", "NO", "GB", "CH",
]


def block() -> str:
    regions = ", ".join(f"'{r}'" for r in CONSENT_REGIONS)
    return (
        f"{MARK_OPEN}\n"
        "<!-- Google tag (gtag.js) -->\n"
        "<script>\n"
        "  window.dataLayer = window.dataLayer || [];\n"
        "  function gtag(){dataLayer.push(arguments);}\n"
        "  gtag('consent', 'default', {\n"
        "    'ad_storage': 'denied',\n"
        "    'ad_user_data': 'denied',\n"
        "    'ad_personalization': 'denied',\n"
        "    'analytics_storage': 'denied',\n"
        f"    'region': [{regions}]\n"
        "  });\n"
        "</script>\n"
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={TAG_ID}"></script>\n'
        "<script>\n"
        "  gtag('js', new Date());\n"
        f"  gtag('config', '{TAG_ID}');\n"
        "</script>\n"
        f"{MARK_CLOSE}\n"
    )


MARKED_RE = re.compile(re.escape(MARK_OPEN) + r".*?" + re.escape(MARK_CLOSE) + r"\n?", re.S)
HEAD_RE = re.compile(r"<head(?:\s[^>]*)?>\n?", re.I)


def strip(html: str) -> str:
    return MARKED_RE.sub("", html)


def pages() -> list[Path]:
    return sorted(p for p in PUBLIC.rglob("*.html") if p.name != "index.consultancy.bak.html")


def install() -> None:
    want = block()
    added = replaced = same = skipped = 0
    for page in pages():
        html = page.read_text(encoding="utf-8")
        if want in html and html.count("googletagmanager.com/gtag/js") == 1:
            same += 1
            continue
        had = bool(MARKED_RE.search(html))
        bare = strip(html)
        m = HEAD_RE.search(bare)
        if not m:
            skipped += 1
            print(f"  no <head>, skipped: {page.relative_to(PUBLIC)}")
            continue
        if "googletagmanager.com/gtag/js" in bare:
            skipped += 1
            print(f"  already carries a Google tag outside the markers, skipped: {page.relative_to(PUBLIC)}")
            continue
        out = bare[:m.end()] + want + bare[m.end():]
        cs = re.search(r"<meta\s+charset", out, re.I)
        if cs and len(out[:cs.start()].encode("utf-8")) > 1024:
            # The charset declaration must sit in the first 1024 bytes or browsers may sniff the encoding.
            skipped += 1
            print(f"  tag would push <meta charset> past 1024 bytes, skipped: {page.relative_to(PUBLIC)}")
            continue
        page.write_text(out, encoding="utf-8")
        replaced += had
        added += not had
    print(f"{len(pages())} pages: {added} added, {replaced} replaced, {same} already current, {skipped} skipped")


def remove() -> None:
    n = 0
    for page in pages():
        html = page.read_text(encoding="utf-8")
        out = strip(html)
        if out != html:
            page.write_text(out, encoding="utf-8")
            n += 1
    print(f"removed from {n} pages")


def check() -> None:
    want = block()
    have, stale, missing, doubled = [], [], [], []
    for p in pages():
        html = p.read_text(encoding="utf-8")
        n = html.count("googletagmanager.com/gtag/js")
        if want in html and n == 1:
            have.append(p)
        elif MARK_OPEN in html:
            stale.append(p.relative_to(PUBLIC))
        else:
            missing.append(p.relative_to(PUBLIC))
        if n > 1:
            doubled.append(p.relative_to(PUBLIC))
    print(f"{len(have)} of {len(pages())} pages carry the current tag; {len(stale)} stale, {len(missing)} missing, {len(doubled)} with more than one tag")
    for label, items in (("stale", stale), ("missing", missing), ("doubled", doubled)):
        for m in items[:12]:
            print(f"  {label}: {m}")
        if len(items) > 12:
            print(f"  and {len(items) - 12} more {label}")
    if stale or missing or doubled:
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--install", action="store_true")
    g.add_argument("--remove", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.install:
        install()
    elif a.remove:
        remove()
    else:
        check()


if __name__ == "__main__":
    main()
