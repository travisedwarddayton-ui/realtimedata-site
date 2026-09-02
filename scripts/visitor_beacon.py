"""Put the visitor beacon on every page of the site, and keep it there.

The apex is static hosting on Firebase and the zone proxies nothing in front of
it, so nothing we run ever sees a page view. This installs a 1x1 pixel pointing
at `ask.realtimedata.ai/px.gif`, which is a service on our own box, and that
request is what the visitor log records.

Two tags per page, on their own lines, immediately before </body>:
  * a script that reports the path and the referrer the browser knows,
  * a <noscript> image so a visitor without JavaScript is still counted.

Idempotent. A page that already carries the beacon is left alone unless the
endpoint or the baked path changed, in which case it is corrected in place.
Installing and removing are exact inverses, so a round trip leaves every file
byte identical.

    scripts/visitor_beacon.py --install          # put it on every page
    scripts/visitor_beacon.py --check            # what is installed right now
    scripts/visitor_beacon.py --remove           # take it all out again
    scripts/visitor_beacon.py --install --endpoint https://... # point elsewhere

Nothing here talks to an API or needs a credential: it edits files in public/,
and `firebase deploy` is what makes it live.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
ENDPOINT = "https://ask.realtimedata.ai/px.gif"
MARKER = "/*visitor-beacon*/"

# The whole block, whatever endpoint and path it was written with, so a re-run
# can find a stale one and correct it. It owns the newline that ends it.
BEACON_RE = re.compile(
    r"[ \t]*<script>" + re.escape(MARKER) + r".*?</script>\n"
    r"[ \t]*<noscript><img src=\"[^\"]*?px\.gif[^\"]*\"[^>]*></noscript>\n?",
    re.S)

BODY_RE = re.compile(r"</body\s*>", re.I)


def page_path(html: Path) -> str:
    """The URL a file is served at. firebase.json sets cleanUrls, so /work.html
    is served as /work, and index.html is served as the directory itself."""
    rel = html.relative_to(PUBLIC).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("/index.html")]
    return "/" + rel[: -len(".html")]


def beacon(endpoint: str, path: str) -> str:
    """The script reports the live path, because cleanUrls means the served URL
    is not the file name; the noscript copy has it baked, because a browser
    with no JavaScript cannot tell us anything."""
    quoted = path.replace("&", "&amp;").replace('"', "&quot;")
    return (
        "<script>" + MARKER + "(function(){try{var i=new Image();"
        'i.referrerPolicy="no-referrer-when-downgrade";'
        'i.src="' + endpoint + '?p="+encodeURIComponent(location.pathname)'
        '+"&r="+encodeURIComponent(document.referrer)+"&t="+Date.now();'
        "}catch(e){}})();</script>\n"
        '<noscript><img src="' + endpoint + "?p=" + quoted + "&amp;n=1\" alt=\"\" "
        'width="1" height="1" style="position:absolute;left:-9999px"></noscript>\n'
    )


def pages() -> list[Path]:
    return sorted(PUBLIC.rglob("*.html"))


def install(endpoint: str) -> int:
    added = corrected = same = skipped = 0
    for html in pages():
        text = html.read_text(encoding="utf-8")
        want = beacon(endpoint, page_path(html))
        found = BEACON_RE.search(text)
        if found:
            if found.group(0).strip() == want.strip():
                same += 1
                continue
            html.write_text(text[: found.start()] + want + text[found.end():],
                            encoding="utf-8")
            corrected += 1
            continue
        body = None
        for body in BODY_RE.finditer(text):
            pass                                    # the last </body> is the real one
        if body is None:
            print(f"  no </body>, skipped: {html.relative_to(PUBLIC)}")
            skipped += 1
            continue
        html.write_text(text[: body.start()] + want + text[body.start():],
                        encoding="utf-8")
        added += 1
    print(f"{added} added, {corrected} corrected, {same} already current, "
          f"{skipped} skipped, {len(pages())} pages")
    return 1 if skipped else 0


def check() -> int:
    have = [p for p in pages() if BEACON_RE.search(p.read_text(encoding="utf-8"))]
    total = len(pages())
    print(f"beacon on {len(have)} of {total} pages")
    missing = [p for p in pages() if p not in have]
    for p in missing[:20]:
        print(f"  missing: {p.relative_to(PUBLIC)}")
    if len(missing) > 20:
        print(f"  ... and {len(missing) - 20} more")
    endpoints = set()
    for p in have:
        m = re.search(r'src="([^"]*?px\.gif)', p.read_text(encoding="utf-8"))
        if m:
            endpoints.add(m.group(1))
    if endpoints:
        print("endpoint: " + ", ".join(sorted(endpoints)))
    return 0 if not missing else 1


def remove() -> int:
    n = 0
    for html in pages():
        text = html.read_text(encoding="utf-8")
        stripped = BEACON_RE.sub("", text)
        if stripped != text:
            html.write_text(stripped, encoding="utf-8")
            n += 1
    print(f"beacon removed from {n} pages")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Visitor beacon on realtimedata.ai")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--endpoint", default=ENDPOINT)
    args = ap.parse_args()
    if args.remove:
        return remove()
    if args.install:
        return install(args.endpoint)
    if args.check:
        return check()
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
