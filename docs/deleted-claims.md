# Deleted claims

Statements that were considered for the kit, searched for against primary sources, and
removed because no primary source states them.

Several are widespread in consumer writing about Irish estates. Being widespread is not
evidence. A claim is deleted when it cannot be traced to Revenue, the Courts Service,
Citizens Information, gov.ie or the Statute Book. It is never softened into "typically",
"often", or "many", and it is never attributed to an expert.

This register exists so that a deleted claim is not quietly reinstated by a future
contributor who read it somewhere and assumed it was true.

---

## A percentage of probate applications are rejected

**Deleted.** The Courts Service publishes no rejection or return rate.

It does publish the conditions under which an application is returned:

> "Please note that applications will be returned in their entirety without full assessment
> if the applicant has: No title and/or if title is set out incorrectly, or If the
> application contains three or more queries."
>
> — [Courts Service, Probate processing times](https://www.courts.ie/guides/probate-processing-times), retrieved 2026-07-09

That is the useful fact, and it is retained as `probate.application_returned`. A reader can
act on it. A percentage they cannot verify only tells them to be afraid.

## A grant of representation takes a specific number of weeks to issue

**Deleted.** The Courts Service does not publish a time-to-issue.

What it publishes is a waiting time for an *appointment* with the Probate Office, which is a
different measurement and is easily mistaken for the first:

> "There is currently a 10–12 week waiting time for appointments with the Probate Office in
> Dublin."
>
> — [Courts Service, Probate processing times](https://www.courts.ie/guides/probate-processing-times), retrieved 2026-07-09

Retained as `probate.appointment_wait`, with a short review period, because it moves.

## Named banks will release a specific sum to a funeral director

**Deleted.** These limits are commercial policy, not law.

Individual banks may pay a funeral invoice directly from the deceased's account before a
grant issues, and the sums they will pay differ between institutions and change without
notice. No source in the accepted set publishes them.

A figure like this would sit in the most time-critical page of the Runbook, read by someone
with no capacity to check it. The Runbook instead tells the reader to ask the deceased's own
bank what it will do. That instruction cannot go stale.

## No single service notifies organisations of a death

**Deleted.** This is an unsourceable negative.

Searching gov.ie and Citizens Information surfaced no Irish equivalent of a single
notification service, but a search returning nothing is not a source stating that nothing
exists — and such a service could be introduced without us noticing.

The Runbook does not assert the negative. It points to Citizens Information's checklist of
organisations to notify. If a single-notification service ever exists, that checklist will
say so, and the kit inherits the correction without anyone editing it.

## There is no legal deadline for a funeral

**Deleted**, though it is very probably true.

Citizens Information's pages on funeral arrangements, funeral costs, and what to do when
someone dies were each searched for any statement of a time limit. None mentions one. But a
page that does not mention a deadline is not a source stating that no deadline exists, and
reasoning from silence is what produces invented facts — it is merely comforting here rather
than frightening.

The Runbook says instead that *this document* records no deadline for the funeral, which is a
claim about our own coverage and is verifiable by reading it. See
[ADR-0003](adr/0003-the-kit-never-asserts-a-deadline-does-not-exist.md).

## A death must be registered within days

**Deleted.** The statutory period is three months.

> "within 3 months from the date of the death to give to any registrar the required
> particulars of the death"
>
> — [Civil Registration Act 2004, s.37](https://www.irishstatutebook.ie/eli/2004/act/3/section/37/enacted/en/html), retrieved 2026-07-09

Citizens Information adds that you have up to twelve months in practice. The short interval
people associate with registration is the interval before an Irish funeral, which is custom,
not law. Telling a bereaved reader on day four that they have missed a legal deadline is both
false and cruel. See [ADR-0002](adr/0002-blocker-graph-not-phase-calendar.md).
