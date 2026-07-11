#!/usr/bin/env python3
"""Render content to print-ready HTML. Chrome turns it into PDF; see the Makefile.

Stdlib only, and a deliberately small Markdown subset — headings, paragraphs, lists,
blockquotes, rules, emphasis, and the fill-in rule used by the Workbook's sheets. A document
that a family will rely on should not depend on a Markdown parser nobody has read.

Substitutions:
    {{fact:key}}   the fact's value            ("33%")
    {{say:key}}    the fact's full statement   ("The current rate of ... is 33%.")

Draft mode substitutes unverified values and stamps every page. Nothing else may.
"""

from __future__ import annotations

import argparse
import html
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"

FACT_REF = re.compile(r"\{\{(fact|say):([a-z0-9._]+)\}\}")
COMMENT = re.compile(r"(?s)<!--.*?-->")
FILL_RULE = re.compile(r"^_{3,}\s*(.*)$")  # "_____ Name of bank" -> a ruled fill-in line
PAGEFOOT = re.compile(r"^\[\[pagefoot:(.*)\]\]$")

# "<!-- repeat: 3 -->" before a sheet emits three copies of it. Paper cannot grow a row, and
# a person with four bank accounts should not have to photocopy anything.
# The section ends at the next heading OR the next repeat directive — a directive sits above
# the heading it applies to, so stopping only at "\n## " would swallow the next sheet's.
REPEAT = re.compile(
    r"<!--\s*repeat:\s*(\d+)\s*-->\n(## .*?)(?=\n<!--\s*repeat:|\n## |\Z)", re.DOTALL
)
SHEET_LABEL = re.compile(r"^##\s+(Sheet\s+\d+)")


def expand_repeats(md: str) -> str:
    """Duplicate any sheet marked repeatable, footing each copy so it can be hand-numbered."""

    def expand(match: re.Match[str]) -> str:
        count, section = int(match.group(1)), match.group(2).rstrip()
        label_match = SHEET_LABEL.search(section)
        label = label_match.group(1) if label_match else "Sheet"
        return "\n\n".join(f"{section}\n\n[[pagefoot:{label}]]" for _ in range(count))

    return REPEAT.sub(expand, md)


def load_facts() -> dict[str, dict]:
    raw = (ROOT / "facts" / "facts.toml").read_text(encoding="utf-8")
    return {f["key"]: f for f in tomllib.loads(raw).get("fact", [])}


def substitute(text: str, facts: dict[str, dict], draft: bool) -> tuple[str, list[str]]:
    problems: list[str] = []

    def replace(match: re.Match[str]) -> str:
        kind, key = match.group(1), match.group(2)
        fact = facts.get(key)
        if fact is None:
            problems.append(f"unknown fact {key!r}")
            return match.group(0)

        verified = fact.get("status") == "verified"
        if not verified and not draft:
            problems.append(f"fact {key!r} is not verified")
            return match.group(0)

        value = str(fact.get("value", ""))
        if kind == "fact":
            rendered = value
        else:
            rendered = str(fact.get("statement", "")).replace("{{value}}", value)

        return rendered if verified else f'<mark class="unverified">{rendered}</mark>'

    return FACT_REF.sub(replace, text), problems


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
    # Restore the marker emitted by substitute(), which must survive escaping.
    text = text.replace("&lt;mark class=&quot;unverified&quot;&gt;", '<mark class="unverified">')
    text = re.sub(r"&lt;mark class=\"unverified\"&gt;", '<mark class="unverified">', text)
    return text.replace("&lt;/mark&gt;", "</mark>")


def to_html(md: str) -> str:
    out: list[str] = []
    listing = quoting = False
    para: list[str] = []

    def flush_para() -> None:
        """Soft-wrapped source lines are one paragraph, not one paragraph each."""
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    def close_blocks() -> None:
        nonlocal listing, quoting
        flush_para()
        if listing:
            out.append("</ul>")
            listing = False
        if quoting:
            out.append("</blockquote>")
            quoting = False

    for line in md.splitlines():
        stripped = line.strip()

        if not stripped:
            close_blocks()
            continue

        if stripped.startswith("---"):
            close_blocks()
            out.append("<hr>")
        elif match := PAGEFOOT.match(stripped):
            close_blocks()
            label = inline(match.group(1))
            out.append(f'<p class="pagefoot">{label} · page ___ of ___</p>')
        elif match := re.match(r"^(#{1,4})\s+(.*)", stripped):
            close_blocks()
            level, text = len(match.group(1)), match.group(2)
            # Each sheet starts a fresh page; a sheet split across a fold is unusable.
            klass = ' class="sheet"' if text.startswith("Sheet ") else ""
            out.append(f"<h{level}{klass}>{inline(text)}</h{level}>")
        elif match := FILL_RULE.match(stripped):
            close_blocks()
            label = inline(match.group(1))
            out.append(f'<p class="fill"><span class="rule"></span><span class="label">{label}</span></p>')
        elif stripped.startswith("> "):
            if not quoting:
                flush_para()
                out.append("<blockquote>")
                quoting = True
            para.append(stripped[2:])
        elif stripped.startswith("- "):
            if not listing:
                flush_para()
                out.append("<ul>")
                listing = True
            out.append(f"<li>{inline(stripped[2:])}</li>")
        elif listing:
            # A soft-wrapped continuation of the list item above it, not a new block.
            out[-1] = f"{out[-1][:-5]} {inline(stripped)}</li>"
        else:
            para.append(stripped)

    close_blocks()
    return "\n".join(out)


def page(title: str, body: str, css: str, draft: bool) -> str:
    banner = (
        '<div class="draft-banner">DRAFT — contains unverified claims. Do not distribute.</div>'
        if draft
        else ""
    )
    klass = ' class="draft"' if draft else ""
    return (
        f"<!doctype html>\n<html lang=\"en-IE\"{klass}>\n<head>\n"
        f'<meta charset="utf-8">\n<title>{html.escape(title)}</title>\n'
        f"<style>\n{css}\n</style>\n</head>\n<body>\n{banner}\n{body}\n</body>\n</html>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", action="store_true", help="substitute unverified values, stamp every page")
    args = parser.parse_args()

    facts = load_facts()
    css = (ROOT / "assets" / "print.css").read_text(encoding="utf-8")
    BUILD.mkdir(exist_ok=True)

    problems: list[str] = []
    for path in sorted((ROOT / "content").glob("*.md")):
        text = expand_repeats(path.read_text(encoding="utf-8"))
        text = COMMENT.sub("", text)
        text, found = substitute(text, facts, args.draft)
        problems.extend(f"{path.name}: {p}" for p in found)

        title = next((l[2:] for l in text.splitlines() if l.startswith("# ")), path.stem)
        out = BUILD / f"{path.stem}.html"
        out.write_text(page(title, to_html(text), css, args.draft), encoding="utf-8")
        print(f"  {out.relative_to(ROOT)}")

    if problems and not args.draft:
        print("\ncannot render:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return 1

    if args.draft and problems:
        print(f"\n{len(problems)} unverified substitutions, marked in the output")

    return 0


if __name__ == "__main__":
    sys.exit(main())
