# The Runbook models blockers, not phases

Consumer estate guides usually organise the work as a calendar — the first days, the first
months, the first year — because a phased checklist is easy to read. We model the work
instead as a graph of blockers, where task B cannot begin until task A completes, with the
small number of genuine statutory deadlines annotated where they actually fall, and every
other task explicitly marked as having none.

A calendar answers "what month is this". A bereaved person is asking "what can I do today,
and what am I waiting on". Almost nothing in an estate can be done in parallel, so the
second question has a precise answer and the first does not: the death certificate gates
nearly every notification, the inventory gates the SA.2, the SA.2 gates the grant, and the
grant gates distribution. Assembling the inventory is therefore the critical path, and a
calendar obscures that by scattering its inputs across three headings.

The phase model also invites a specific factual error. Registering a death is commonly filed
under a "first few days" heading, because that is when an Irish funeral happens — but the
statutory period is three months. A reader who believes they have missed a legal deadline on
day four has been frightened for no reason. Where a phase heading and a statute disagree, it
is the heading that has to go.

## Consequences

- A contributor will eventually offer a tidy phased checklist as an improvement. This is the
  record explaining why it is not one.
- Every task in the facts layer carries either a cited deadline or an explicit `deadline:
  none`. There is no third state, and the build rejects one.
- The Runbook must teach a little structure before it can be skimmed. That is a real cost,
  and we are choosing to pay it.
