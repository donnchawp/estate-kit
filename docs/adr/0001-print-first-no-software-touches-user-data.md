# Print-first: no software touches a user's data

A completed Workbook lists where a household's money, deeds, policies and keys are kept.
That makes it the single most burglary-useful document a person can own, and the single
most attractive thing an attacker could exfiltrate from us. We therefore ship Markdown
rendered to printable PDFs, and the user fills the sheets in with a pen. There is no
account, no form, no upload, no local storage, and no export format — because a system
that never receives the data cannot leak it, subpoena it, sync it to iCloud by default, or
be breached in 2031 by a maintainer who is no longer us.

## Considered options

- **Fillable PDF (AcroForm).** Rejected: the completed file lands in a cloud-synced folder
  unencrypted, and users will email it to their children.
- **Local-only web app with IndexedDB and an encrypted export.** Rejected: best UX, but it
  makes us the owners of a crypto implementation we do not want to maintain, and "local
  only" survives exactly until someone adds a sync feature.

## Consequences

- Requests for a web app will recur. This ADR is the answer; point at it rather than
  relitigating.
- We cannot offer validation, autocomplete, or a completeness meter. The Workbook must be
  legible and self-checking on paper.
- The kit still works in thirty years, on a photocopier, which is roughly the timescale a
  document about death should be built for.
