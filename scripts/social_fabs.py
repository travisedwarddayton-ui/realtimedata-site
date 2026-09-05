#!/usr/bin/env python3
"""Put the two floating buttons, WhatsApp and Instagram, on every page of the
site, and keep them there.

Same shape as visitor_beacon.py: one canonical block (a <style> plus two anchors)
inserted right before the visitor beacon, or before </body> when a page has no
beacon. Idempotent: a page already carrying the current block is left alone; a
page carrying an older variant of the buttons has it replaced.

    scripts/social_fabs.py --install
    scripts/social_fabs.py --check
    scripts/social_fabs.py --remove

The roadmap generator in ai-readiness-diagnostic calls --install after it writes
its pages, exactly as it does for the beacon, so regenerated pages never lose the
buttons.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
WA_URL = "https://wa.me/34695651093"
IG_URL = "https://www.instagram.com/real_time_data_solutions/"
MARK_OPEN, MARK_CLOSE = "<!--social-fabs-->", "<!--/social-fabs-->"

WA_PATH = ("M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.198-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413z")
IG_PATH = ("M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.2.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.2.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2M12 0C8.7 0 8.3 0 7.1.1 5.8.1 4.9.3 4.1.6c-.8.3-1.5.7-2.1 1.4C1.3 2.6.9 3.3.6 4.1.3 4.9.1 5.8.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.1 1.3.3 2.2.6 2.9.3.8.7 1.5 1.4 2.1.6.7 1.3 1.1 2.1 1.4.8.3 1.7.5 2.9.6C8.3 24 8.7 24 12 24s3.7 0 4.9-.1c1.3-.1 2.2-.3 2.9-.6.8-.3 1.5-.7 2.1-1.4.7-.6 1.1-1.3 1.4-2.1.3-.8.5-1.7.6-2.9.1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.1-1.3-.3-2.2-.6-2.9-.3-.8-.7-1.5-1.4-2.1C21.4 1.3 20.7.9 19.9.6 19.1.3 18.2.1 16.9.1 15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z")

CSS = """.wa-fab,.ig-fab{position:fixed;bottom:24px;bottom:calc(24px + env(safe-area-inset-bottom,0px));
  width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;z-index:70;
  box-shadow:0 4px 14px rgba(0,0,0,.22),0 1px 3px rgba(0,0,0,.16);transition:transform .16s ease,box-shadow .16s ease;-webkit-tap-highlight-color:transparent}
.wa-fab{right:24px;background:#25d366}
.ig-fab{right:92px;background:radial-gradient(circle at 30% 107%,#fdf497 0%,#fdf497 5%,#fd5949 45%,#d6249f 60%,#285AEB 90%)}
.wa-fab:hover,.ig-fab:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(0,0,0,.26),0 2px 6px rgba(0,0,0,.18)}
.wa-fab:focus-visible,.ig-fab:focus-visible{outline:3px solid #0067b8;outline-offset:3px}
.wa-fab svg,.ig-fab svg{width:30px;height:30px;fill:#fff;display:block}
@media (max-width:640px){.wa-fab,.ig-fab{bottom:calc(16px + env(safe-area-inset-bottom,0px));width:52px;height:52px}.wa-fab{right:16px}.ig-fab{right:80px}.wa-fab svg,.ig-fab svg{width:28px;height:28px}}
@media (prefers-reduced-motion:reduce){.wa-fab,.ig-fab{transition:none}.wa-fab:hover,.ig-fab:hover{transform:none}}
@media print{.wa-fab,.ig-fab{display:none}}"""


def block(lang: str) -> str:
    ru = lang == "ru"
    wa = "Написать в WhatsApp" if ru else "Message Travis on WhatsApp"
    ig = "Realtime Data в Instagram" if ru else "Realtime Data on Instagram"
    return (f"{MARK_OPEN}\n<style>\n{CSS}\n</style>\n"
            f'<a class="ig-fab" href="{IG_URL}" target="_blank" rel="noopener noreferrer" aria-label="{ig}" title="{ig}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{IG_PATH}"/></svg></a>\n'
            f'<a class="wa-fab" href="{WA_URL}" target="_blank" rel="noopener noreferrer" aria-label="{wa}" title="{wa}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{WA_PATH}"/></svg></a>\n'
            f"{MARK_CLOSE}\n")


MARKED_RE = re.compile(re.escape(MARK_OPEN) + r".*?" + re.escape(MARK_CLOSE) + r"\n?", re.S)
# Older, hand-placed variants from before this installer existed.
LEGACY_RES = [
    re.compile(r"<style>\n\.wa-fab,\.ig-fab\{position:fixed.*?@media print\{\.wa-fab,\.ig-fab\{display:none\}\}\n</style>\n", re.S),
    re.compile(r"<style>\n\.wa-fab\{position:fixed.*?@media print\{\.wa-fab\{display:none\}\}\n</style>\n", re.S),
    re.compile(r"\.wa-fab\{position:fixed;right:24px.*?@media print\{\.wa-fab\{display:none\}\}\n", re.S),
    re.compile(r'<a class="(?:wa|ig)-fab"[^>]*>\s*<svg.*?</svg>\s*</a>\n?', re.S),
]


def strip(html: str) -> str:
    html = MARKED_RE.sub("", html)
    for r in LEGACY_RES:
        html = r.sub("", html)
    return html


def lang_of(html: str) -> str:
    m = re.search(r'<html[^>]*\blang="([a-z]{2})', html)
    return m.group(1) if m else "en"


def pages() -> list[Path]:
    return sorted(p for p in PUBLIC.rglob("*.html") if p.name != "index.consultancy.bak.html")


def install() -> None:
    added = replaced = same = skipped = 0
    for page in pages():
        html = page.read_text(encoding="utf-8")
        want = block(lang_of(html))
        if want in html and html.count("wa-fab") == want.count("wa-fab"):
            same += 1
            continue
        had = MARKED_RE.search(html) or any(r.search(html) for r in LEGACY_RES)
        bare = strip(html)
        anchor = bare.find("<script>/*visitor-beacon*/")
        if anchor == -1:
            anchor = bare.rfind("</body>")
        if anchor == -1:
            skipped += 1
            print(f"  no </body>, skipped: {page.relative_to(PUBLIC)}")
            continue
        page.write_text(bare[:anchor] + want + bare[anchor:], encoding="utf-8")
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
    have = [p for p in pages() if MARK_OPEN in p.read_text(encoding="utf-8")]
    missing = [p.relative_to(PUBLIC) for p in pages() if p not in have]
    print(f"{len(have)} of {len(pages())} pages carry the buttons")
    for m in missing[:12]:
        print(f"  missing: {m}")
    if len(missing) > 12:
        print(f"  and {len(missing) - 12} more")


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
