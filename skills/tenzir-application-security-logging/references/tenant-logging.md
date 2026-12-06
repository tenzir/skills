# Logging for shared services

## Decide who needs which evidence

Before adding hooks, define the audience, durability and failure behavior for each observation. Use the same event ID for projections of one observation. Keep distinct IDs for separate decisions and effects.

| Observation | Restricted evidence | Tenant view |
|---|---|---|
| Committed sensitive change | Durable event with actor, scope, operation, target and proof of change | Authorized tenant, safe target, occurrence time, action, outcome and event reference |
| Denied read or missing target | Safe decision and source. Resolve foreign metadata only if specifically authorized. | Same public outcome for foreign and absent objects. Exclude foreign IDs, owners and links. |
| Forbidden admin action or attempted log access | Durable restricted decision when needed to investigate abuse. Bound attacker-driven volume. | Expose only to an authorized audience. A denial must not grant visibility. |
| Audit history read, export or deletion | Reader, scope, policy, result and count in a separate restricted trail | Avoid recursive reads and disclosing investigator activity. |
| Diagnostic or response write | Bound delivery and count drops independently | Keep internal errors and traces private. |

Authorize the query and every page, download and subscription server-side. Derive scope from verified identity. Enforce it in storage queries and explicitly allowlist projected fields. Validate that the tenant, actor and resource belong together. Do not trust a client filter, routing label or cursor to authorize access. Prevent cross-tenant cache reuse.

## Make partial history visible

Preserve occurrence time and units. Include a safe actor and operation reference when justified. Return tenant-scoped freshness, such as pending evidence, a verified through-sequence or an explicit unknown state. Do not use a global count or sequence that exposes other tenants. A recent timestamp alone cannot prove there are no earlier gaps. Bound page size and scope cursors to the tenant, query and snapshot. Detect stale cursors. Never silently truncate history.

## Bound contention and loss

Apply per-tenant admission limits or reserved capacity inside an overall bound. Reserve room for critical decisions and recovery. Count bytes as well as records. Include a plan for a global outage. A flood of denials should not block every tenant or force an unaudited disclosure. Document rejection, retry and emergency policy. Keep maintenance available at capacity.

Decouple optional diagnostics from mandatory evidence. For a bounded optional queue, count drops through an independent health channel. For critical evidence use a durable path. On asynchronous streams a successful write call can mean buffered data only. Handle backpressure, failed callbacks and bounded shutdown. Never assume process exit flushed the buffer.

## Test the actual views and failure paths

1. Use two tenants, separate reader and editor roles and a maintenance identity. Try foreign and nonexistent IDs, forged filters, swapped identities, pagination and direct exports. Inspect returned records for foreign metadata. Check that all expected own events, including failures, remain attributable.
2. Record a change while publication is delayed. Ask for history immediately. Verify that the caller can distinguish incomplete history from confirmed absence. Drain and check each event ID at the authorized view.
3. Fill the queue from one tenant while another performs a sensitive action. Check fairness, refusals, retry signals, read behavior and whether evidence of the refusals survives.
4. Drive concurrent writers and a flusher. Record offered actions, acknowledged changes, rejected attempts, latency and final state. Compare distinct committed effects with durable events and authorized views. Separately reconcile diagnostic decisions and response completions by operation. Count missing, duplicate, conflicting and pending observations per sink.
5. Stop draining diagnostics. Reconcile what the client saw before shutdown with durable state and each output after restart. Verify independent loss signals. Kill processes at commit and acknowledgement boundaries. Repeat after recovery under a different release.
6. Reject one tenant's archive writes while the sink accepts others. Verify unaffected tenants can drain. Use per-tenant batches and bounded retries. Retain rejected records in a restricted durable queue with reconciliation and an alert. Never mark them delivered. Where ordering matters, pause only the affected stream and expose the gap in its freshness signal.
7. Test beyond the buffer limit and kill the process while diagnostics remain buffered. Measure losses both before and after recovery. No in-process counter or shutdown hook survives a forced kill reliably. Reconcile mandatory decisions independently from committed changes. Use durable storage for both when required and an external observer for missing runs or sequence gaps.

A pending count of zero proves only that the observed queue was empty. Scope completeness to a consistent, reconciled snapshot. Consider concurrent commits, quarantined records, expiry and failed evidence insertion. Label the signal as pending or lag if end-to-end completeness cannot be established.
