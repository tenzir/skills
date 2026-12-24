---
name: tenzir-application-security-logging
description: Use when building or changing an application feature that should leave a security or audit trail, when adding an audit log or logging to sign-in, permissions, sensitive data access, payments, background jobs or service startup, when deciding which events and fields an app should log or what must stay out of logs, or when reviewing an existing app's logging or audit log. Covers the records an app writes about its own actions; metrics, tracing, performance logging and detections over existing logs are separate work. Includes an optional OCSF mapping.
metadata:
  uses:
    skills:
      - name: tenzir-ocsf
        when: The task asks to map the events to OCSF or to check OCSF schema coverage.
---

# Application Security Logging

Write the log records an investigator will need, while you build the feature.
During an incident, someone who has never seen this code reads the records to
reconstruct who did what, to what, from where, and whether it took effect. The
records are the only evidence left, so each one has to stand on its own.

This file is enough for most work. Look up the fields for a specific event,
such as a sign-in or a role change, in the
[event catalog](references/event-catalog.md). The guidance uses plain field
names and works with any logger, product or pipeline. To review an app that
already exists, follow the [review procedure](references/review.md). Map to
OCSF only when asked, with the [OCSF mapping](references/ocsf-mapping.md).
[Published guidance](references/sources.md) says where the rules follow
OWASP, NIST and PCI DSS, where they are stricter on purpose, and how the
field names map to OpenTelemetry and ECS.

The skill shapes the records only. Responses, status codes and business rules
stay exactly as the product specifies them.

## Workflow

When adding or changing a feature:

1. Read the logger setup and one record the app writes today. Where the
   project already has names for these facts, such as ECS or OpenTelemetry
   attributes, keep them and note the mapping to the names below beside the
   logger setup; [published guidance](references/sources.md) has the table.
2. Set the fields of the first table once, in the logger.
3. List the events the feature produces, for success, refusal and failure,
   from [Events worth logging](#events-worth-logging), and look each one up
   in the event catalog.
4. Write each record at the point where its outcome is known, following the
   [rules](#rules-that-make-records-trustworthy).
5. Add the [tests](references/tests.md) and run them.
6. Report what is still open: settings to fill, a missing retention policy
   or diagnostic channel, changes to existing output that need the owner's
   agreement, and the parts of the app the task left without records.

The work is complete when the tests pass and a captured record of each event
answers the six questions below.

## Six questions every record answers

1. **What happened?** A stable event name and how it ended.
2. **When?** The time it occurred, in UTC.
3. **Who did it?** The identity the app verified. An identity the caller only
   claimed is recorded separately, as the target of the attempt. A public
   action without sign-in has no actor, and the record says so by leaving
   the field out.
4. **To what?** The account, record or object the action was aimed at, and the
   tenant it ran in.
5. **From where?** The network peer the app observed, and the service,
   release, environment, host and running instance that wrote the record.
6. **Did it take effect?** What the app decided, what actually changed, and
   which request, session or job the record belongs to.

When a fact is unknown, leave its field out. Two exceptions say "unknown" in
words: an action whose effect is unknown carries `effect: "unknown"`, and a
release or environment that nobody has configured yet carries `unset`.

## Common fields

Use these names in every app so that records from different apps line up.
Write one JSON object per line through the app's structured logger. Set the
first group once, in the logger, so that no call site can forget it.

**On every record**

| Field | Content |
|---|---|
| `time` | When it occurred. UTC, RFC 3339, such as `2026-03-01T09:30:00.120Z`. |
| `event_id` | Fresh random ID for this record, such as a UUID. Unique per record. |
| `event` | Stable name, `<object>.<action>`, such as `auth.login`, `role.change`, `report.read`, `service.start`. The same name for success and refusal. |
| `schema_version` | Version of the app's log format. Start at `1` and raise it when a field changes meaning. |
| `level` | `info` for expected activity, `warning` for refusals and rejected input, `error` for failures and unknown effects. |
| `service` | Name of the service that wrote the record. |
| `version` | Release of that service, from build or deployment configuration. |
| `environment` | Deployment environment, such as `production` or `staging`. |
| `instance_id` | Random ID generated once at process start. It tells runs and replicas apart. |

Write all nine in the app. They tie a record to a release, an environment
and a run wherever it is stored. Where the project defines no release or
environment yet, add a setting that the build or the deployment fills, and
tell the person who asked that it is still to be set. Until then the field
holds `unset`, so the gap shows in every record. For a deployment that
stamps some of them itself, see
[Facts supplied from outside the app](#facts-supplied-from-outside-the-app).

**On every record written while handling a request or job**

| Field | Content |
|---|---|
| `request_id` | ID the server generates when a request, an inbound message on a long-lived connection, or a job run begins. Every record written for that request carries the same value. |
| `peer_address` | Address of the other end of the app's own connection. Behind a proxy this is the proxy. |
| `actor_id` | The verified identity performing the action, taken from the session or token. Present only after verification succeeds. |
| `tenant_id` | The tenant or workspace the action ran in, from the verified session or the authorized target. |
| `session_id` | A random reference created with the session and stored beside it. It links sign-in, use and sign-out. It is a different value from the session token or cookie and grants no access. With stateless tokens, a `sid` or `jti` claim serves when it grants nothing on its own. |
| `outcome` | `success`, `denied` (identity or permission check refused it), `rejected` (invalid input or wrong state), `failed` (an error stopped it) or `unknown`. |
| `reason` | Stable lowercase code for the cause of a refusal, rejection, failure or change that did not happen, and for why a session, lock or run ended, such as `invalid_credentials`, `role_required`, `not_found`, `validation_failed`, `dependency_timeout`. |
| `status` | The status code returned to the caller, when the protocol has one. |
| `duration_ms` | Time spent handling the request. |

**When the event has them**

| Field | Content |
|---|---|
| `target_type`, `target_id` | The account, record or object acted on, such as `user`/`u42` or `report`/`r7`. On a refusal this is the identifier the caller asked for, under the [refusal rule](#rules-that-make-records-trustworthy). |
| `claimed_actor_id` | The account an unverified caller presented a credential for, or an ended session belonged to, when the app resolved it to an existing account. It names who was aimed at and proves nothing about who acted. |
| `method` | How the caller was authenticated: `password`, `sso`, `api_key`, `basic`, `reset_token`. |
| `actor_type` | `user`, `service` or `system`, where the app has more than one kind of actor. A scheduled or automatic action is `system`, and `actor_id` names the job or rule. |
| `actor_roles` | The roles the actor held when the action ran, where permissions depend on them. A later role change then leaves old records readable. |
| `actor_tenant_id` | The actor's home tenant, when it differs from `tenant_id`, as for support staff acting in a customer's workspace. |
| `credential_id` | Internal, non-secret reference of the API key, token or certificate that authenticated the request. The same value its creation and revocation records carry, so the use of one key can be followed. |
| `connection_id` | Random ID generated when a long-lived connection opens, on every record written for it. |
| `decision` | `allow` or `deny`, when a permission check ran. |
| `effect` | `committed` (the change is stored), `none` (nothing changed), or `unknown` (the app cannot tell). Present on every event that tries to change something, including a refused attempt. A read has no `effect`. |
| `changed_fields` | Names of the fields whose values actually changed. Names only. |
| `old_state`, `new_state` | The object's state before and after, on a record whose action stored a state change. A create has only `new_state`. |
| `state` | The state the object is in and stays in, on every other record that reports one, such as a refusal for the wrong state. |
| `field`, `rule` | For rejected input: which known field failed and which rule (`required`, `type`, `range`, `length`, `format`, `allowed_values`, `unknown_field`). |
| `job_id`, `attempt_id`, `origin_request_id` | For background work: the job, this execution attempt, and the request that created the job. |
| `receipt_id` | Reference an external system returned when it confirmed an effect. |
| `error_code`, `error_class` | For a failure: a fixed code the app assigns, such as `db_write_failed`, and the type name of the exception. |
| `client_address` | The caller as a trusted proxy reported it. Search and count by this field when it is present; `peer_address` then holds the proxy. |
| `upstream_request_id`, `trace_id`, `span_id` | Join keys to other systems' records: the request ID a trusted proxy or gateway assigned, and the IDs of the app's active trace. |
| `host`, `region`, `cluster`, `namespace`, `pod`, `node` | Where the process runs, read once at start from the operating system or the environment. On every record when nothing else stamps them. |

Add event-specific fields from the catalog, such as `old_role` and `new_role`.
Keep to flat `snake_case` names.

**Apps without accounts, tenants or sessions.** A field describes a fact, and
an app that lacks the fact lacks the field. Its absence is then the correct
record:

| The app has | Fields it leaves out | What answers the question instead |
|---|---|---|
| Public actions with no sign-in | `actor_id` on those actions | `peer_address`, `request_id` and the target. "Who" has no answer by design. |
| One tenant | `tenant_id` | `service` and `environment` name the only tenant there is. |
| A credential on every request, such as basic auth or an API key, and no session | `session_id` | `actor_id` from the verified credential, `method`, and `credential_id` where an account can hold several. |
| A setting that switches sign-in off | `actor_id`, `session_id` while it is off | `auth_disabled: true` on every record written in that mode, and a `config.change` record when the setting changes. |
| One shared login | Nothing. `actor_id` names the shared account | The record cannot tell the people behind it apart; say so in the split note below. |

Note which rows apply beside the logger setup, so that a reviewer reads the
absence as a decision.

## Facts supplied from outside the app

The app is rarely the only thing that knows about a record. The transport
stamps a time and a host, the orchestrator knows the workload, a proxy has
seen the client, a tracing library holds the trace, an identity provider has
checked the password. Settle for each fact who supplies it:

1. **Find out what arrives.** Read what the repository and the task say about
   the deployment: manifests, unit files, logger, collector and proxy
   configuration. Where a log store exists, read one stored record of this
   app and list the fields the app did not write.
2. **Write every fact that is missing or unconfirmed.** A fact counts as
   supplied only when a stored record shows it, on every record, under a
   field an investigator can query. Everything else the app writes itself.
   With no deployment to inspect, such as a new app, a local run or a test
   harness, the app writes every field of this skill.
3. **Note the split.** Beside the logger setup, list each fact the platform
   supplies and the stored field that carries it. A fact noted there may
   leave the app's record; the note is what the next reader, the tests and
   the OCSF mapping go by.

Whatever the platform adds, the app always writes `time`, `level`,
`event_id`, its own `request_id`, `version` and the verified identity
(`actor_id`, `tenant_id`, `session_id`): nothing else ties them to the
action. For every common field,
[who supplies each fact](references/platform-facts.md#who-supplies-each-fact)
lists who else may hold it and what the app does then.

The same split applies to whole events. An identity provider records the
credential check, a gateway the rate limit, the orchestrator a crash, a
payment provider the charge. The app records its own part and the reference
that joins both sides; the [event catalog](references/event-catalog.md) says
which for each event.

The note is a comment or a short file next to the logger setup, one line
per fact:

```text
Log facts supplied outside the app (checked on a stored record, 2026-03-01):
  host        journald _HOSTNAME
  run         journald _SYSTEMD_INVOCATION_ID, beside the app's instance_id
  left out    tenant_id (single tenant), session_id (basic auth)
  retention   90 days in the log store, read access: operations team
  clock       host synchronised by NTP (chrony)
```

For what syslog, journald, container runtimes, Kubernetes, OpenTelemetry,
cloud logging and proxies attach on their own, and what collectors change on
the way, see [platform facts](references/platform-facts.md). Use it to know
what to look for; the stored record decides.

## Events worth logging

Log each of these whether it succeeds, is refused or fails. Refusals and
failures are what an investigator searches for first. The catalog lists the
fields for each one.

| Area | Events |
|---|---|
| Identity | Sign-in success and failure, sign-out, session expiry and revocation, token refresh, use of an invalid or expired session, reuse of a spent refresh token, use of a break-glass account, MFA challenges, password and credential changes, password reset requests, changes of login email, phone or recovery address, every failed check of a credential sent with the request, such as basic auth or an API key |
| Accounts and permissions | Account creation, disabling, enabling and deletion; role, group and permission changes; impersonation and delegated access |
| Access to data | Reads of sensitive records, every refused access, exports, downloads and bulk reads, sharing and public links |
| Changes to data | Create, update and delete of business records; file uploads and data imports; approvals and other state changes; consent given and withdrawn; deletes made by retention rules and other automatic cleanup |
| Money and external effects | Payments, refunds, email, webhooks and other calls that act outside the app |
| Background work | Job creation, every execution attempt, retries and completion; agent and tool calls |
| Input and errors | Rejected input, malformed requests, unknown operations, unexpected errors and dependency failures; failures of a security control, such as a CSRF check, a signature or a decryption |
| Service operation | Service start and stop, configuration and feature-flag changes, secret and key rotation, rate limits and lockouts, reads of the audit log, changes to logging settings, log write failures, runs of admin, migration and repair tools outside the request path |

Also log any action specific to this product that could expose data, change
who can do what, spend money or interrupt service. For an event the catalog
lacks, use its [template](references/event-catalog.md#any-other-event).

## Rules that make records trustworthy

- **Write one record per action, at the point where the outcome is known**,
  and give it its own `event_id`. When an action has stages that can end
  differently, such as a permission check followed by a write, or a job
  created now and executed later, write one record per stage and link them
  with `request_id` or `job_id`.
- **Report an effect only after it is confirmed.** Keep four facts apart: the
  attempt, the decision, the stored change and the external confirmation. Set
  `effect: "committed"` after the write succeeded. Set `effect: "none"` when a
  refusal, rollback or error left state as it was. Set `effect: "unknown"` and
  `outcome: "unknown"` when a call timed out or its confirmation was lost.
  Accepted for delivery is a different fact from delivered. A prepared
  response is a different fact from a received one. When an external command
  or API reports success and cannot say whether anything changed, compare
  the state before and after where that is cheap. Otherwise report
  `effect: "committed"`, meaning the requested state now holds, and note
  beside the logger setup that repeats of this action are not told apart.
- **Treat a write that changes nothing as a non-change.** Compare old and new
  values. Report `effect: "none"`, `reason: "unchanged"` and an empty
  `changed_fields` when they are equal. The same holds for a delete or a
  repeat that finds nothing left to do. `outcome` stays what the app
  answered the caller, so a repeat answered with success is
  `outcome: "success"` with `effect: "none"`.
- **Separate verified from claimed identity.** `actor_id` comes from a
  verified session or token only. A failed sign-in has no `actor_id`. The
  account it was aimed at is the `target_id`, and only when the app resolved
  the submitted name to an existing account. An identity that a gateway or
  identity provider established counts as verified once the app has checked
  the signature, or received it over the channel the deployment names as
  trusted.
- **On a refusal, record what was asked for and why.** Every refused,
  rejected or failed action names its requested target, including when a
  role check or the validation of another field stopped the request before
  the target was looked up. Put the requested identifier in `target_id` when
  it has the exact format the app generates, such as a UUID or `u` followed
  by a bounded number of digits, or when a lookup the handler makes anyway
  found the object. Any other caller-supplied string stays out of the log;
  write the record without `target_id`. The record uses lookups the handler
  already makes: a lookup added for the log costs load and can tell an
  unverified caller whether an object exists.
- **Keep the answer uniform and the record precise.** The caller may get
  one answer for "does not exist" and "exists but is not yours". The record
  carries the precise `reason`, `not_found` or `not_permitted`, wherever the
  app can tell them apart: a run of `not_permitted` from one actor is how
  probing of other people's objects shows. A query scoped to the caller's
  tenant cannot tell them apart, and `not_found` is then correct. Leave the
  owner, tenant and state of an object the caller may not see out of the
  record; the requested identifier leads an investigator to them. Where
  customers read these records, as in a tenant's own audit view, show them
  `not_found` for both.
- **Keep identifiers that grant access out of the log.** The test is
  whether the identifier alone reaches the object, with no other check.
  Where it does, the identifier is a credential: the token in a booking,
  share, invitation, feed or reset link, a key ID that doubles as the key.
  An object ID that still sits behind a permission check, UUID or not, is an
  ordinary `target_id`. This rule comes before the refusal rule. After a lookup that succeeded, name the object by
  an internal ID that grants nothing. After a lookup that failed, write the
  record without `target_id`; `reason: "not_found"`, the event name and the
  peer are the evidence. An object known only by such an identifier gets a
  second, internal reference for the log, as a session gets `session_id`.
- **Name the rule that failed.** For rejected input, set `field` to the known
  field name and `rule` to the kind of failure. For a property the app does
  not know, set `rule: "unknown_field"` and leave `field` out. For a body that
  cannot be parsed, use `reason: "malformed_request"` and take nothing from
  the body. What was established before parsing stays: the verified actor,
  the peer and the route.
- **Take the peer from the connection.** `peer_address` is always the other
  end of the app's own connection. Ignore `X-Forwarded-For` and similar
  headers unless the deployment names the proxy as trusted. When it does,
  `peer_address` is that proxy and `client_address` holds the caller it
  reported: the entry the trusted proxy added, never the first entry of a
  list the caller can extend. Where framework middleware has already
  replaced the remote address with the forwarded one, and is configured
  with the proxies it trusts, record that value as `client_address` and
  leave `peer_address` out. Middleware that trusts any sender gives a value
  the caller chose; report that.
- **Generate identifiers on the server.** Create `request_id`, `event_id` and
  `session_id` yourself. Request IDs, trace IDs and tenant headers sent by the
  caller are untrusted input. Request data never overrides a common field.
  An ID assigned by a proxy the deployment names as trusted, or by the app's
  own tracing library, goes into `upstream_request_id`, `trace_id` and
  `span_id`, beside the `request_id` the app made. Proxies and tracing
  libraries often continue an ID the caller sent, so these three are join
  keys and prove nothing about origin.
- **Give every job attempt its own `attempt_id`.** Keep `job_id` stable across
  retries and carry `origin_request_id` from the request that created the job.
  A repeated call that returns an earlier result without doing the work again
  says so, such as `reason: "already_completed"` with `effect: "none"`.
- **On a long-lived connection, treat each inbound message as a request.**
  A WebSocket or other socket app generates a `request_id` per message that
  acts and a `connection_id` once per connection, and takes `peer_address`
  from the connection. Its entry points are the message handlers. Where the
  app checks the session on a message, a failed check is a
  [rejected session](references/event-catalog.md#rejected-session). Where
  it checks only when the connection opens, an ended session keeps acting
  on the open connection: report that as open, since changing it is a
  change to the product.
- **Make a bulk action traceable to its objects.** One record with
  `record_count` and the selection (`scope` or a filter name) is enough when
  the selection can be run again. For sensitive records, or a selection
  that cannot be reproduced, add the IDs up to a fixed bound, or write one
  record per object under the same `request_id`.
- **Record startup and shutdown.** Emit `service.start` once per run, at the
  moment the service is ready to serve, and `service.stop` on every orderly
  exit, including end of input and termination signals. Records the app
  writes earlier in the run, such as a configuration load or a migration,
  carry the same `instance_id`; `service.start` marks the point from which
  work was accepted. A run that fails before that point has no
  `service.start` and ends with `service.stop` and `reason: "fatal_error"`.
  Both carry the common fields, so every record can be tied to a release and
  a run. `service.start` also carries everything the app knows about where
  it runs, such as `host` and `region`, whoever else stamps them. A server
  that forks workers gives each process its own `instance_id` and start
  record. A command-line or batch run writes `service.start` when it begins
  its work. A function platform that freezes instances gives no reliable
  stop; the start per cold start is the record.
- **Keep security events independent of debug settings and sampling.** They
  are written at every log level configuration the app supports, on a path
  the level setting does not filter. Hold the path to the log store to the
  same standard: level filters, sampling, rate limits and line-length limits
  in the transport and the collector are sized to let these records through
  whole.
- **Bound what an unverified caller can make the app write.** Failed
  sign-ins, rejected sessions and malformed requests cost a caller nothing,
  and a flood of them fills the disk and buries the rest. Set a threshold
  per caller address (`client_address` where a trusted proxy supplies it,
  otherwise `peer_address`), event and reason, well above what a person
  produces. Beyond it, replace the single records with one summary per
  window: the same event name, `outcome` and `reason`, with
  `suppressed_count` and `window_s`, written when the window closes. Three
  kinds of record are always written whole: stored changes, refusals to a
  verified actor, and failures that resolved to an existing account, so the
  accounts under attack stay listed. Where a standard requires every
  attempt, as PCI DSS does, or an operator's tool counts single lines, as
  Fail2Ban does, the owner sets the threshold above that or turns the bound
  off.
- **Keep each record within the smallest limit on its path.** Container
  runtimes split a line at 16 KB, journald at 48 KB, and a syslog receiver
  may cut or drop a message over 2048 bytes. Cap every string value at a
  fixed length and every list at a fixed count, so that a record stays one
  line of a few kilobytes at most.

## What stays out of the log

This list covers every line the app writes to any log, on standard output
and standard error alike: security records, debug output, error handlers,
and the request lines and stack traces a framework or server prints by
default. They travel through the same collectors into the same stores, so a
secret in a debug line is as exposed as one in a security record.

Build each record from an explicit list of named fields. Pass identifiers,
codes, counts and names; leave content behind.

- Passwords, tokens, session cookies, API keys, signed links, recovery codes,
  private keys, identifiers that grant access, and any fragment or hash of
  them.
- Request bodies, headers and query strings as a whole, and the raw request
  path. Write the route pattern, such as `/reports/{id}`, and the target in
  its own field. Frameworks bind form fields from the query string too, so
  a password can arrive there.
- URLs the app stores or fetches for a user, beyond scheme and host. Their
  paths and query strings carry other services' tokens.
- User-written content: free text, memos, messages, file contents, exported
  rows, prompts.
- The raw login name on a failed sign-in. People type passwords into the
  username field.
- Exception messages, SQL with its values, dependency error text and the
  local values of a stack trace. A security record carries a fixed
  `error_code` and the error class; see Diagnostic detail below.
- Details of another tenant's data: its owners, state and contents. An
  identifier the caller itself sent is recorded under the refusal rule.
- Personal data beyond the stable internal IDs needed to name actor and
  target, and beyond `peer_address` and `client_address`. Network addresses
  are personal data in many jurisdictions. The log holds them because "from
  where" has no answer without them, and they fall under its retention
  period.
- The user agent and other header values the caller chooses. Where the
  product needs one for investigations, write it as one named field, such as
  `user_agent`, cut to a fixed length.
- Values that failed validation, and property names the app does not know.
- Caller-supplied identifiers that neither have the app's ID format nor name
  an existing object.

Let the JSON encoder serialize every value so that line breaks and quotes in
input cannot forge a second record.

**Access lines.** A web server's line per request is a different thing from
the record of an event: it knows no actor, target or effect. Keep one where
operations need it, as a structured record with `http_method`, `route` (the
pattern), `status`, `duration_ms` and `request_id`, under the same list as
above.

**Diagnostic detail.** Developers still need the exception message and the
stack trace. Prefer a separate diagnostic channel, such as an error tracker
or a log stream of its own, with the same `request_id` and `event_id` on
both sides. Messages and local values can carry input, so that channel
holds sensitive data: give it its own access rules and a short retention.
Standard error usually ends in the same store as the records. Where the app
has no separate channel, write one diagnostic record per error beside the
security record: a single JSON line with the same `request_id`, the error
class and the stack trace as frames (file, function, line). The exception
message joins it where it is fixed text of the app's own, or where the
owner accepts that this stream holds input values. Tell the person who
asked that a diagnostic channel is missing.

**Output that already exists.** An app writes lines of its own before this
skill arrives, and so do its framework, web server, ORM, HTTP client and
task queue. When adding records, remove secrets, access-granting
identifiers and user content from those lines, whoever writes them: a
library logger that prints SQL with values or full URLs is configured to
stop. Propose every other change to existing output and wait for the
owner's agreement, such as silencing a traceback, or replacing a request
line that operators or tools like Fail2Ban read. Where the app's only
logger is unstructured, write the JSON records on a path of their own
beside it and say that the stream is mixed.

**Retention, access and integrity.** State beside the logger setup how long
the records are kept, who may read them, and that the identity the app runs
as can append records and cannot change or delete stored ones, as the
product's policy says. Where no policy exists, report that to the person who
asked instead of choosing a period; [published guidance](references/sources.md)
lists the periods the common standards name. An audit trail the app keeps
in its own database goes into an append-only table, written through an
account that can insert and cannot update or delete where the database has
accounts, and guarded by a trigger or the file's permissions where it has
none. For software that other people deploy,
these are each operator's decisions: document which records the app writes
and which settings affect them.

## When something goes wrong while logging or handling

Catch unexpected errors at the outer request or job boundary. Write one
record, under the action's own event name when it is known and as
`app.error` otherwise, with `outcome: "failed"`, a fixed `error_code`, the error
class, and `effect` where the action would have changed something, set to
what is known. Then return the error answer the product specifies.

**A failed log write leaves the app running.** For permission changes,
credential changes, payments and deletes of business records, write the
record after the change is stored and before the answer goes to the caller.
When that write fails, finish the request, answer according to what was
stored, and report the failure on a second channel: a health signal, a
metric, standard error or a fallback file. The gap is then visible and has
a start and an end. Write `log.write_failed` with the number of lost records
once the log accepts records again.

Where the product requires that such a change never goes unrecorded, build
that in: store the record in the same transaction as the change, in an
outbox table that a relay ships, or write an intent record first and refuse
the action when that write fails. Stopping the service on a failed write is
a further step that some regulated systems take. It turns a full disk into
an outage, so build it only when the owner asks for it.

The app learns of a failed write only from its logger. Use a write path that
returns or raises the error, as a write to a closed standard output does, and
check it for those events. Many loggers buffer or swallow write errors; say
so in the report where the app's logger gives no such signal. A record lost after it left the process, to a
journald rate limit, a collector or the store, is invisible to the app; the
read-back test and the store's own monitoring cover that part.

## Test the records

Add the [tests](references/tests.md): they capture the log output, parse
each line and compare it with the state the app is actually in. They cover
every event's success, refusal and failure, the fields on every record,
start and stop, markers that must stay out, refusals, the path to the log
store, the bound on floods, forged lines and a failed log write.

## Review an existing app

Follow the [review procedure](references/review.md). It says how to list the
entry points and log call sites, how to get a real record when the log store
is out of reach, which checks to run against an app that has no logging
tests, and how to write the report. In short: every finding names its entry
point and its evidence, and says whether a run, the code or nothing confirmed
it.

## Optional OCSF mapping

Keep the native records as the source. When the task asks for OCSF, follow the
[OCSF mapping](references/ocsf-mapping.md) and use the `tenzir-ocsf` skill to
look up classes and attributes for the target version.
