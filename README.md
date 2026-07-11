# Estate Kit

A free estate handover kit for the Republic of Ireland, in two documents.

**The Workbook** is filled in by hand while you are alive. It records where your documents,
accounts and contacts are kept.

**The Runbook** is read after a death. It gives the order of the tasks, what blocks what,
and which of the deadlines are real.

Both are printed and used on paper. Nothing here collects, stores or transmits anything you
write into them — see [ADR-0001](docs/adr/0001-print-first-no-software-touches-user-data.md).

## What this kit will not do

It records where things are and the order to deal with them. It does not advise on
entitlement, valuation, tax planning, will drafting, the spouse's legal right share, or
succession in blended families. Where one of those questions arises, the kit names the
question and tells you to bring it to a solicitor.

## How it stays true

Every number, deadline, fee and form name lives in [`facts/facts.toml`](facts/facts.toml),
carrying a link to a primary source, the sentence in that source which establishes it, the
date a human read that sentence, and the date it must be read again. To review the facts
without reading a data file, see **[the sources list](docs/SOURCES.md)** — every claim, its
exact source quote, and a link.

Prose refers to a fact by key. It cannot restate a value inline, because `make prose` fails
if a rendered sentence contains a digit it did not get from a verified fact. `make facts`
fails if any fact lacks a source, a verbatim quote, or a read date — or if its review date
has passed.

A claim that cannot be traced to Revenue, the Courts Service, Citizens Information, gov.ie
or the Statute Book is deleted. It is not softened into "typically", and it is not attributed
to an expert. Both gates run in CI, because discipline decays and a build step does not.

What was removed, and why, is kept in [`docs/deleted-claims.md`](docs/deleted-claims.md) so
that nobody reinstates it.

The kit is therefore unpublishable by default. `make check` is currently red, and will stay
red until each fact has been verified by a person against a primary source.

## Working on it

```
make help     list targets
make check    run every gate
make facts    are all facts sourced, quoted, dated, and fresh?
make prose    does the prose state a number it did not cite?
make build    render both documents to print-ready PDF
make draft    render with unverified values, watermarked, for checking layout
```

`make build` refuses to run until every fact it needs is verified, so it is currently red.
`make draft` renders anyway, underlines each unverified value, and stamps DRAFT across every
page — use it to check the layout, never to give a document to anyone.

Requires Python 3.11 or later and any Chromium-based browser, which prints the HTML to PDF.
No third-party packages, by design: a document a family will rely on should not stop building
because a dependency was abandoned. Override the browser with `make build CHROME=/path/to/binary`.

## Licence

Content — everything under `content/` and `facts/` — is [CC BY-SA 4.0](LICENSE-CONTENT).
Share it, print it, adapt it, sell it if you like; publish your changes under the same terms.

The build tooling under `tools/` is [MIT](LICENSE-CODE).
