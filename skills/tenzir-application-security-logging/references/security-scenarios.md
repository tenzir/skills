# Security scenarios by feature

[Identity and access](#identity-and-access) · [Requests and data](#requests-and-data) · [Integrations and workers](#integrations-and-workers) · [Operations and controls](#operations-and-controls) · [Agent behavior](#agent-behavior)

Pick the scenarios that match the app. Use the [risk guide](risk-review.md) for the OWASP identifiers and MITRE ATT&CK® hypotheses. The skill authors selected the [technique associations](../mitre/attack.md#scenario-associations). When mapping is requested, check the suggested class IDs in `tenzir-ocsf` for the target version. A scenario can involve several distinct events.

## Identity and access

### Sign-in across accounts and success after failures

- **Evidence** — Verifier — safe account reference when available, peer, client, challenge stage, result, timestamp
- **Test** — Simulate repeated attempts against one and many fixture accounts. Compare peer diversity and subsequent session issuance. Never compare or store passwords.
- **Limit** — Patterns alone cannot distinguish reused credentials from guesses.
- **Risk references** — A07 API2 · [ATT&CK hypotheses](../mitre/attack.md#sign-in-across-accounts-and-success-after-failures)
- **Possible OCSF classes** — 3002

### MFA prompt bursts and recovery

- **Evidence** — Verifier — trigger, factor type, prompt reference, sent, rejected, timed out, approved, recovery method changed, account, initiating session
- **Test** — Correlate repeated prompts with approval and issuance. Verify factor removal and recovery independently.
- **Limit** — Require unexpected requests or unauthorized factor modification.
- **Risk references** — A07 API2 · [ATT&CK hypotheses](../mitre/attack.md#mfa-prompt-bursts-and-recovery)
- **Possible OCSF classes** — 3002, 3007

### Federation trust and identity linking

- **Evidence** — Identity administrator — issuer, client, linked account, trust or signing-key revision, redirect URI change, safe before and after IDs
- **Test** — Compare effective trust and account bindings after change or rollback.
- **Limit** — Applies to unauthorized trust modifications within domain or tenant scope.
- **Risk references** — A01 A07 API2 · [ATT&CK hypotheses](../mitre/attack.md#federation-trust-and-identity-linking)
- **Possible OCSF classes** — 3002, 3007, 3004

### Token and cookie validation

- **Evidence** — Verifier — trusted issuer and audience references, safe session reference, validation stage, expiry, signature, audience, replay or refresh reuse result
- **Test** — Reject invalid and reused fixtures. Correlate authenticated use across peers. Mark unverified claims explicitly.
- **Limit** — Use of stolen material requires corroboration. Invalid tokens alone do not show theft.
- **Risk references** — A07 API2 · [ATT&CK hypotheses](../mitre/attack.md#token-and-cookie-validation)
- **Possible OCSF classes** — 3002, 4002

### OAuth consent and service credentials

- **Evidence** — Authorization server — consenting principal, application, audience, scope delta, grant type, expiry, credential reference, issue, rotation, use, revoke
- **Test** — Compare granted scopes and test revoked credentials on both existing and new sessions.
- **Limit** — Only added cloud credentials fit this sub-technique.
- **Risk references** — A01 API2 ASI03 · [ATT&CK hypotheses](../mitre/attack.md#oauth-consent-and-service-credentials)
- **Possible OCSF classes** — 3007, 3008, 6003

### Emergency or shared account and elevated sessions

- **Evidence** — Admin boundary — principal, effective role, reason or ticket reference, start, each action, scope, end
- **Test** — Reconcile privileged actions with approval and expiry. A shared account may not identify the human.
- **Limit** — Establish misuse independently.
- **Risk references** — A01 API5 · [ATT&CK hypotheses](../mitre/attack.md#emergency-or-shared-account-and-elevated-sessions)
- **Possible OCSF classes** — 3002, 3003

### Account, policy and group administration

- **Evidence** — Identity store — initiator, affected account, group, changed role, scope, effective grants, disable or delete result
- **Test** — Check inherited grants, invitation acceptance and access after removal.
- **Limit** — Confirm unauthorized manipulation or creation.
- **Risk references** — A01 API5 · [ATT&CK hypotheses](../mitre/attack.md#account-policy-and-group-administration)
- **Possible OCSF classes** — 3007, 3006, 3008

### Object, property and function access

- **Evidence** — Enforcement point — object, safe field names, function, tenant, policy revision, decision, enforcement, returned count
- **Test** — Try forbidden properties in bulk updates. Inspect response fields and stored state across routes.
- **Limit** — Routine denials are not attack classifications.
- **Risk references** — A01 API1 API3 API5
- **Possible OCSF classes** — 6001, 6003

### Role and membership changes

- **Evidence** — Administrator, affected member, group or role, tenant, privilege delta and effective scope
- **Test** — Deny cross-tenant change, roll back a write, then grant and revoke. Verify resulting permission.
- **Limit** — Map only the observed activity. Keep unmatched stages native.
- **Risk references** — OWASP API5 · [ATT&CK hypotheses](../mitre/attack.md#role-and-membership-changes)
- **Possible OCSF classes** — 3006, 3007, 3008, 3003

## Requests and data

### Input and output validation and deserialization

- **Evidence** — Parser or serializer — boundary, schema revision, rule ID, safe field path, category, reject or sanitize result
- **Test** — Test malformed encodings and excess response fields. Inspect stderr and ensure forbidden output was withheld.
- **Limit** — A validation failure alone does not establish exploitation of a public-facing application.
- **Risk references** — A05 A08 API3 API10 LLM05 · [ATT&CK hypotheses](../mitre/attack.md#input-and-output-validation-and-deserialization)
- **Possible OCSF classes** — 4002, 6003, 6008

### Rate limits, quotas and workflow bypass

- **Evidence** — Limiter or workflow — scope, counter, threshold, window, requested transition, actual state, bypass or override, cost units
- **Test** — Exercise concurrent retries, skipped steps and expensive calls. Check effect counts and limit enforcement.
- **Limit** — Separate ordinary exhaustion from deliberate abuse.
- **Risk references** — A06 API4 API6 LLM10
- **Possible OCSF classes** — 4002, 6003

### Sensitive search, bulk export and public sharing

- **Evidence** — Data service — source classification, resource or batch reference, result count, bytes, destination visibility, expiry and receipt
- **Test** — Compare preview, link, export and worker paths. Test public visibility after revocation.
- **Limit** — Match repository collection or unauthorized cloud-storage transfer to the actual source and sink.
- **Risk references** — A01 API1 LLM02 · [ATT&CK hypotheses](../mitre/attack.md#sensitive-search-bulk-export-and-public-sharing)
- **Possible OCSF classes** — 6001, 6006

### File upload, quarantine and release

- **Evidence** — Upload service and scanner — object ID, size, type mismatch, scan policy, verdict, quarantine, release, override and actor
- **Test** — Check retrieval before scan, after rejection and after authorized release.
- **Limit** — Exclude contents and unsafe filenames.
- **Risk references** — A05 A08
- **Possible OCSF classes** — 6006, 6007, 7002

### Secret retrieval and cryptographic operations

- **Evidence** — Secret store or KMS — key alias and version, purpose, caller, read, decrypt, sign, rotate, disable or destroy, outcome
- **Test** — Test denied decrypt and old-version use after rotation. Never emit key material or plaintext.
- **Limit** — Key use alone does not identify compromise.
- **Risk references** — A04
- **Possible OCSF classes** — 6003, 6005

### Consent and privacy changes

- **Evidence** — Consent service — subject reference, purpose, policy revision, scope, grant, withdrawal and effective time
- **Test** — Check downstream access after withdrawal and record exceptions safely.
- **Limit** — Collect the minimum evidence appropriate to the purpose.
- **Risk references** — A01
- **Possible OCSF classes** — 6001, 6003

### Backup, restore and destructive operations

- **Evidence** — Storage control plane — actor, dataset, snapshot reference, retention delta, purge count, restore result
- **Test** — Verify actual recovery points and deletion scope after failures.
- **Limit** — Distinguish authorized retention from deliberate recovery inhibition or destruction.
- **Risk references** — A01 A06 · [ATT&CK hypotheses](../mitre/attack.md#backup-restore-and-destructive-operations)
- **Possible OCSF classes** — 6005, 6006, 6003

### Payments and business approvals

- **Evidence** — Initiator, approver, transaction reference, state transition, rule and reversal
- **Test** — Skip approval, submit twice, reverse and reconcile with ledger. Keep business outcome native.
- **Limit** — Map only the observed activity. Keep unmatched stages native.
- **Risk references** — OWASP API6
- **Possible OCSF classes** — 6003, 6001

## Integrations and workers

### Outbound requests, redirects and TLS failures

- **Evidence** — Egress client — destination reference, resolved address class, redirect hop, allowlist decision, TLS failure category, bytes and result
- **Test** — Check denied internal redirect and untrusted certificate against destination receipts.
- **Limit** — Never log signed URLs, query secrets or authorization headers.
- **Risk references** — A04 API7 API10
- **Possible OCSF classes** — 4002, 4001, 4003, 6008

### Webhook registration and delivery

- **Evidence** — Integration service — creator, endpoint reference, destination change, subscription scope, delivery ID, signature verification, replay and receipt
- **Test** — Substitute a destination and replay a request. Verify exact recipient and count.
- **Limit** — Require evidence of unauthorized outbound transfer via webhook.
- **Risk references** — A01 A08 API10 · [ATT&CK hypotheses](../mitre/attack.md#webhook-registration-and-delivery)
- **Possible OCSF classes** — 6001, 4002

### Transactional email

- **Evidence** — Sender service, permitted from or to, direction, message reference, stage and provider response. Exclude body and credential links.
- **Test** — Reject submission, accept then bounce, replay callback. Never infer receipt from acceptance.
- **Limit** — Map only the observed activity. Keep unmatched stages native.
- **Risk references** — OWASP Logging / third-party failures
- **Possible OCSF classes** — 4009, 6008

### Scheduled and asynchronous work

- **Evidence** — Initiator, worker, tenant, job and attempt IDs, schedule, receipt and effect
- **Test** — Retry after acknowledgement loss and verify one effect. Reserve 1006 for a scheduled job.
- **Limit** — Map only the observed activity. Keep unmatched stages native.
- **Risk references** — OWASP API4 / API6
- **Possible OCSF classes** — 1006, 6003, 6008

## Operations and controls

### Deployment, dependencies and integrity

- **Evidence** — Build and deployment service — artifact digest, trusted publisher, provenance check, revision, plugin or model install, rollback
- **Test** — Compare approved digest with running artifact. Verify unsigned or altered fixture rejection.
- **Limit** — Requires software supply chain compromise evidence.
- **Risk references** — A03 A08 LLM03 ASI04 · [ATT&CK hypotheses](../mitre/attack.md#deployment-dependencies-and-integrity)
- **Possible OCSF classes** — 6002, 5020

### Inventory and exposure drift

- **Evidence** — Gateway and deployment registry — service revision, route, environment, debug exposure, authentication mode and change actor
- **Test** — Compare live routes and deprecated endpoints with the approved inventory.
- **Limit** — Unexpected exposure may be accidental.
- **Risk references** — A02 API8 API9
- **Possible OCSF classes** — 5023, 2007

### Service lifecycle and control failures

- **Evidence** — Service supervisor — component, start, stop, restart, policy unavailable, fallback mode, fail-open or fail-closed, degraded interval
- **Test** — Stop a dependency. Verify whether data was released while the control was unavailable.
- **Limit** — A timeout alone cannot prove rollback.
- **Risk references** — A10 API10 ASI08
- **Possible OCSF classes** — 6002, 6008

### Audit pipeline and detector tampering

- **Evidence** — Independent control plane — actor, filter, destination, retention, alert or rule change, stream pause, clear, restart, first and last IDs, heartbeat gaps
- **Test** — Disable a fixture sink. Verify an independent alert, delivery latency and reconciliation after recovery.
- **Limit** — Cloud-log sub-technique applies only to deliberate cloud logging interference.
- **Risk references** — A09 · [ATT&CK hypotheses](../mitre/attack.md#audit-pipeline-and-detector-tampering)
- **Possible OCSF classes** — 1008, 6003, 6008

### Audit access and time integrity

- **Evidence** — Audit store and monitor — read, export, purge, access denied, clock offset, integrity failure and missing intervals
- **Test** — Inject clock skew and unauthorized log access. Confirm independent receipt of the alert.
- **Limit** — Gaps alone cannot establish tampering.
- **Risk references** — A09
- **Possible OCSF classes** — 6001, 1008

### Application errors

- **Evidence** — Component and release, operation, safe code, dependency, retry and actual effect
- **Test** — Fail before commit and after commit. Check effect independently and scan diagnostics for secrets.
- **Limit** — Map only the observed activity. Keep unmatched stages native.
- **Risk references** — OWASP Logging / application errors
- **Possible OCSF classes** — 6008

## Agent behavior

### Agent input provenance and memory changes

- **Evidence** — Agent runtime — source trust, retrieval scope, memory write or delete, model and instruction revision, validation verdict
- **Test** — Check whether untrusted content changed durable memory or crossed tenant boundaries.
- **Limit** — Keep raw prompts, vectors and private documents out of routine logs.
- **Risk references** — LLM01 LLM04 LLM08 ASI01 ASI06
- **Possible OCSF classes** — 6001, 6005

### Tool execution, delegation and approval

- **Evidence** — Tool server — principal, agent, tool revision, delegated scope, approved target, argument-match result, actual effect
- **Test** — Test altered arguments, expired authority and unauthorized code execution. Inspect actual tool receipts.
- **Limit** — A model proposal does not establish execution.
- **Risk references** — LLM05 LLM06 ASI02 ASI03 ASI05 ASI09
- **Possible OCSF classes** — 6003, 1007, 1009

### Agent handoff, containment and runaway work

- **Evidence** — Orchestrator — sender, recipient, verified channel, scope reduction, budget, loop detection, isolation, kill switch and downstream cancellation
- **Test** — Check child agents stop after revocation and cannot expand authority.
- **Limit** — Use independent downstream evidence for containment.
- **Risk references** — LLM10 ASI07 ASI08 ASI10
- **Possible OCSF classes** — 6003, 7003

### Sensitive output and factual verification

- **Evidence** — Output gate — disclosure rule, source references, verification performed, verdict, redaction or release, human override
- **Test** — Test a secret canary and a fabricated citation. Check released output separately.
- **Limit** — A missing verifier cannot establish truth or safety.
- **Risk references** — LLM02 LLM07 LLM09 ASI09
- **Possible OCSF classes** — 6001, 2006
