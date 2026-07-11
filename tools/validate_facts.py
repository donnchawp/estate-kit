#!/usr/bin/env python3
"""Validate the facts layer. Stdlib only: this must still run in ten years.

A fact is publishable only when a human has read a primary source and written down what it
said and when they read it. Everything else is a draft, and the build says so.
"""

from __future__ import annotations

import datetime as dt
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACTS = ROOT / "facts" / "facts.toml"

# A source is primary or it is not a source. No blogs, no news, no aggregators.
PRIMARY_HOSTS = frozenset(
    {"revenue.ie", "courts.ie", "citizensinformation.ie", "gov.ie", "irishstatutebook.ie"}
)

KEY_RE = re.compile(r"^[a-z0-9]+(?:[._][a-z0-9]+)*$")


def host_of(url: str) -> str:
    host = re.sub(r"^https?://", "", url).split("/")[0].lower()
    return host[4:] if host.startswith("www.") else host


def establishes(quote: str, value: str) -> bool:
    """Does the quote actually contain the value it is cited for?

    Tolerant of the currency sign, the percent sign, and the dash the source happens to use
    (Revenue and the Courts Service are not consistent). Intolerant of everything else: a
    quote that does not contain its value establishes nothing.
    """
    normalise = lambda s: re.sub(r"[‐-―]", "-", s).strip("€%").strip()
    return normalise(value) in normalise(quote)


def check(fact: dict, today: dt.date) -> list[str]:
    key = fact.get("key", "<missing key>")
    errs: list[str] = []

    def bad(msg: str) -> None:
        errs.append(f"{key}: {msg}")

    if not KEY_RE.match(str(key)):
        bad("key must be lowercase dotted (e.g. cat.threshold.group_a)")

    status = fact.get("status")
    if status not in {"verified", "unverified", "disputed"}:
        bad(f"status must be verified|unverified|disputed, got {status!r}")

    if "statement" not in fact:
        bad("missing statement")

    # The value is present from the moment the fact is drafted, and the quote must contain it
    # whatever the status. A transcription error is caught the moment it is written, not held
    # until verification when the source may have changed underneath it.
    value = str(fact.get("value", ""))
    quote = (fact.get("source") or {}).get("quote", "")
    if not value:
        bad("missing value")
    elif quote and not establishes(quote, value):
        bad(f"source.quote does not contain the value {value!r} — it establishes nothing")

    # Drafts are legitimate work in progress. They carry a value and a quote, but until a human
    # has read the source they may not be published. Verification adds two things: the assertion
    # (status) and the date it was read (verified_on).
    if status != "verified":
        return errs

    for field in ("verified_on", "review_by"):
        if not fact.get(field):
            bad(f"verified fact missing {field}")

    url = (fact.get("source") or {}).get("url", "")
    if not url:
        bad("verified fact has no source.url")
    elif host_of(url) not in PRIMARY_HOSTS:
        bad(f"source is not primary: {host_of(url)}")

    if not quote:
        bad("verified fact has no source.quote — quote the sentence, verbatim")

    review_by = fact.get("review_by")
    if isinstance(review_by, dt.date) and review_by < today:
        bad(f"stale: review_by {review_by} has passed — re-read the source")

    return errs


def main() -> int:
    if not FACTS.exists():
        print(f"no facts file at {FACTS}", file=sys.stderr)
        return 1

    facts = tomllib.loads(FACTS.read_text(encoding="utf-8")).get("fact", [])
    today = dt.date.today()

    seen: set[str] = set()
    errors: list[str] = []
    for fact in facts:
        key = fact.get("key")
        if key in seen:
            errors.append(f"{key}: duplicate key")
        seen.add(key)
        errors.extend(check(fact, today))

    by_status: dict[str, int] = {}
    for fact in facts:
        by_status[fact.get("status", "?")] = by_status.get(fact.get("status", "?"), 0) + 1

    summary = ", ".join(f"{n} {s}" for s, n in sorted(by_status.items()))
    print(f"{len(facts)} facts: {summary}", flush=True)

    if errors:
        print("\nschema errors:", file=sys.stderr)
        for err in errors:
            print(f"  {err}", file=sys.stderr)
        return 1

    unpublishable = [f["key"] for f in facts if f.get("status") != "verified"]
    if unpublishable:
        print("\nnot publishable — these facts have no verified primary source:", file=sys.stderr)
        for key in unpublishable:
            print(f"  {key}", file=sys.stderr)
        print(
            "\nEach must be verified against a primary source, or deleted.\n"
            "Softening the wording is not a third option.",
            file=sys.stderr,
        )
        return 1

    print("all facts verified against primary sources")
    return 0


if __name__ == "__main__":
    sys.exit(main())
