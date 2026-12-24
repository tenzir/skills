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
   which identifiers grant access on their own, which proxy is trusted,
   where the log goes, and who runs the log store: the owner of the code, or
   each operator of software that other people deploy.
2. **List the entry points.** Read the router or URL table, the socket
   message handlers, RPC methods and GraphQL operations, the job and
   schedule registrations, the command-line and admin tools, the webhook and
   callback receivers, and the start and shutdown code. Each one is a row of
   the review. In a socket app the message handlers are the entry points,
   however short the URL table is.
3. **List everything that writes to the log.** Search the app for the
   logger's calls, for `print` and standard-error writes, for error and
   panic handlers and middleware. Then list what writes without the app
   calling it: the web server's or framework's request line, the ORM's query
   log, HTTP client and task queue loggers, and the logging of
   authentication libraries. Look also for audit data kept outside the
   log: an audit table or admin history the framework maintains, an audit
   library, an error tracker, error mails. They may already answer a
   question the log leaves open. Note for each who writes it, which setting
   controls it, what it writes and from which values. A line that
   interpolates a request value, a URL, an SQL statement, an exception or a
   whole object is a candidate finding. Where the app masks a value, read
   how: a mask that matches one spelling misses the encoded one.
4. **Read the access line for what it is.** A line per request is not the
   record of an event: it carries no actor, target or effect. It is partial
   evidence all the same. Note what it does carry, such as status, route and
   address, and whether an operator's tool depends on it, as Fail2Ban does
   on a 401 line.
5. **Match entry points to events.** For each entry point, name the events of
   the [table of events](../SKILL.md#events-worth-logging) it should produce,
   for success, refusal and failure, and whether a call site produces them.
6. **Get real records.** Take one from the log store where you can read it,
   so the review covers what the platform added, renamed or lost on the way.
   Where the store is out of reach, run the app or the single handler locally
   and capture what it writes; where it cannot be run, read the record off
   the call site. Say in the report which of the three you used, and when
   the local run used a different server than production does. A local
   run shows nothing about the transport; what the collector and the store
   do is then read off their configuration and marked `code`.
7. **Run the checks** below against the running app.
8. **Read the path to the store.** In the logger, collector and unit
   configuration, look for level filters, sampling, rate and length limits,
   and for credentials stored in those files. Note where the records end up,
   who can read them there, and how long they stay. Records written before a
   fix stay in the store; when a finding shows a secret or personal data in
   the log, the store needs cleaning as well as the code.
9. **Write the report.**

## Checks to run

A reviewed app has no logging tests yet. Run these by hand against a local
instance with a throwaway database, and capture its log output. They are the
[tests of the skill](tests.md) reduced to what needs no
test harness.

| Check | How | Finding when |
|---|---|---|
| Markers | Send distinct marker strings as password, token, free text, an invalid value for each validated field, user agent, request ID header and forwarding header. Send each through every channel the app accepts it on: body, query string and header. Put one inside a URL the app stores or fetches. Where the app masks a parameter, send its name percent-encoded | A marker appears anywhere in the output. A user agent in a field the app keeps by decision is no finding |
| Access-granting identifiers | Use a valid private link or token and an unknown one | Either appears in the output |
| Refusals | Call each protected entry point without, with wrong and with insufficient credentials. In a large app, sample each access mechanism and say so | No event record, or one without reason and target. Where only an access line shows the refusal, say what it carries and what it lacks |
| Effect | Make a change fail or be refused, then read the state back. A read-only database file makes a write fail, and shows what the database library logs about a failed statement. Repeat a change that is already done | The output claims a change that did not happen, or the record was written before the change was stored |
| Run | Start the app, send one request, stop it with a termination signal | No start record, no stop record, or nothing that ties the records to a release and a run |
| Errors | Trigger an unexpected error whose message contains a marker. Look for a place that parses caller input outside validation | The message or SQL with values appears in the output, or a stack trace appears inside a security record or as a multi-line dump. A trace as frames in a diagnostic record of its own is no finding |
| Forged lines | Send a value containing a line break to every place that logs caller input | The output shows a second line the caller wrote |
| Level | Run at each level a deployment would plausibly set, such as `warning` and `error`, and with each documented switch that reduces logging | A security record disappears |
| Volume | Send a few hundred failed sign-ins or malformed requests from one peer | Every one writes a line and nothing bounds or summarises them |

Mark a check you could not run as not verified and say why. Mark a check
the app gives no occasion for, such as roles in an app with one role, as not
applicable.

## What counts as one finding

A finding is one thing that one change fixes. Count by the change, and list
in the row every entry point it affects:

- The common fields missing from every record are one finding together,
  however many fields it is. Name the logger setup or middleware as its
  place.
- Missing event records are one finding per catalog group that has an
  entry point in the app: sign-in and sessions; credentials; accounts and
  permissions; refused access; reads of sensitive data; changes to data;
  external effects; background work; service operation. List the entry
  points in the row. An app without any event records gets at most these
  nine findings. A line that exists and lacks the actor or target belongs
  to its group's finding and is not counted again.
- Output the app does not write itself is one finding per logger and kind
  of value, such as "ORM logger: SQL with values" or "request line: access
  key in the path", however many settings the fix touches.
- One call site is one finding when a single change to it fixes
  everything it does wrong, such as an access logger that writes the raw
  query string and so leaks a token, a password and message text. Name all
  of it in the row, at the severity of the worst. Split it only where the
  fixes differ.
- The same value written from two call sites is two findings, because it
  takes two changes.
- A field the app lacks by design is no finding. An app without accounts has
  no `actor_id` on public actions, a single-tenant app no `tenant_id`, an app
  with per-request credentials no `session_id`. List these under "By design".
- An identifier that grants access is never a missing `target_id`. Its
  presence in the log is the finding.

## Severity

| Severity | Meaning |
|---|---|
| High | The log holds something that works when read from it: a password, a live token or key, an access-granting identifier, or a credential in the logger or collector configuration. Or a caller can make the log state something false: a forged line, an address or identity the caller only claimed, an effect that did not happen. |
| Medium | The log holds user content, personal data beyond the IDs it needs, or SQL and exception text with values. Or the record of a sign-in, a credential, account or permission change, a refused access, a delete or a sensitive read is missing, or lacks actor, target, outcome or effect. Also: security records that depend on the log level or on sampling. |
| Low | The fact exists but is hard to use: unstable names, free text in place of fields, missing join keys, missing release or run, header text the caller chose, text lines where JSON was expected, a multi-line stack trace without values, a repeat recorded like the first change, missing start and stop records, no bound on what an unverified caller can write. Also: no record for ordinary edits of business data. |

Then weigh the finding by how it is reached, and say in the Gap column what
it takes:

- Lower it one step for each condition the caller cannot bring about: a
  debug setting, a development build, an administrator's own action. Lower
  it one step when the exposed value is single-use, expires within minutes
  or does not work on its own, as a hash or a public key. A condition the
  caller causes at will lowers nothing: an oddly spelled request, or a
  statement that fails on the caller's input.
- Raise missing records of ordinary edits to Medium where the data is what
  the app exists to protect, such as money, health or legal records.
- Something that departs from the letter of a rule and that you would not
  defend to the maintainers is no finding. List it under "Checked and not
  raised" with the reason, or under "By design" when the app made the
  choice on purpose. The table above still decides: a record that depends
  on the log level is Medium.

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

| # | Severity | Entry point | Gap | Written by | Evidence | Confirmed by |
|---|---|---|---|---|---|---|
| 1 | High | `GET /files/<token>` | The download token is written to the log on every download | web server request line | `server.conf:14`; marker check | run |
| 2 | Medium | `POST /api/keys`, `DELETE /api/keys/<id>` | Creating or revoking an API key leaves no record | app | `api/keys.py:41`, `:67` | run |
| 3 | Low | Logger setup; all entry points | No `version` or `instance_id` on any record | app | `logging_config.py:12` | code |

## Checks
| Check | Result |
|---|---|
| Markers | <what appeared, what stayed out; or not verified / not applicable, with the reason> |
| <one row for each check of the table> | |

## Checked and not raised
- <A departure from a rule that is no finding here, with the reason.>

## Suggested order of fixes
1. <Finding numbers, grouped by the change that resolves them.>

## Needed from the owner or operator
- <Records to remove from the store, a missing retention or access policy,
  access the review lacked. For software other people deploy: what the
  maintainer should document for operators.>

## Outside the logging scope
- <Security problems seen on the way that are no logging gaps, one line
  each.>
```

"Written by" is `app`, or the framework, server or library whose logger
produces the line, with the setting that controls it. "Confirmed by" is
`run` (a check showed it), `code` (read from the source) or `not verified`.
Leave both explanations out of the report.

Some findings have no fix inside the app's log calls. A key that the
protocol puts in the URL reaches the web server's request line whatever the
app does: name the real fix, such as moving the key to a header or
documenting the server's log setting, and say who can make it.
