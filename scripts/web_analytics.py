"""Put Cloudflare Web Analytics on every page of the site, and keep it there.

Cloudflare can inject the beacon at the edge, but only for a hostname it
proxies. This apex is DNS only, because it resolves to Firebase Hosting and the
zone deliberately proxies nothing except the tunnel, so the beacon is installed
the manual way: one script tag before </body> on every page.

Idempotent. A page that already carries the beacon is left alone unless the
token changed, in which case the token is corrected in place.

    scripts/web_analytics.py --create              # make the site in Cloudflare, needs an API token
    scripts/web_analytics.py --token <site-token>  # install a token you already have
    scripts/web_analytics.py --check               # what is installed right now
    scripts/web_analytics.py --remove              # take it all out again

The Cloudflare API token comes from ~/.config/cloudflare/apostles.env and needs
Account > Account Settings > Edit for --create (checked 2026-09-05: the token
in that file does not have it, and the call answers "Authentication error"). Installing a token you paste in
needs no API access at all.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
CF_ENV = Path.home() / ".config" / "cloudflare" / "apostles.env"
ZONE_NAME = "realtimedata.ai"

BEACON_SRC = "https://static.cloudflareinsights.com/beacon.min.js"
# Matches the tag whatever the token is, so a re-run can find and correct it.
# The tag owns its own line and the newline that ends it, so installing and
# removing are exact inverses and a round trip leaves the file byte identical.
BEACON_RE = re.compile(
    r'[ \t]*<script defer src="' + re.escape(BEACON_SRC) +
    r'" data-cf-beacon=\'\{"token": "(?P<token>[0-9a-f]+)"\}\'></script>\n?')


def beacon_tag(token: str) -> str:
    return ('<script defer src="' + BEACON_SRC +
            '" data-cf-beacon=\'{"token": "' + token + '"}\'></script>\n')


# --------------------------------------------------------------------------- #
def cf_env() -> dict:
    if not CF_ENV.exists():
        sys.exit(f"No Cloudflare credentials at {CF_ENV}")
    out = {}
    for line in CF_ENV.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def cf_call(method: str, path: str, token: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read())


def create_site() -> str:
    """Creates (or finds) the Web Analytics site and returns its beacon token."""
    env = cf_env()
    api, account = env["CLOUDFLARE_API_TOKEN"], env["CLOUDFLARE_ACCOUNT_ID"]

    zones = cf_call("GET", f"/zones?name={ZONE_NAME}", api)
    if not zones.get("success") or not zones["result"]:
        sys.exit(f"Cannot see zone {ZONE_NAME}: {zones.get('errors')}")
    zone_tag = zones["result"][0]["id"]

    listing = cf_call("GET", f"/accounts/{account}/rum/site_info/list?per_page=50", api)
    if not listing.get("success"):
        sys.exit("The API token cannot read Web Analytics. It needs the "
                 "permission Account > Account Settings > Edit "
                 "(the RUM endpoints are gated on Account Settings Write).\n"
                 f"Cloudflare said: {listing.get('errors')}")
    for site in listing.get("result") or []:
        if site.get("ruleset", {}).get("zone_tag") == zone_tag:
            print(f"Web Analytics site already exists: {site['site_tag']}")
            return site["site_token"]

    made = cf_call("POST", f"/accounts/{account}/rum/site_info", api,
                   {"zone_tag": zone_tag, "auto_install": False})
    if not made.get("success"):
        sys.exit(f"Could not create the site: {made.get('errors')}")
    print(f"Created Web Analytics site {made['result']['site_tag']}")
    return made["result"]["site_token"]


# --------------------------------------------------------------------------- #
def pages() -> list[Path]:
    return sorted(PUBLIC.rglob("*.html"))


def install(token: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{20,64}", token):
        sys.exit("That does not look like a Web Analytics token "
                 "(the hex string in data-cf-beacon).")
    added = corrected = same = 0
    for page in pages():
        html = page.read_text(encoding="utf-8")
        found = BEACON_RE.search(html)
        if found:
            if found.group("token") == token:
                same += 1
                continue
            html = BEACON_RE.sub(beacon_tag(token), html)
            corrected += 1
        else:
            close = html.rfind("</body>")
            if close == -1:
                print(f"  no </body>, skipped: {page.relative_to(PUBLIC)}")
                continue
            html = html[:close] + beacon_tag(token) + html[close:]
            added += 1
        page.write_text(html, encoding="utf-8")
    print(f"{len(pages())} pages: {added} added, {corrected} token corrected, {same} already right")


def check() -> None:
    tokens: dict[str, int] = {}
    missing = []
    for page in pages():
        found = BEACON_RE.search(page.read_text(encoding="utf-8"))
        if found:
            tokens[found.group("token")] = tokens.get(found.group("token"), 0) + 1
        else:
            missing.append(page.relative_to(PUBLIC))
    total = len(pages())
    for token, count in tokens.items():
        print(f"token {token[:8]}...: {count} of {total} pages")
    if missing:
        print(f"{len(missing)} pages without the beacon:")
        for m in missing[:10]:
            print("  ", m)
        if len(missing) > 10:
            print(f"   and {len(missing) - 10} more")
    elif tokens:
        print("Every page carries the beacon.")
    else:
        print(f"No beacon on any of the {total} pages.")


def remove() -> None:
    gone = 0
    for page in pages():
        html = page.read_text(encoding="utf-8")
        stripped = BEACON_RE.sub("", html)
        if stripped != html:
            page.write_text(stripped, encoding="utf-8")
            gone += 1
    print(f"Beacon removed from {gone} pages")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--create", action="store_true", help="create the site in Cloudflare, then install")
    g.add_argument("--token", help="install this beacon token")
    g.add_argument("--check", action="store_true", help="report what is installed")
    g.add_argument("--remove", action="store_true", help="take the beacon out again")
    args = ap.parse_args()

    if args.check:
        check()
    elif args.remove:
        remove()
    else:
        install(create_site() if args.create else args.token)
    return 0


if __name__ == "__main__":
    sys.exit(main())
