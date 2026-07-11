#!/usr/bin/env python3
"""Generate docs/SOURCES.md from the facts layer, so a non-technical reader can check every
claim against its primary source without opening a TOML file. Stdlib only.

The file is generated, never hand-edited. `make sources` writes it; `make check` runs this
with --check and fails if the committed file has drifted from facts.toml — the same
cite-or-delete discipline the facts themselves are held to.
"""

from __future__ import annotations

import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACTS = ROOT / "facts" / "facts.toml"
OUT = ROOT / "docs" / "SOURCES.md"

# Friendly publisher names for the primary-source domains.
PUBLISHER = {
    "revenue.ie": "Revenue",
    "courts.ie": "Courts Service",
    "citizensinformation.ie": "Citizens Information",
    "gov.ie": "gov.ie",
    "irishstatutebook.ie": "Irish Statute Book",
}

SECTION = re.compile(r"^#\s*─+\s*(.+?)\s*─+\s*$")
KEY = re.compile(r'^key = "([^"]+)"')


def host_of(url: str) -> str:
    host = re.sub(r"^https?://", "", url).split("/")[0].lower()
    return host[4:] if host.startswith("www.") else host


def sections_by_key(raw: str) -> dict[str, str]:
    """Map each fact key to the section comment it sits under, so the sources page keeps the
    same human-authored structure as facts.toml without a second list to maintain."""
    mapping: dict[str, str] = {}
    current = "Facts"
    for line in raw.splitlines():
        if m := SECTION.match(line):
            current = m.group(1)
        elif m := KEY.match(line):
            mapping[m.group(1)] = current
    return mapping


def render() -> str:
    raw = FACTS.read_text(encoding="utf-8")
    facts = tomllib.loads(raw).get("fact", [])
    section = sections_by_key(raw)

    lines = [
        "# Sources",
        "",
        "Every fact this kit states, with the exact words of the primary source it comes from.",
        "Open a link and search the page for the quoted sentence to check any claim yourself.",
        "",
        "Generated from [`facts/facts.toml`](../facts/facts.toml); run `make sources` to rebuild.",
        "",
    ]

    seen_section: str | None = None
    for fact in facts:
        if fact.get("status") != "verified":
            continue  # only what the kit actually presents

        key = fact.get("key", "")
        sec = section.get(key, "Facts")
        if sec != seen_section:
            lines += [f"## {sec}", ""]
            seen_section = sec

        value = str(fact.get("value", ""))
        claim = str(fact.get("statement", "")).replace("{{value}}", value)
        src = fact.get("source") or {}
        url, quote = src.get("url", ""), src.get("quote", "")
        publisher = PUBLISHER.get(host_of(url), host_of(url))
        verified = fact.get("verified_on")
        review = fact.get("review_by")

        lines += [
            f"**{claim}**",
            "",
            f"> {quote}",
            "",
            f"Source: [{publisher}]({url})  ",
            f"Verified {verified} · review by {review}",
            "",
            "---",
            "",
        ]

    if lines[-1] == "":
        lines.pop()
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    generated = render()

    if "--check" in sys.argv[1:]:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != generated:
            print(
                f"{OUT.relative_to(ROOT)} is stale — run `make sources` and commit it.",
                file=sys.stderr,
            )
            return 1
        print(f"{OUT.relative_to(ROOT)} is up to date")
        return 0

    OUT.write_text(generated, encoding="utf-8")
    n = generated.count("\nSource: [")
    print(f"wrote {OUT.relative_to(ROOT)} ({n} facts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
