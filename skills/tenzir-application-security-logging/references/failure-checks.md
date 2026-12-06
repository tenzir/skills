# Keep sensitive actions and their logs consistent

[Transactions](#when-a-committed-change-requires-durable-evidence) · [Delivery choices](#choose-delivery-guarantees) · [Loss and duplication](#reconcile-delivery-across-hops) · [Unexpected errors](#exercise-failures-outside-the-happy-path)

## Build each record from facts about one stage

Keep a small immutable context for the operation. Construct an allowlisted event for each transition. Keep service release, event contract version and policy revision distinct. A transaction, a response writer and a downstream consumer observe different facts. Their outcomes may legitimately differ. Use names and units that preserve that distinction.

| Observation | Example fields | Evidence |
|---|---|---|
| Report prepared | business_outcome=prepared, bytes_prepared=23 | Encoded response buffer |
| Write fails | transport_outcome=aborted, intended_status=200, reason=write_failed | Error from checked write or abort callback |
| Receipt | receipt_ref, received_at | Verified destination acknowledgement for this operation |

Omit transmitted status and bytes written when unknown. A failure record must not inherit a success flag, stale reason, previous actor or foreign resource context. Test forbidden combinations as well as required fields. When an unexpected exception occurs, preserve facts already established and mark only uncertain effects unknown.

## Separate who acted from who may see the event

The initiating tenant, resource owner and permitted audience can differ. Resolve access before enriching a denied request with object metadata. Use separate projections for restricted investigators and tenant-visible logs. Explicitly authorize each view and export. A tenant label in the payload cannot enforce isolation. Scope deduplication, lookup and pseudonyms to their intended domains. Prefer safe internal references. For low-entropy inputs use a purpose-scoped keyed pseudonym only when correlation is justified. Plan key rotation, deletion and multi-replica consistency.

Try a real foreign ID and a nonexistent ID. Inspect both tenant views, shared diagnostics, exports, dead letters and support tools. Verify no unauthorized owner, resource, initiator, peer, status history or linked operation can be inferred. Restrict and minimize any intentionally retained cross-tenant evidence.

## When a committed change requires durable evidence

1. Validate and authorize each invocation, including retries. Scope the idempotency key to tenant and action. Bind it to canonical business parameters. Reject conflicting reuse and serialize concurrent duplicates. Keep raw caller keys out of logs.
2. In one transaction persist the effect, deduplication result and immutable outbox event. Check affected rows. Failure to record mandatory evidence aborts the change. Record denied, no-op and replay decisions separately without claiming new effects.
3. Publish committed rows with original event ID, time, subject and producer release. Separate publisher metadata. Avoid holding business locks over network I/O. Bound batches, retries and backlogs. Define poison-record isolation and alerting.
4. Acknowledge only after the agreed durable handoff. If acknowledgement is lost, resend the same event. Enforce uniqueness at the sink and compare immutable payloads on collision. Flag discrepancies and preserve pending evidence. Never silently accept a conflicting duplicate.
5. On uncertain commit, reconcile the ledger by a safe operation reference. Never repeat an external effect just to repair evidence. An outbox guarantees only the local transaction. External providers need their own idempotency or reconciliation.

## Failure tests

- Crash before commit, after commit and after sink acceptance before acknowledgement. Restart under a different release. Verify balances or equivalent business state, event IDs, payloads and original producer metadata.
- Reject an outbox insert and separately reject archive writes. Confirm the agreed behavior, independent signal and recovery. Test silent ignored writes and conflicting archive IDs.
- Stop draining a healthy connection. Set a latency budget and finite capacity. Check behavior during saturation and after draining. A synchronous write may hang indefinitely. Choose bounded admission or backpressure and a timeout supervised outside the blocked thread. Keep optional diagnostics off the critical path.
- For mandatory evidence, stop or refuse the affected operation safely when durable recording is impossible. For best-effort telemetry, define bounded drops and independent counters. An exit code only helps when a supervisor observes it.
- Redeliver concurrently and change parameters under the same key. Verify distinct attempt records, one authorized effect, stable receipt, no duplicate disclosure and no sensitive content in diagnostics.

## Test the evidence checker itself

Build the expected list from independent inputs and committed ledger state. Match each committed effect to one distinct success event by tenant, stable business receipt and effect details. Then check source-to-sink ID multiplicity and payload integrity. Check each record against its own stage. A matching value somewhere in a request can conceal a false value elsewhere. Count actual external submissions independently of returned receipts. Prefer explicit correlation IDs and drain barriers to sleep-based capture windows.

In an authorized disposable fixture remove one mandatory event before publication while retaining the effect. The checker must fail even if every remaining event arrived intact. Also substitute a constant identifier, swap tenants, duplicate a success and inject a contradictory status. Fail the test for an absent required check, a missing response or an unexpected process exit.

Reuse the application's existing idempotency rules. Preserve a stable business receipt across restarts and new request or attempt IDs on retry. Define replay windows, retention, key rotation and what happens after expiry. If callers can put secrets in a key, minimize it in private ledger storage as well as in telemetry. Protect any required raw value and document its purpose.

## Choose delivery guarantees
Decide with the feature owner whether an unavailable log may block the action. Avoid making routine diagnostics a prerequisite for service. If an external action succeeds and its final log write fails, preserve the known effect and signal the evidence gap independently. Never report a business failure solely because publication failed.

- For routine telemetry use an existing platform collector or an OpenTelemetry logging bridge. With OTLP put structured data inside a log record envelope. Verify nested fields at the destination. Keep mandatory audit events independent of trace sampling and debug levels.
- For changes requiring durable evidence, insert an audit or outbox row in the business transaction. Persist denied or rolled-back attempts separately. If evidence is mandatory before disclosure, check durable recording before releasing data. Never weaken authorization when logging fails.
- Retry recoverable publication failures within a defined budget. Monitor backlog, partial rejection and missing outcomes. Keep durable source evidence for reconciliation. An exporter success code alone cannot prove receipt. Do not retry OTLP partial-success batches or repeat business actions to replay logs.

For critical paths, include the following checks in implementation and release tests.

Use synthetic fixtures and isolated destinations. Exercise allowed, denied, unknown target, cross-user or cross-tenant, failure and retry cases where applicable. Compare the response with independent reads of committed state or destination receipts. Check denials for both leaked data and side effects.

Read the actual sink. Compare expected observations with received event IDs, outcomes and identities. Count missing, duplicate, malformed and unexpected records separately. Test a collector outage or rejection and recovery. Inject a secret canary and multiline input, then inspect all accessible outputs. In an isolated test copy, confirm removing a permission guard or required event makes the tests fail.

## Reconcile delivery across hops

Define the expected multiplicity and observation window for each destination. Compute expected events from the independent action ledger and reconcile emission first. A source dump alone misses events never emitted. Distinguish distinct observations, delivery attempts, receiver acknowledgements, permanent rejection, pending retries, retained copies and verified unique effects. Compare identity and payload fidelity even when counts agree.

For a bounded fixture with one intended copy per event, extract one opaque source ID per line. Scope IDs by producer when necessary. Use an unambiguous encoding. Fail extraction on missing or malformed IDs. Exclude transport acknowledgement rows from expected observations. Preserve duplicates in the retained list. Run from the skill directory.

    python scripts/reconcile.py expected.ids retained.ids

Exit 0 means exact ID agreement, 1 means differences and 2 means invalid input. This checks multiplicity only. It holds IDs in memory. Independently compare critical fields, types, event times, resource bindings and effects. A duplicate with a conflicting payload deserves investigation. Measure lateness and mark pending records before declaring permanent loss.

For OTLP inspect the response body as well as transport status. Never retry a populated partial-success response. Record the rejected count or warning and reconcile independently. Test temporary and permanent downstream rejection behind a healthy collector, queue exhaustion, replay, worker restart and forged resource claims. Configure authenticated workload binding and compare against event-time inventory. Test copied identifiers of a real neighboring workload as well as nonexistent identifiers. Passing data through a collector supplies no proof of origin. See the [OTLP specification](https://opentelemetry.io/docs/specs/otlp/).

## Exercise failures outside the happy path

At the outer request or worker boundary, distinguish an anticipated dependency error from an unexpected application exception. Keep stage and commit state in trusted context before calling code that may fail. Capture a fixed diagnostic code and a correlation reference. Avoid serializing exception strings, stack locals or nested causes. Never continue with potentially corrupted state. Arrange safe termination and supervisor evidence for unrecoverable failures.

For Go, recover only at an appropriate goroutine boundary when safe, and check write errors. For Python, handle ordinary exceptions at dispatch and account for stream flush on shutdown. For Node, handle rejected promises and asynchronous stream errors, or use checked writes for a small synchronous adapter. Never log a sink failure recursively to the broken sink. Use independent health reporting or a documented exit code. Never write diagnostics into the protocol response stream.

For sensitive reads distinguish authorization, bytes prepared, bytes handed to transport, aborted writes and confirmed receipt. Count encoded bytes. Unknown progress stays unknown. For unavailable audit storage specify which actions can proceed, which must stop before an effect, and how to reconcile an effect that already happened. Include tests for failure after the first successful record.
