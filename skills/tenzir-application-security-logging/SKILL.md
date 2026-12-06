---
name: tenzir-application-security-logging
description: Use when writing an app or feature with secure structured logging, choosing which events and fields to capture, or reviewing an existing app’s logging. Includes optional OCSF mapping.
metadata:
  uses:
    skills:
      - name: tenzir-ocsf
        when: The task asks for OCSF mapping or schema coverage.
---

# Application Security Logging

Build logging alongside the feature or use the same guidance to review an existing app. A useful event tells you **what happened, when, who acted, where the action originated and what took effect**.

## Choose the events

Start with the feature you’re working on. The entry page is enough for routine changes. Follow a link for specific fields or tests.

| If the app handles… | Consider logging… |
|---|---|
| [Requests and identity](references/feature-guide.md#requests-and-identity) | API outcomes, sign-in and session changes, access decisions, role grants and revocations |
| [Data and business actions](references/feature-guide.md#data-and-business-effects) | Sensitive reads, exports, changes, approvals, payments and reversals |
| [Integrations and workers](references/feature-guide.md#integrations-and-automated-work) | Email submission, webhook calls, job attempts, tool execution and confirmed results |
| [Service operation and security controls](references/feature-guide.md#operation-and-defense) | Startup, errors, configuration changes, blocks, alerts and logging failures |

Use the [security scenarios](references/security-scenarios.md) for example tests and evidence. Add product-specific actions that could expose data, change permissions, spend money or interrupt service.

## Write the logs alongside the feature

1. Use the app’s structured logger. Bind service, release, environment and running instance once. Give each event a name, ID, contract version and UTC time.
2. At each step identify the verified actor, affected account or resource, tenant and trustworthy source where applicable. Separate a claimed identity from a verified one. Ignore untrusted forwarding headers.
3. Record the decision, outcome and safe reason where the code knows them. Distinguish approval, commit and receipt. If an effect is unknown, say so. On rejection, [identify the failed rule and safely reference the requested target](references/event-fields.md#rejected-requests).
4. Reuse a server-generated request ID or a safe workflow reference. If already using tracing such as OpenTelemetry, attach the active trace and local span. A standalone event needs no extra grouping ID.
5. Allowlist fields. Exclude credentials, signed links, raw user content and exception text. Protect other tenants’ details. Handle unexpected errors safely and keep essential events independent of debug settings and sampling.
6. Test success, refusal and failure. Compare logged claims with actual state or receipts. Inspect emitted records for missing fields, contradictions and secrets. Use authorized disposable fixtures for disruptive tests.

For a role grant, record the administrator, affected user, role, tenant and policy decision. Report the grant as effective only when commit is confirmed. If durable evidence is required, write it in the same transaction. A confirmed rollback means this attempt added no assignment. If confirmation is lost, record an unknown effect. Test the resulting permissions. See the [worked grant](references/workflows.md#role-change) for pseudocode.

## When you need more detail

- Choosing fields or untangling roles — [event glossary](references/naming.md) or [sign-in and error fields](references/event-fields.md).
- Adding hooks or linking requests — [implementation patterns](references/implementation.md).
- Configuring service metadata or interpreting a forwarded address — [shared context](references/context.md) or [network attribution](references/network.md).
- Changing a transaction, retry or logging destination — [durability and failure tests](references/failure-checks.md).
- Exposing audit history or sharing capacity — [tenant visibility and load](references/tenant-logging.md).

## Review or advise

For advice, propose events and recording points. For a [read-only review](references/review.md), apply the same practices to existing workflows. Cite evidence, distinguish code from observed logs and propose a fix and test for each gap. Leave the app unchanged.

## Optional mapping

Use native structured logs by default. For OCSF mapping or schema coverage, use `tenzir-ocsf` for the target version and the [mapping guide](references/ocsf-contract.md) to check what the app can supply.
