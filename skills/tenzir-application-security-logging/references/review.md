# Review the logging the app already has

Start with the same feature guide and practices used to build it. Trace relevant alternate routes, early returns, workers and provider callbacks. Scope feature reviews to the affected workflows. For a whole-app review extend coverage using the [security scenarios](security-scenarios.md) and [OWASP and MITRE ATT&CK® guidance](risk-review.md). Check app-specific risks beyond those examples.

Use one shared field contract per producer. For each important stage and outcome record the entry point, expected event, independent effect check, destination, join key, field gaps and evidence. Check actor, target, tenant, source and trust again where the action changes hands. Mark unavailable context separately from a missing observation. A received value can still be wrong or unsafe.

Distinguish observed at destination, implemented but unverified, missing, unavailable to producer and inapplicable. Cite code or sanitized samples. Independently check state, field quality, receipt and any alert. Compare [event IDs](../scripts/reconcile.py) at each hop. Equal totals can hide simultaneous duplication and loss. Prioritize issues by consequences and owning component. Leave untested behavior explicit.

For optional schema coverage, use `tenzir-ocsf` to screen classes and activities for the target version. See the [inspection tools](ocsf-contract.md#inspect-the-target-schema) for setup. Explain applicable profiles and nested requirements. Reuse the [worksheet](../scripts/worksheet.py) across stages with common fields. The field viewer takes dotted paths such as --expand actor.user. The compiled inspector takes object types such as --object user. Keep native observations when no class faithfully represents them.

## Check coverage by capability

Apply each row to every relevant entry point. Mark absent capabilities as inapplicable and unavailable evidence as unverified. Include environment and effective role in the event contract when known.

| Capability | Required coverage when present |
|---|---|
| Authentication | Sign-in success and failure, MFA challenge and outcome, logout, idle and absolute expiry, forced session revocation, token refresh success and failure. Check reuse of old credentials and sessions. |
| Accounts | Creation, lock and unlock, disable and enable, password reset, MFA enrollment and removal, API credential creation and revocation. Use a safe credential reference. |
| Administration | Role, group and permission grants and removals, impersonation start and end, policy and security configuration changes, audit settings and access to audit history. Preserve initiating and effective identities. Protect evidence of disabling logging. |
| Access | Sensitive allows, denials, cross-tenant requests, missing targets, policy errors and timeouts. Capture decision ID, policy revision and enforcement result separately. |
| Data | Read, preview, search, download, import, export, share, create, update and delete. Include item count and safe destination ID where applicable. Verify partial results and alternate routes. |
| External effects | Payments, messages and transfers. Link attempts, commits, rollbacks, delivery receipts and ambiguous or failed outcomes. Verify actual effects independently. |
| HTTP and APIs | Method, route template, status, duration with units, request ID and API operation. Measure at the server boundary. Distinguish early rejection, timeout and client disconnect. |
| Workers and agents | Queued, started, canceled, failed, retried, duplicate suppressed, completed. Capture tool and revision, delegator, executor, approval scope and expiry. Test changed targets, destinations, stale permissions and replay. |
| Audit health | Overflow, drops, rejection, missing outcomes, recovery, replay and duplicates. Detect these through an independent channel that survives failure of the primary sink. |

Never capture passwords, tokens, cookies, private keys, raw request bodies or sensitive tool and prompt content. Test forged headers, log injection, noisy traffic and failed storage. A local receipt proves only what that destination accepted. Report separately what survived restart and what was reconciled.

Run disruptive checks only in an authorized disposable fixture. Otherwise propose the test and mark it unverified. Exercise malformed input before routing and terminate a test process between commit and response. Check stderr and framework error pages for reflected secrets. Record a prepared response separately from server completion or client receipt. If the primary audit write fails, test an independent fallback channel and its own failure behavior. Correlate fallback records by explicit request and operation IDs under concurrency.
