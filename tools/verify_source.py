#!/usr/bin/env python3
"""Re-check a stored quote against its live source. Stdlib only.

A maintenance helper, not a build gate. It reaches the network, so it never runs as part of
`make build`, which stays hermetic. Run it at a fact's review_by date, or whenever you suspect
a source has moved.

What it checks: does the stored source.quote still appear, verbatim, on the live page?

  Quote gone     -> the source has changed. Re-read it; the fact may now be wrong.
  Quote present  -> necessary, but NOT sufficient. A page can keep an old sentence in a
                    historical table while the current value has changed — Budget years do
                    exactly this to CAT thresholds. Re-read, confirm the meaning still holds,
                    then bump verified_on and review_by by hand.

It never edits facts.toml. Verification is a human act; this only tells you where to look.

Usage:
    python3 tools/verify_source.py            # every fact
    python3 tools/verify_source.py cat.rate   # one fact
"""

from __future__ import annotations

import html
import pathlib
import re
import sys
import tomllib
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACTS = ROOT / "facts" / "facts.toml"

# Some primary sources (citizensinformation.ie, irishstatutebook.ie) refuse a default urllib
# agent. A browser User-Agent is not deception: these are public pages a person can open.
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

STRIP = re.compile(r"(?is)<(script|style|noscript|nav|header|footer)\b.*?</\1>")
TAG = re.compile(r"(?s)<[^>]+>")
DASHES = re.compile(r"[‐-―]")  # any unicode dash -> plain hyphen


def flatten(markup: str) -> str:
    """Reduce HTML to the same shape the quotes were originally lifted from: tags gone,
    entities resolved, dashes and spaces normalised, whitespace collapsed."""
    text = STRIP.sub(" ", markup)
    text = TAG.sub(" ", text)
    text = html.unescape(text)
    text = DASHES.sub("-", text).replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def normalise_quote(quote: str) -> str:
    return re.sub(r"\s+", " ", DASHES.sub("-", quote)).strip()


def fetch(url: str, cache: dict[str, str], timeout: float = 30) -> str:
    if url not in cache:
        req = urllib.request.Request(
            url, headers={"User-Agent": UA, "Accept-Language": "en-IE,en;q=0.9"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            cache[url] = flatten(resp.read().decode(charset, errors="replace"))
    return cache[url]


def verify(fact: dict, cache: dict[str, str]) -> tuple[str, str]:
    """Return (status, detail), status in OK | CHANGED | ERROR."""
    src = fact.get("source") or {}
    url, quote = src.get("url", ""), src.get("quote", "")
    if not url or not quote:
        return "ERROR", "fact has no source url or quote"
    try:
        page = fetch(url, cache)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        return "ERROR", f"fetch failed: {exc}"
    if normalise_quote(quote) in page:
        return "OK", "quote still present"
    return "CHANGED", "quote NOT found on live page — re-read the source"


def main() -> int:
    facts = tomllib.loads(FACTS.read_text(encoding="utf-8")).get("fact", [])

    key = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
    if key:
        facts = [f for f in facts if f.get("key") == key]
        if not facts:
            print(f"no fact with key {key!r}", file=sys.stderr)
            return 2

    cache: dict[str, str] = {}
    width = max((len(f.get("key", "")) for f in facts), default=0)
    counts = {"OK": 0, "CHANGED": 0, "ERROR": 0}

    for fact in facts:
        status, detail = verify(fact, cache)
        counts[status] += 1
        print(f"  {fact.get('key', '?'):{width}}  {status:8}{detail}", flush=True)

    print(f"\n{counts['OK']} OK, {counts['CHANGED']} changed, {counts['ERROR']} error")
    if counts["OK"]:
        print(
            "OK means the sentence is still on the page — not that the fact is still true.\n"
            "Re-read each, then bump verified_on and review_by by hand."
        )

    # Non-zero if anything needs a human: a moved source or a failed fetch.
    return 1 if counts["CHANGED"] or counts["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
