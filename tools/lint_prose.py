#!/usr/bin/env python3
"""Prose may not state a number. It may only reference a fact that does.

This is the mechanism behind cite-or-delete. Discipline decays; a build step does not.
Every {{fact:key}} must resolve to a verified fact, and every bare figure in the prose is
an error — because a figure typed into a sentence has no source, no date, and no way to
be found again when the Budget moves it.

Escape hatch, for figures that are not claims (a page number, a form's own name):
    <!-- allow-numbers: SA.2 is a form name, not a quantity -->
placed on the line immediately before.
"""

from __future__ import annotations

import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
FACTS = ROOT / "facts" / "facts.toml"

FACT_REF = re.compile(r"\{\{(?:fact|say):([a-z0-9._]+)\}\}")
CODE_SPAN = re.compile(r"`[^`]*`")
COMMENT = re.compile(r"<!--.*?-->")
ALLOW = re.compile(r"<!--\s*allow-numbers:")
DIGITS = re.compile(r"\d")

# A leading enumerator in a heading — "## Sheet 3 — Banks", "### 2. Pensions" — numbers a
# section, it does not claim anything. Only the enumerator is exempt: a heading that goes on
# to say "the 33% rate" is still an uncited claim.
ENUMERATOR = re.compile(
    r"^#{1,4}\s+(?:(?:sheet|step|part|section|appendix|chapter)\s+\d+|\d+\.)\s*[—:.)-]?",
    re.IGNORECASE,
)


def main() -> int:
    if not CONTENT.exists():
        print(f"no content directory at {CONTENT} — nothing to lint")
        return 0

    facts = tomllib.loads(FACTS.read_text(encoding="utf-8")).get("fact", [])
    known = {f["key"] for f in facts}
    verified = {f["key"] for f in facts if f.get("status") == "verified"}

    errors: list[str] = []

    for path in sorted(CONTENT.rglob("*.md")):
        rel = path.relative_to(ROOT)
        allowed_next = False

        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if ALLOW.search(line):
                allowed_next = True
                continue

            for key in FACT_REF.findall(line):
                if key not in known:
                    errors.append(f"{rel}:{lineno}: unknown fact {key!r}")
                elif key not in verified:
                    errors.append(f"{rel}:{lineno}: fact {key!r} is not verified")

            if not allowed_next:
                # Strip what is legitimately allowed to contain digits, then look for the rest.
                # Comments are notes to maintainers, not claims made to a bereaved reader.
                stripped = FACT_REF.sub("", line)
                stripped = CODE_SPAN.sub("", stripped)
                stripped = COMMENT.sub("", stripped)
                stripped = ENUMERATOR.sub("", stripped)
                if DIGITS.search(stripped):
                    figure = DIGITS.sub("#", stripped).strip()
                    errors.append(
                        f"{rel}:{lineno}: bare number in prose — "
                        f"reference a fact instead: {figure[:60]}"
                    )

            allowed_next = False

    if errors:
        print("prose errors:", file=sys.stderr)
        for err in errors:
            print(f"  {err}", file=sys.stderr)
        return 1

    print("prose states no unsourced numbers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
