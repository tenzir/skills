---
name: tenzir-application-security-logging
description: Use when building or changing an application feature that should leave a security or audit trail, when adding logging to sign-in, permissions, sensitive data access, payments, background jobs or service startup, when deciding which events and fields an app should log or what must stay out of logs, or when reviewing an existing app's logging. Covers the records an app writes about its own actions; metrics, tracing, performance logging and detections over existing logs are separate work. Includes an optional OCSF mapping.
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

The skill shapes the records only. Responses, status codes and business rules
stay exactly as the product specifies them.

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

When a fact is unknown, leave its field out. When the effect of an action is
unknown, say so explicitly with `effect: "unknown"`.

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
| `request_id` | ID the server generates when a request or job run begins. Every record written for that request carries the same value. |
| `peer_address` | Address of the caller as the trusted network layer observed it. |
| `actor_id` | The verified identity performing the action, taken from the session or token. Present only after verification succeeds. |
| `tenant_id` | The verified actor's tenant or workspace. |
| `session_id` | A random reference created with the session and stored beside it. It links sign-in, use and sign-out. It is a different value from the session token or cookie and grants no access. |
| `outcome` | `success`, `denied` (identity or permission check refused it), `rejected` (invalid input or wrong state), `failed` (an error stopped it) or `unknown`. |
| `reason` | Stable lowercase code for refusals, rejections, failures and changes that did not happen, such as `invalid_credentials`, `role_required`, `not_found`, `validation_failed`, `dependency_timeout`. |
| `status` | The status code returned to the caller, when the protocol has one. |
| `duration_ms` | Time spent handling the request. |

**When the event has them**

| Field | Content |
|---|---|
| `target_type`, `target_id` | The account, record or object acted on, such as `user`/`u42` or `report`/`r7`. On a refusal this is the identifier the caller asked for. |
| `decision` | `allow` or `deny`, when a permission check ran. |
| `effect` | `committed` (the change is stored), `none` (nothing changed), or `unknown` (the app cannot tell). Present on every event that tries to change something, including a refused attempt. A read has no `effect`. |
| `changed_fields` | Names of the fields whose values actually changed. Names only. |
| `old_state`, `new_state` | The object's state before and after, on a record whose action stored a state change. A create has only `new_state`. |
| `state` | The state the object is in and stays in, on every other record that reports one, such as a refusal for the wrong state. |
| `field`, `rule` | For rejected input: which known field failed and which rule (`required`, `type`, `range`, `length`, `format`, `allowed_values`, `unknown_field`). |
| `job_id`, `attempt_id`, `origin_request_id` | For background work: the job, this execution attempt, and the request that created the job. |
| `receipt_id` | Reference an external system returned when it confirmed an effect. |
| `error_code` | Fixed code and error class for a failure, such as `db_write_failed`. |
| `client_address` | The caller a trusted proxy resolved. `peer_address` then holds the proxy. |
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
| A credential on every request, such as basic auth or an API key, and no session | `session_id` | `actor_id` from the verified credential, and `method`. |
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

| Fact | Who else may hold it | What the app does |
|---|---|---|
| `service`, `environment`, `instance_id` | Syslog and journald name the program and process; a Kubernetes collector adds namespace, pod and labels; a cloud agent adds the resource; an OpenTelemetry resource carries all three | Write them, unless step 2 confirmed a stored field for the same fact. A pod name tells replicas apart and survives a container restart, so `instance_id` stays the field that tells runs apart. |
| `version` | Rarely anyone. An image tag or revision name arrives only where a collector keeps it, and a tag such as `latest` names no release | Write it. The build knows the release. |
| Host, node, pod, region | Syslog and journald add the host; collectors and cloud agents add node, pod, zone and account | Add `host`, and the others where they exist, when nothing stamps them. |
| `time`, `level`, `event_id` | Every transport adds the time it received the line, often a priority, sometimes a record ID of its own | Always write all three. `time` is the moment of the action, and `event_id` is the one ID that survives re-delivery. Keep the transport's time as a second fact; the gap shows delay. |
| `request_id` | A proxy, gateway or tracing library has its own ID for the same request | Always write your own `request_id`. Add `upstream_request_id`, `trace_id` and `span_id` so the records join. |
| `peer_address` | The proxy's access log has the client address | Write what the app observed, and `client_address` when a trusted proxy resolved the caller. |
| `actor_id`, `tenant_id`, `session_id` | A gateway or identity provider verified the token and logged the sign-in | Write them on every record from the verified token. The app's records are the only ones that tie the identity to the action. |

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
| Identity | Sign-in success and failure, sign-out, session expiry and revocation, use of an invalid or expired session, MFA challenges, password and credential changes, every failed check of a credential sent with the request, such as basic auth or an API key |
| Accounts and permissions | Account creation, disabling, enabling and deletion; role, group and permission changes; impersonation and delegated access |
| Access to data | Reads of sensitive records, every refused access, exports, downloads and bulk reads, sharing and public links |
| Changes to data | Create, update and delete of business records; approvals and other state changes; consent given and withdrawn; deletes made by retention rules and other automatic cleanup |
| Money and external effects | Payments, refunds, email, webhooks and other calls that act outside the app |
| Background work | Job creation, every execution attempt, retries and completion; agent and tool calls |
| Input and errors | Rejected input, malformed requests, unknown operations, unexpected errors and dependency failures |
| Service operation | Service start and stop, configuration and feature-flag changes, secret and key rotation, rate limits and lockouts, reads of the audit log, log write failures, runs of admin, migration and repair tools outside the request path |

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
  response is a different fact from a received one.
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
- **On a refusal, record what was asked for.** Every refused, rejected or
  failed action names its requested target, including when a role check or
  the validation of another field stopped the request before the target was
  looked up. Put the requested identifier in `target_id` when it has the
  exact format the app generates, such as a UUID or `u` followed by digits,
  or when it names an existing object. Any other caller-supplied string stays
  out of the log; write the record without `target_id`. Use one `reason` for
  "does not exist" and "exists but is not yours" wherever the caller gets one
  answer for both. Leave the owner, tenant and state of an object the caller
  may not see out of the record.
- **Keep identifiers that grant access out of the log.** Where knowing an
  identifier is enough to reach the object, the identifier is a credential:
  the token in a booking, share, invitation or reset link, an unguessable
  object ID in a URL, a key ID that doubles as the key. This rule comes
  before the previous one. After a lookup that succeeded, name the object by
  an internal ID that grants nothing. After a lookup that failed, write the
  record without `target_id`; `reason: "not_found"`, the event name and the
  peer are the evidence. An object known only by such an identifier gets a
  second, internal reference for the log, as a session gets `session_id`.
- **Name the rule that failed.** For rejected input, set `field` to the known
  field name and `rule` to the kind of failure. For a property the app does
  not know, set `rule: "unknown_field"` and leave `field` out. For a body that
  cannot be parsed, use `reason: "malformed_request"`; such a record has no
  actor and no action beyond the parse failure.
- **Take the peer from the trusted layer.** `peer_address` is the address the
  server or a configured trusted proxy observed. Ignore `X-Forwarded-For` and
  similar headers unless the deployment names the proxy as trusted. When it
  does, record the resolved caller as `client_address` and keep
  `peer_address` as observed.
- **Generate identifiers on the server.** Create `request_id`, `event_id` and
  `session_id` yourself. Request IDs, trace IDs and tenant headers sent by the
  caller are untrusted input. Request data never overrides a common field.
  An ID assigned by a proxy the deployment names as trusted, or by the app's
  own tracing library, goes into `upstream_request_id`, `trace_id` and
  `span_id`, beside the `request_id` the app made.
- **Give every job attempt its own `attempt_id`.** Keep `job_id` stable across
  retries and carry `origin_request_id` from the request that created the job.
  A repeated call that returns an earlier result without doing the work again
  says so, such as `reason: "already_completed"` with `effect: "none"`.
- **Record startup and shutdown.** Emit `service.start` once per run, at the
  moment the service is ready to serve, and `service.stop` on every orderly
  exit, including end of input and termination signals. Records the app
  writes earlier in the run, such as a configuration load or a migration,
  carry the same `instance_id`; `service.start` marks the point from which
  work was accepted. A run that fails before that point has no
  `service.start` and ends with `service.stop` and `reason: "fatal_error"`.
  Both carry the common fields, so every record can be tied to a release and
  a run. `service.start` also carries everything the app knows about where
  it runs, such as `host` and `region`, whoever else stamps them.
- **Keep security events independent of debug settings and sampling.** They
  are written at every log level configuration the app supports. Hold the
  path to the log store to the same standard: level filters, sampling, rate
  limits and line-length limits in the transport and the collector let these
  records through whole.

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
  its own field.
- User-written content: free text, memos, messages, file contents, exported
  rows, prompts.
- The raw login name on a failed sign-in. People type passwords into the
  username field.
- Exception messages, stack traces, SQL and dependency error text. Log a fixed
  `error_code` and the error class.
- Details of another tenant's data: its identifiers, owners and state.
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
stack trace. Send them to a separate diagnostic channel, such as an error
tracker or a log stream of its own, and put the same `request_id` and
`event_id` on both sides. Messages and traces can carry input values, so
that channel holds sensitive data: give it its own access rules and a short
retention. Standard error usually ends in the same store as the records, so
it is no such channel. Where the app has none, the detail stays unwritten
and the record carries `error_code` and the error class.

**Retention and access.** State beside the logger setup how long the records
are kept and who may read them, as the product's policy says. Where no
policy exists, report that to the person who asked instead of choosing a
period.

## When something goes wrong while logging or handling

Catch unexpected errors at the outer request or job boundary. Write one
`app.error` record with `outcome: "failed"`, a fixed `error_code`, the error
class, and `effect` set to what is known, then return a generic error.

Decide per event whether the action may proceed without its record. For
permission changes, credential changes, payments and deletes of business
records, write the record after the change is stored and before the answer
goes to the caller. When that write fails, the change can no longer be
refused unless record and change share a transaction: stop with a non-zero
exit code, so that a silent gap cannot hide a change. Where the log is
written first, as an intent, refuse the action when the write fails.

The app learns of a failed write only from its logger. Use a write path that
returns or raises the error, as a write to a closed standard output does, and
check it for those events. A record lost after it left the process, to a
journald rate limit, a collector or the store, is invisible to the app; test
step 8 and the store's own monitoring cover that part.

## Test the records

Add tests that capture the log output and parse each line.

1. For each event, exercise a success, a refusal and a failure. Assert the
   event name, `outcome`, `reason`, `actor_id`, `target_id` and `effect`.
2. Compare each record with the actual state. After a refused or failed
   change, read the state back and assert it is unchanged and the record says
   `effect: "none"`. After an unchanged write, assert `changed_fields` is
   empty.
3. Assert every record has all nine fields of the first table, that
   `event_id` values are unique, and that all records of one request share a
   `request_id`. For a field the logging setup notes as supplied by the
   platform, assert it on a stored record instead.
4. Start and stop the process. Assert exactly one `service.start`, written
   before the first request record and with the `instance_id` of every other
   record of the run, and `service.stop` as the last record.
5. Send marker values as password, token, free text, user agent and error
   message, and as a forwarding header from a peer the deployment does not
   name as a trusted proxy. Assert that none appears anywhere in the log
   output.
6. Request an object that does not exist and, where the app has tenants, an
   object of another tenant. Assert both records carry the requested ID and
   the same `reason`, and neither names the other tenant. Send a marker string as an identifier and
   assert it is absent from the log. Where an identifier grants access, such
   as a link token, use a valid one and an unknown one and assert neither
   appears in the log.
7. Have a caller without the needed role, or without valid credentials
   where the app has one role, act on a valid target. Assert the refusal
   record carries that `target_id`.
8. Where a log store exists, send one record through the real path and read
   it back. Assert that it arrives as one parsed record, that `time`,
   `level` and `event_id` hold what the app wrote, and that service, release,
   environment and instance can each be read from it.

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
