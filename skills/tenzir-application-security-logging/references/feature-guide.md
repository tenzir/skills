# Choose events from the feature

Find the behavior you are adding. Read across the row to choose the recording point, extra fields and a test. Apply several rows when a workflow crosses boundaries. Use the app's vocabulary. These examples are starting points. Look for sensitive actions unique to the product.

## Requests and identity

| Behavior | Record where the fact becomes known | Add to the shared context | Test |
|---|---|---|---|
| HTTP or API | Middleware sees completion, early rejection or abort. The handler knows the business operation. | Method, route template, status, duration with units, socket peer, resolved client and trust policy. Omit query strings and raw paths. | Reject malformed input before routing. Verify the rejection survives without the payload. |
| Sign-in, MFA, federation, recovery | Verifier sees rejection or challenge. Session store confirms issuance or revocation. | Stage, issuer, method, safe target reference, verified subject when known, peer at each stage and non-secret flow reference. | Try an unknown account, invalid factor and session-write failure. None should claim a new session. |
| Authorization and tenant isolation | Guard knows the decision. Protected operation knows whether access occurred. | Effective identity, resource scope, tenant, policy revision, decision and bounded internal reason. | Deny access across tenants. Verify no data returned and no change committed. |
| Users, groups, roles, credentials | Administration service knows the initiator. Transaction confirms the change. | Affected member, group or role, privilege delta, scope, expiry and resulting revision. Exclude credential values. | Roll back a grant. Check effective permissions and absence of a committed-grant event. |
| Impersonation, emergency access or delegation | Approval and session services see grant, use, expiry and revocation. | Original and effective principals, approval reference, scope, time limit and safe session reference. | Revoke access during use and check the next decision. |

## Data and business effects

| Behavior | Record where the fact becomes known | Add to the shared context | Test |
|---|---|---|---|
| Sensitive reads, searches and downloads | Permission check and serving layer see decision and data released. | Resource or dataset, classification, result count, transferred bytes and partial or aborted result. | Interrupt a download. Check actual progress and avoid claiming full receipt. |
| Writes, imports, deletion and restore | Transaction or storage receipt confirms effect. | Scoped target, safe changed field names, revision, attempted and affected counts, failed items by safe reference. | Try missing target, no-op, partial batch and rollback. |
| Export, public sharing and consent | Approval, object creation, audience change and later access are separate facts. | Export ID, recipient or audience reference, expiry, volume and policy. Exclude signed links. | Revoke sharing and verify subsequent access is denied. |
| Payment, approval or reversal | Workflow service sees decision. Ledger or provider confirms settlement. | Transaction and approval references, initiating and approving parties, state transition and safe receipt. | Retry after timeout. Check for one effect and a separately linked reversal. |
| Secret access and key rotation | Secret store or key service sees access, denial and version change. | Key reference, version, purpose, workload and permitted scope. | Deny retrieval and scan all diagnostics for a synthetic secret. |

If a payment request is retried, record the new attempt and link it to the original transaction. Say that no new charge occurred only when the app or provider confirms this. A timeout alone leaves the effect unknown. Resending a log record is different and keeps the same event ID.

## Integrations and automated work

| Behavior | Record where the fact becomes known | Add to the shared context | Test |
|---|---|---|---|
| Email, webhook, notification | Sender sees submission. Verified callback or receipt may establish delivery, bounce or rejection. | Message reference, channel, approved destination reference, provider, attempt and callback verification. | Accept then bounce. Replay a callback. Never log content, tokens or signing secrets. |
| Queue, scheduled task, subprocess | Broker accepts, worker starts, destination confirms effect. | Job, attempt, parent operation, worker, safe task name, deadline, retry and duplicate suppression. | Lose an acknowledgement and redeliver. Verify one business effect. |
| Outbound API, DNS or TLS | Client or network sensor sees connection, redirects, timeout and response. | Approved destination, protocol, dependency, policy decision and bounded failure code. | Deny an unexpected redirect and verify credentials are absent from diagnostics. |
| Agent or tool invocation | Agent requests, policy approves, executor acts, destination confirms. | Delegation chain, tool and policy version, capability scope, approval, budget and result reference. | Deny an unapproved tool and confirm no side effect. Exclude raw prompts and tool arguments. |

## Operation and defense

| Behavior | Record where the fact becomes known | Add to the shared context | Test |
|---|---|---|---|
| Startup, readiness, shutdown, crash | App observes initialization and shutdown request. Supervisor observes exit. | Release, run, deployment, workload, trusted host if available, readiness and exit reason. | Restart one of two replicas. Attribute late events to the right run. |
| Internal or dependency error | Component knows the failing stage. Recovery logic knows retry or compensation. | Safe code, component, dependency, impact, retryability and known commit state. | Fail before and after commit. Keep uncertain effects explicit. |
| Configuration, deployment and feature flags | Control plane accepts change. Runtime confirms applied revision. | Administrator or deployer, scope, approved key names, old and new revision, rollback reference. | Reject a rollout and compare requested with active configuration. |
| Abuse controls, scans and remediation | Control observes an input or rule match. Executor confirms enforcement. | Rule version, threshold and window, scope, evidence references and action. | Trigger and suppress a rule. Verify block, alert delivery and remediation separately. |
| Logging pipeline and evidence access | Receiver, storage and independent health monitor observe failure and recovery. | Destination, filter revision, rejection counts, backlog age, privileged reader or configuration change. | Drop and duplicate equal numbers of records. Compare IDs and test the independent loss signal. |
