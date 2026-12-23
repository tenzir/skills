# Review an existing app

Use this page to review the logging of an app that already exists. The review
compares what the app writes today with the
[rules](../SKILL.md#rules-that-make-records-trustworthy), the
[common fields](../SKILL.md#common-fields) and the
[event catalog](event-catalog.md), and ends in a report the owner can act on.
The review changes no code unless the task also asks for fixes.

## Steps

1. **Read how the app is built and deployed.** Note the facts that decide
   which fields apply: whether it has accounts, tenants and sessions (see
   [Apps without accounts, tenants or sessions](../SKILL.md#common-fields)),
   which identifiers grant access on their own, which proxy is trusted, and
   where the log goes.
2. **List the entry points.** Read the router or URL table, the job and
   schedule registrations, the command-line and admin tools, the webhook and
   callback receivers, and the start and shutdown code. Each one is a row of
   the review.
3. **List the log call sites.** Search for the logger's calls, for `print`
   and standard-error writes, for error handlers and middleware, and for the
   web framework's own access log. Note for each what it writes and from
   which values. A call that interpolates a request value, an exception or a
   whole object is a candidate finding. A generic access line per request
   is no record of an event: it carries no actor, target or effect.
4. **Match entry points to events.** For each entry point, name the events of
   the [table of events](../SKILL.md#events-worth-logging) it should produce,
   for success, refusal and failure, and whether a call site produces them.
5. **Get real records.** Take one from the log store where you can read it,
   so the review covers what the platform added, renamed or lost on the way.
   Where the store is out of reach, run the app or the single handler locally
   and capture what it writes; where it cannot be run, read the record off
   the call site. Say in the report which of the three you used. A local
   run shows nothing about the transport; what the collector and the store
   do is then read off their configuration and marked `code`.
6. **Run the checks** below against the running app.
7. **Read the path to the store.** In the logger, collector and unit
   configuration, look for level filters, sampling, rate and length limits,
   and for credentials stored in those files. Note where the records end up,
   who can read them there, and how long they stay. Records written before a
   fix stay in the store; when a finding shows a secret or personal data in
   the log, the store needs cleaning as well as the code.
8. **Write the report.**

## Checks to run

A reviewed app has no logging tests yet. Run these by hand against a local
instance with a throwaway database, and capture its log output. They are the
[tests of the skill](../SKILL.md#test-the-records) reduced to what needs no
test harness.

| Check | How | Finding when |
|---|---|---|
| Markers | Send distinct marker strings as password, token, free text, an invalid value for each validated field, user agent, request ID header and forwarding header | A marker appears anywhere in the output |
| Access-granting identifiers | Use a valid private link or token and an unknown one | Either appears in the output |
| Refusals | Call each protected entry point without, with wrong and with insufficient credentials | No record, or a record without reason and target |
| Effect | Make a change fail or be refused, then read the state back. A read-only database file makes a write fail. Repeat a change that is already done | The output claims a change that did not happen, or the record was written before the change was stored |
| Run | Start the app, send one request, stop it with a termination signal | No start record, no stop record, or nothing that ties the records to a release and a run |
| Errors | Trigger an unexpected error whose message contains a marker. Look for a place that parses caller input outside validation | The message, a stack trace or SQL appears in the output |
| Forged lines | Send a value containing a line break to every place that logs caller input | The output shows a second line the caller wrote |
| Level | Run with the least verbose log level the app supports | A security record disappears |

Mark a check you could not run as not verified and say why. Mark a check
the app gives no occasion for, such as roles in an app with one role, as not
applicable.

## What counts as one finding

- A field or rule missing everywhere is one finding. Name the logger setup or
  middleware as its place and list the entry points it affects.
- A gap at single entry points is one finding per entry point.
- One place that breaks several rules is one finding per rule, and one
  secret written from two places is one finding per place. Each finding is
  something a single fix resolves.
- A field the app lacks by design is no finding. An app without accounts has
  no `actor_id` on public actions, a single-tenant app no `tenant_id`, an app
  with per-request credentials no `session_id`. List these under "By design".
- An identifier that grants access is never a missing `target_id`. Its
  presence in the log is the finding.

## Severity

| Severity | Meaning |
|---|---|
| High | The log exposes something: a secret, an access-granting identifier, content or personal data in a record, or a credential in the logger or collector configuration. Or a record states something false: an effect that did not happen, or an identity, address or request ID the caller only claimed. |
| Medium | An investigator cannot answer one of the six questions for a security-relevant action: the event is missing, or it lacks actor, target, outcome or effect. Also: security records that depend on the log level or on sampling, a repeat recorded like the first change, missing start and stop records. |
| Low | The fact exists but is hard to use: unstable names, free text in place of fields, missing join keys, missing release or run, header text the caller chose. |

## Report

Write the report in this order. Keep "What already holds" honest and short;
it tells the owner what to keep while fixing the rest.

```markdown
# Logging review: <app>, <date>

Reviewed: <commit or version>. Records taken from: <log store | local run |
code only>. Not covered: <what was out of reach>.

## Summary
<Two or three sentences: the most serious finding and the overall state.>

## By design
- No `tenant_id`: single tenant.
- No `session_id`: every request carries an API key.

## What already holds
- <Rule or field the app already satisfies, with the place that shows it.>

## Findings

| # | Severity | Entry point | Gap | Evidence | Confirmed by |
|---|---|---|---|---|---|
| 1 | High | `GET /files/<token>` | The download token is written to the log on every download | `files/views.py:88`; marker check | run |
| 2 | Medium | `POST /api/keys` | Creating an API key leaves no record | `api/keys.py:41` | run |
| 3 | Low | Logger setup; all entry points | No `version` or `instance_id` on any record | `logging_config.py:12` | code |

"Confirmed by" is `run` (a check showed it), `code` (read from the source)
or `not verified`.

## Checks
| Check | Result |
|---|---|
| Markers | <what appeared, what stayed out; or not verified / not applicable, with the reason> |

## Suggested order of fixes
1. <Finding numbers, grouped by the change that resolves them.>

## Needed from the owner
- <Records to remove from the store, a missing retention or access policy,
  access the review lacked.>

## Outside the logging scope
- <Security problems seen on the way that are no logging gaps, one line
  each.>
```
