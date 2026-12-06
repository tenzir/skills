# Instrumentation patterns

## Identify what can be observed

Inventory sensitive entry points, including alternate routes, bulk operations, workers and tools. For each, list the expected events, authoritative source, destination and behavior required during an audit outage. Derive expectations before inspecting logs. Use existing security hooks, storage and structured logging where they meet those requirements. Add an audit library only for a named gap.

| Observation | Place to record it | Important distinction |
|---|---|---|
| HTTP completion or abort | Server middleware covering early exits and exceptions | Record method, route template and response status if known. A response cannot establish a business outcome. |
| Authentication or session change | Session or credential service | Separate successful and failed sign-in, explicit logout, expiration and revocation. A login claim is unverified. |
| Resource access | Server permission check and protected operation | Cover reads, denials and missing resources as well as changes. Separate the policy decision from actual enforcement. |
| Privilege or data change | Transaction that applies the change | Identify initiator and affected subject separately. A rollback must leave no success record. |
| Delegated or asynchronous work | Approval service, worker, tool and destination as applicable | Distinguish proposal, approval, execution and delivery. Recheck authorization and bind approval to the exact action, resource and destination. |

## Specify each observation before coding

Use the [native field checklists](event-fields.md). For each sensitive action, write a compact contract next to the feature or in the existing event registry. Cover success, denial, missing target, partial completion and failure where applicable. Include a representative sanitized record.

| Contract item | Decide for this feature |
|---|---|
| Trigger and producer | Name the precise transition and the component that knows it happened. Identify alternate routes and early exits. |
| People and authority | Separate initiator, affected account, effective principal, tenant and executing service or agent. State which trusted source supplies each ID and when identity is unknown. |
| Target and scope | Choose resource type and scoped ID, changed privilege or safe field names, item count and destination where applicable. |
| Decision and outcome | Define allowed values and reason codes. Specify what establishes completion and which states are provisional. Include the policy revision and decision ID if available. |
| Field rules | List required, conditional and prohibited fields, safe alternatives, units, size limits and absence behavior. Never invent missing facts. |
| Correlation and delivery | Define source event ID, available request or workflow reference, optional trace context, destination, durability and behavior when recording fails. |
| Acceptance | Name the independent state or receipt that confirms an effect, and the check that proves a denial prevented it. |

Use a shared emitter with a schema version, stable event name, event ID, UTC occurrence time with explicit units, producing service, action, observed outcome and bounded reason code. Include verified actor, tenant, resource type and ID where available. Separate a claimed identity from an authenticated principal. Derive authority from trusted server context. Record the executing service or agent and delegation separately when known.

Reuse the event ID on redelivery. Give distinct observations their own IDs and link them using the narrowest reliable shared reference. Keep request, policy decision and trace IDs separate where applicable. Leave unknown facts unknown.

Allowlist fields before serialization. Exclude credentials, cookies, raw URLs, request bodies, prompts and sensitive field values. Minimize or pseudonymize identifiers. Escape and bound untrusted strings. Check framework exception logs, library change histories and exporter diagnostics too. Scope access and retention to the data collected.

A user may paste a password into the username field. Do not emit raw login claims, even truncated ones. Prefer an independently resolved account ID when disclosure is permitted. Otherwise omit the claim or use an explicitly labeled keyed pseudonym with documented scope and key management. Never treat it as an authenticated identity. When a mapping requires identity evidence that is missing, preserve the native event and explain the mapping gap. Test a synthetic secret in the username as well as in credential fields.

## Write the hooks alongside the feature

1. Define a typed event builder or validated field allowlist. Have the emitter attach time, event ID and schema version. Obtain service, release and environment from trusted configuration. Accept only named business fields. Never merge arbitrary request objects into the record.
2. Reuse the framework’s request-scoped logger or tracing integration. Attach verified identity after authentication. Capture active trace ID, span ID and flags at emission when available. For retries keep a stable workflow reference and distinguish attempts by request ID, span or attempt number. Keep audit delivery independent of trace sampling.
3. Add hooks at the boundaries below. Use framework signals where they actually cover the transition. Add explicit calls for missing paths. Correlate observations from different layers without counting them as additional business effects.
4. Connect the emitter to the deployment's configured sink. Use structured JSON Lines or an existing telemetry bridge. Implement the required failure behavior and document any unavailable destination. Avoid new dependencies unless they solve a concrete gap.
5. Ship focused tests beside the change. Exercise a success, denial and relevant failure. Inspect the emitted fields, check the actual effect and scan for secret canaries. For reviews or constrained environments, list the checks you could not run.

| Place in code | What to write there |
|---|---|
| HTTP middleware and parser error handler | Record method, route template, duration, status or abort. Cover failures before routing. A prepared response cannot prove receipt. |
| Credential verifier and session store | Record rejection at the failing stage. Record successful sign-in once authentication completes. Include a separate safe session reference when issued. Track challenge, verification and issuance distinctly. |
| Permission guard and protected read | Record the decision before the action, including denied early returns. Record what the read actually released, using safe resource IDs and counts. |
| Database transaction | For mandatory evidence insert the success event in the same transaction as the change. Record attempts and rollbacks separately. Cover bulk writes that bypass model hooks. |
| Queue, worker and destination | Record enqueue after acceptance, attempt at execution, retry or cancellation, then completion on confirmed effect. Recheck authority before execution. Preserve an unknown result after an ambiguous timeout. |
| Error handler and dependency client | Record the failing stage, component, safe code, dependency and known effect. Link the error to the business event. Avoid copying exception text, stack locals or credentials. |

### Choose the simplest way to link events

- One standalone result needs no extra grouping ID. An event ID identifies the record itself.
- For several logs from one sign-in request, reuse the server-generated request ID. If none exists and you need to link the logs, create one random ID once in middleware and bind it to the request logger.
- With tracing enabled, use the logging integration to capture the active trace ID for the chain of calls and the local span ID for the current step. Verify both appear in the output. Tracing is optional. Caller-controlled trace IDs can repeat. Never use them as proof of identity, authorization or uniqueness.
- For MFA across requests or a job retried under a new trace, reuse a non-secret flow or job reference. Add an operation ID only when no existing safe reference spans the workflow. Never use a cookie, token, challenge code or raw caller key for correlation.

See the [OpenTelemetry log data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) for optional trace fields.

### Example of building sign-in

On credential rejection emit a failure with the relying service, stage and safe reason. Include the targeted account ID only if independently resolved and permitted. Leave the caller unknown. On a pending MFA challenge emit a challenge event. After successful verification and session creation emit a completed sign-in with the subject ID, verified factor use and a random non-bearer session reference. If session creation fails, record that failure and verify no active session exists. Keep public errors uniform.

For delivery guarantees and outage testing see [failure checks](failure-checks.md).
