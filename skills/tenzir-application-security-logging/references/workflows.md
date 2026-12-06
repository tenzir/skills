# Worked review and build patterns

Use these as patterns. Names and delivery policies are illustrative. Keep one shared context contract per producer and list exceptions by case. Work within the changed feature unless a whole-app review is requested.

## Role change

Question — Can an investigator tell an administrator's denied request from a privilege actually granted?

| Stage | Evidence | Independent check |
|---|---|---|
| Permission evaluation | Verified admin, target user, tenant, role, scope, source, request and operation IDs, policy revision, allow or deny and bounded reason | Cross-tenant denial leaves effective privileges unchanged |
| Commit | Affected subject, role delta, operation ID, resulting revision and distinct event ID in transactional outbox | Read state separately. Rollback leaves neither changed privileges nor a committed-success event |
| Publication | Same event ID on resend, destination and receipt or pending state | Interrupt after commit. Restart publisher and reconcile one distinct change |

A denied decision needs a path that survives rollback. Decide upfront whether durable evidence is mandatory. If it is, abort the change when the local evidence write fails. A downstream outage leaves the committed event pending. Make the outage policy explicit with the owner. Distinguish change to a role definition from assignment to a user, group or session.

### How to instrument the grant

This pseudocode assumes a database transaction and a durable audit outbox. The event builder supplies occurrence time, event ID and trusted service metadata. Context includes the operation ID, verified administrator, tenant and source. The target and role references are validated internal IDs.

```text
decision = check_grant_permission(context, target, role)
record_decision(context, target, role, decision)
if decision != ALLOW:
    return forbidden

try:
    with transaction() as tx:
        change = tx.assign_role_if_authorized(context, target, role)
        tx.outbox.add(event("role.assignment", context,
                            target=target.id, role=role.id,
                            outcome=change.result, revision=change.revision))
except ConfirmedRollback:
    record_failure(context, target, role, reason="rolled_back")
    raise
except CommitOutcomeUnknown:
    record_uncertainty(context, target, role, reason="commit_unconfirmed")
    raise
```

The transaction rechecks authorization against current state and distinguishes a grant, refusal and unchanged assignment. Only committed outbox rows are published. A mandatory outbox write failure aborts the transaction. Separately retain refusals and failures. If commit acknowledgement is lost, reconcile by operation ID before retrying. Give each distinct record its own ID and preserve it on resend.

A published grant might look like this. The names are illustrative. This additive grant leaves existing assignments in place. For replacement include the previous and resulting authorized scope.

```json
{"resource":{"service":"access","release":"1.4.2","environment":"production","instance_id":"run-67"},"level":"info","reason":"assignment_added","change":"add","policy_revision":7,"contract_version":1,"event":"role.assignment","event_id":"evt-82","time":"2026-10-01T14:30:00Z","operation_id":"op-41","actor_id":"admin-8","tenant_id":"tenant-2","target_user_id":"user-9","role_id":"billing-reader","network.peer.address":"192.0.2.6","app.observer_role":"server","outcome":"granted","revision":18}
```

## Bulk export and notification

Question — Did a particular job release sensitive data outside its authorized scope?

An HTTP 202 indicates that the export request was accepted for processing. Record completion separately when the worker can confirm that the export is ready.

Track approval, queue acceptance, worker attempt, actual object creation, download authorization, bytes transferred and provider submission separately. Preserve initiator, worker and their respective sources, tenant, classification, resource reference, approved destination reference, item count and safe receipt. Recheck authorization at release if policy requires it. Join stages using job and operation IDs. Each worker attempt has its own ID. Keep signed URLs and content out of diagnostics, retries and dead-letter logs.

Test a denied export, partial output, duplicate worker delivery, provider timeout after acceptance and later bounce. Reconcile storage and provider receipts independently. Timeout can leave the effect unknown. A submitted email proves neither delivery nor download. Absence of a download event alone cannot prove the data was unread.

## Deployment and failure

Question — Which release and worker failed, and was the service ready?

Separate start attempt, ready, startup failure, shutdown request and confirmed exit. Bind release, deployment, run, host or workload and trusted provenance. A supervisor can confirm exit even if the worker cannot flush. Record safe failure code, component and affected operations. Keep expected restarts separate from crash diagnoses. Test concurrent releases, graceful termination and abrupt death only on isolated disposable processes under your control.

## Minimal evidence row

| Workflow / stage / outcome | Producer and sink | Expected | Observed | Effect evidence | Field quality and next test |
|---|---|---|---|---|---|
| Export / release / denied | Permission service to audit store | One denial linked to operation | Unknown, source review only | Guard visible, state untested | Peer unverified. Exercise denied fixture and verify no object was published. |

For a native field table include path, meaning, requirement and condition, producer, lifetime, trust, privacy, destination, join key, status, quality and sanitized evidence reference. Mark shared fields once and link each case to the shared contract. Never copy real secrets into review artifacts.
