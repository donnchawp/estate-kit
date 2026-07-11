# Estate Kit

A free estate handover kit for the Republic of Ireland, in two documents.

**The Workbook** is filled in by hand while you are alive. It records where your documents,
accounts and contacts are kept.

**The Runbook** is read after a death. It gives the order of the tasks, what blocks what,
and which of the deadlines are real.

**[Download the kit](https://github.com/donnchawp/estate-kit/releases/latest)** — print-ready
PDFs, no building required. Or build them yourself with `make build`.

Both are printed and used on paper. Nothing here collects, stores or transmits anything you
write into them — see [ADR-0001](docs/adr/0001-print-first-no-software-touches-user-data.md).

## What this kit will not do

It records where things are and the order to deal with them. It does not advise on
entitlement, valuation, tax planning, will drafting, the spouse's legal right share, or
succession in blended families. Where one of those questions arises, the kit names the
question and tells you to bring it to a solicitor.

## Facts and sources

Every number, deadline, fee and form name is drawn from a primary source — Revenue, the
Courts Service, Citizens Information, gov.ie or the Statute Book. Each is listed with its
source quote and a link in **[the sources list](docs/SOURCES.md)**; the underlying data is
[`facts/facts.toml`](facts/facts.toml).

Where a claim could not be traced to a primary source, it was left out. Those are recorded
in [`docs/deleted-claims.md`](docs/deleted-claims.md).

The kit is therefore unpublishable by default. `make check` is currently red, and will stay
red until each fact has been verified by a person against a primary source.

## Working on it

```
make help     list targets
make check    run every gate
make facts    are all facts sourced, quoted, dated, and fresh?
make prose    does the prose state a number it did not cite?
make sources  regenerate docs/SOURCES.md from the facts
make verify   re-check each quote against its live source (networked)
make build    render both documents to print-ready PDF
make draft    render with unverified values, watermarked, for checking layout
```

`make build` refuses to run while any fact it needs is unverified. `make draft` renders
anyway, underlines each unverified value, and stamps DRAFT across every page — use it to
check the layout, never to give a document to anyone.

Requires Python 3.11 or later and any Chromium-based browser, which prints the HTML to PDF.
No third-party packages, by design: a document a family will rely on should not stop building
because a dependency was abandoned. Override the browser with `make build CHROME=/path/to/binary`.

## Licence

Content — everything under `content/` and `facts/` — is [CC BY-SA 4.0](LICENSE-CONTENT).
Share it, print it, adapt it, sell it if you like; publish your changes under the same terms.

The build tooling under `tools/` is [MIT](LICENSE-CODE).
