# What to capture when writing an application feature

These terms describe application behavior. They are questions for choosing useful fields. They do not prescribe JSON keys or imply that OCSF has one field per term.

| Term | What to ask when writing the feature | What to pay attention to |
|---|---|---|
| Action | What was the app trying to do? | Name the business action, such as granting a role or exporting a report. |
| Stage | Which step did this component see? | Separate authorization, execution, commit and confirmation. |
| Trigger | What started this step? | A request, timer, message, callback or retry. |
| Actor | Who or what performed it? | Distinguish a verified user, a service acting for them and an unknown caller. |
| Subject | Whose identity or permissions were involved? | An account named in a failed login doesn’t identify who tried to sign in. |
| Target | What would be created, accessed, changed or removed? | Use a safe resource ID and scope. The subject and target can coincide. |
| Tenant | Under which workspace’s authority did the action run? | Verify authority and resource ownership separately. Protect other tenants’ details. |
| Source | Where did this step originate? | State how you know. A worker and the request that queued it can have different origins. |
| Destination | Where was data or work supposed to go? | Distinguish requested, approved and confirmed destinations using safe references. |
| Decision | What did the permission or policy check decide? | Allow, deny, challenge or check failed. Include the policy revision when relevant. |
| Outcome | How did this step end? | Success, failure, timeout, partial completion or still pending. |
| Effect and evidence | What actually changed or was released? How do we know? | Tie the change to a commit or receipt. If confirmation is missing, the effect may be unknown. |
| Reason | Why did this happen? | Use a stable, safe code. Exclude raw inputs, secrets and exception text. |
| Operation and attempt | Which steps belong together? Which were retries? | Reuse a safe workflow reference across retries. Distinguish attempts with a request ID, span or attempt number. |

For example, Alice was allowed to grant Bob the billing-reader role. A confirmed rollback establishes that this attempt added no assignment. If the commit acknowledgement was lost, record the effect as unknown and reconcile against evidence tied to this operation before retrying.

Let the logger attach occurrence time, service, release, instance, native contract version and event ID. Let middleware or the worker runtime supply trusted context. The feature supplies the action, target, decision and effect. Omit inapplicable details. See [shared context](context.md) and [worked examples](workflows.md).

For proxies, forwarded headers, source and destination endpoints, or observation points, consult [network attribution](network.md). For full class requirements use the [OCSF mapping guide](ocsf-contract.md).
