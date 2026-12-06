# Design the source event from the destination contract

[Class examples](#example-targets-in-ocsf-1100) · [Inspection tools](#inspect-the-target-schema) · [Glossary mappings](#application-glossary-mappings) · [Endpoint roles](#endpoint-roles-by-class)

Start with the consumer's compiled schema, version, extensions, accepted classes and profiles. Lock its digest in CI. Inspect each class and the optional objects you plan to populate. The bundled standard-library script lists fields, enums and constraints and follows required object and alternative branches. Follow optional branches with --object. It is an inventory aid. Use the official validator for conformance.

    python scripts/inspect_ocsf.py compiled.json authentication --version 1.10.0 --object session --object actor

## Make a contract for each class, activity and outcome

For each target path document the source field, owner, trust boundary, units, condition, privacy rule, absence behavior and test. Separate schema-required, alternative, profile-required, application-required and optional fields. Apply nested requirements to each object and array member. Honor at_least_one and just_one. Check enum siblings, cardinality, type ranges, deprecations and extensions. Budget for collection limits. Record legitimate omissions with counts. Do not fill missing facts with defaults, empty objects, fictitious identities or false booleans.

## Assign ownership

- Deployment configuration owns product name or UID, vendor, product release and source service. Preserve original producer identity across relays. Keep environment, native contract version, mapping revision and reporter distinct. Only set log_name for a known log destination or stream. Use target fields only when the schema definition matches.
- A versioned registry owns allowed source event names, class, category, activity, severity rules and eligible profiles. Derive type_uid as class_uid times 100 plus activity_id. The mapper sets metadata.version to the OCSF version and activates only applicable profiles backed by evidence. Severity is independent of business success. Use supported Unknown or Other values only as defined, supplying the sibling for Other.
- The trusted emitter supplies event time with units, source event ID and applicable request, workflow and verified tenant references. Preserve occurrence time across retries. Keep ingest time distinct. Convert to the consumer's timestamp units. Keep the native event ID in metadata.original_event_uid and the operation ID in metadata.correlation_uid when appropriate. Give each mapped observation a distinct deterministic metadata.uid scoped by producer, source ID and observation discriminator. Keep it stable on redelivery.
- Authentication, policy and transaction boundaries own subject, initiating actor, effective identity, tenant, authorization decision and observed outcome. Use trusted proxy configuration for peer addresses. Keep caller-supplied context separate. Never merge arbitrary client objects into reserved fields, profiles or unmapped. Allowlist safe residual fields.
- Restrict writes to registry, deployment metadata and audit storage. Audit configuration changes. Test spoofed headers, nested metadata, identity overrides and attempted cross-tenant writes. Freeze captured facts on publication. Make corrections traceable.

## Example targets in OCSF 1.10.0

Every class below needs category_uid, class_uid, activity_id, type_uid, severity_id, time and metadata. Metadata requires version and product. Product requires name or uid. Recheck these rules when changing schema versions or profiles.

| Class | Additional structural requirements | Application quality gates when applicable |
|---|---|---|
| Application Lifecycle 6002 | Use application with name or uid. Legacy app is deprecated. | Separate start, readiness, shutdown request and confirmed exit. Check host identity and process run. |
| Application Error 6008 | General Error 1 or Translation Error 2 when supported by evidence | Capture component, release, safe failure code, operation and known impact. A denial alone does not establish an internal failure. |
| Email Activity 4009 | direction_id and email with from or to | Send 1 requires evidence of sending. Preserve exact handoff stage. Keep queue and bounce facts distinct. Exclude bodies and usable links. |
| Role Management 3008 | iam_role with name or uid | Changing role privileges differs from assigning a role to a user (3007/16), a group (3006/12) or a session (3003). Verify effective scope. |
| Authentication 3002 | user with account, name or uid, plus service or dst_endpoint | Require observed status, safe reason, resolved subject, relying service, protocol and actual MFA use when known. Record a random non-bearer session reference on issuance and termination. Distinguish user.has_mfa enrollment from is_mfa use. Preserve unknown-user failures natively when there is no safe subject. |
| HTTP Activity 4002 | http_request or http_response. A response needs code. | Require method, sanitized route, observed status and request ID. Measure duration at a defined boundary. A response prepared before a crash is not a completed response. |
| API Activity 6003 | actor, api with operation, src_endpoint | Capture verified principal, actual peer, operation, targets and result. Do not infer end-user IP from the last hop. |
| User Management 3007 | affected user | Separate administrator and subject. Capture the role, privilege, policy, factor or safe credential reference appropriate to the activity. |
| Group Management 3006 | group | Record affected members for membership changes, initiator and result. |
| Web Resources Activity 6001 | web_resources with name or uid per resource | Require nonempty targets, sensitive action, decision and outcome. Include destination, count and receipt where relevant. Apply security_control and ai_operation only with supporting evidence. |

## Enforce two independent gates

Validate output using the official OCSF Toolkit with the pinned schema. Separately compare mapped facts with trusted source evidence and deployment configuration for each applicable case. Verify type_uid arithmetic, subject versus actor, stable identity on replay, distinct identities for fan-out, known versus unknown MFA, and authorization versus commit. Include negative fixtures that are structurally valid but semantically false. Fail CI on missing expected context or mismatched locks. In production preserve safe native evidence, quarantine invalid mappings, alert on drift and count missing fields by applicable cases. Protect critical business operations according to the app's explicit audit outage policy.

## Trace correlation

Capture active trace ID, span ID and trace flags at the point of observation. Preserve them through stdout, queues and replay. Set the OTLP LogRecord context fields explicitly in a relay. Never substitute the relay span or an inbound parent ID for the span that made the observation. Validate inbound W3C Trace Context and define a trust boundary. Never use trace IDs as identity, authorization or deduplication keys. Exclude secrets from baggage and restrict outbound propagation.

Reuse a stable business reference across retries and asynchronous boundaries. When tracing is enabled, create distinct spans for attempts and link new worker traces to producing spans where appropriate. Keep mandatory audit events independent of trace sampling. Test sampled, unsampled, missing and forged context at the receiver.

In OCSF 1.10.0 the trace profile applies to HTTP and API Activity. Set trace.uid when known. Only include trace.span with its uid, start_time and end_time from a completed span. Preserve parent_uid when available. Keep safe IDs in native context or unmapped when timing or profile support is missing. Keep metadata.correlation_uid available for the business operation.

## Inspect the target schema

Use `tenzir-ocsf` to select the consumer's OCSF version and inspect class activities, attributes, profiles and nested constraints. If that skill is unavailable, use the consumer's compiled schema. If neither is available, record the native evidence and leave the mapping unverified.

For a whole-app review, start with the producers below. These class IDs are suggestions for 1.10.0. Check other classes and extensions in the target version when the app has specialized capabilities.

| Producer | Candidate classes |
|---|---|
| App or owning service when the capability exists | 3002, 3003, 3004, 3006, 3007, 3008, 4002, 4009, 6001, 6002, 6003, 6005, 6006, 6007, 6008 |
| App when directly observed. Otherwise runtime or platform | 1001, 1006, 1007, 1008, 1009, 4001, 4003 |
| Scanner, detector or remediation executor with independent evidence | 2002, 2003, 2004, 2005, 2006, 2007, 2008, 7001, 7002, 7003, 7004 |
| Inventory, configuration or evidence service | 5001, 5003, 5004, 5019, 5020, 5021, 5023, 5040 |
| Relevant device, protocol implementation or sensor | 1002, 1003, 1004, 1005, 1010, 1011, 1012, 4004, 4005, 4006, 4007, 4008, 4013, 4014, 4015, 8001, 8002 |

The optional field viewer and worksheet use Python 3 with PyYAML and read resolved YAML from the neighboring `tenzir-ocsf` skill. Set `TENZIR_OCSF_DIR` to its root if installed elsewhere. Set `OCSF_VERSION` to the target version, such as `1.10.0` (the default). The tests and examples target 1.10.0. Expand the selected paths and check the consumer's overrides. These tools do not validate emitted events or apply extension patches.

    python scripts/coverage.py 6002 --profile host --expand application --expand device
    python scripts/coverage.py 4009 --expand email
    python scripts/coverage.py 6003 --expand api --expand actor.user --expand src_endpoint
    python scripts/test_inventory.py

Candidate classes in the [security scenarios](security-scenarios.md) describe possible separate observations. Select by actual action and supported fields. A queued task alone proves neither an outbound send nor a scheduled job. A control denial alone proves neither a finding nor remediation. Keep denied, failed, rolled back and committed outcomes distinct. Native events can retain useful evidence even when there is no class match.

Cross-check coverage with [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), [Logging Vocabulary](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html) and [API Security](https://owasp.org/API-Security/editions/2023/en/0x11-t10/). Use [MITRE ATT&CK® account manipulation](https://attack.mitre.org/techniques/T1098/) and [exfiltration over web services](https://attack.mitre.org/techniques/T1567/) as investigation hypotheses. An ordinary grant or export alone proves neither abuse nor detection. Associations and priorities are analyst judgments.

## Application glossary mappings

The paths below are actual OCSF 1.10.0 attributes for the indicated classes. These examples illustrate why the [application terms](naming.md) need context.

| Class | Path | Meaning in this class |
|---|---|---|
| 3002 Authentication | `user` | Subject being authenticated. Its presence does not establish success. |
| 3002 Authentication | `actor` | Initiator when known. Do not copy an unverified claim here. |
| 3002 Authentication | `service` | Service or gateway being authenticated to. |
| 6003 API Activity | `api.operation` | API operation invoked. |
| 6003 API Activity | `resources` | Resources affected by the activity. Distinguish an attempted target from a confirmed change. |
| 6003 API Activity | `src_endpoint` | Source endpoint of the activity. An actor name or scheduler label alone does not establish an endpoint. |
| 6003 API Activity | `dst_endpoint` | Network destination. A document or mailbox is a different kind of target. |
| 4009 Email Activity | `email.to` | Addresses in the message’s RFC 5322 To header, when permitted. |
| 4009 Email Activity | `to` | Transmission-envelope recipients, which can differ from the To header. Provider acceptance alone cannot prove delivery. |

## Identity constraints

OCSF alternatives mean **at least one** wherever the schema says at_least_one. Multiple consistent identifiers are allowed. A username is unnecessary when a safe ID exists. Apply these rules recursively.

- A user needs uid, name or account. A nested account needs uid or name. Prefer a verified, scoped internal ID. An unverified free-form login claim is unsafe.
- An actor can contain user, application, process, iam_role or session. Legacy invoked_by, app_name and app_uid branches are deprecated. A user actor must meet the user rule above. An application or IAM role needs uid or name. A process needs pid, uid or cpid. For a session use a non-bearer correlation ID. An empty object is insufficient evidence.
- Authentication requires the subject user. Actor is recommended, and may be absent before authentication. API Activity requires actor. HTTP, Web Resources and Application Error can carry actor via the host profile. Do not substitute a producer, relay or target for an unknown initiator.
- A service needs uid or name. An endpoint needs an allowed identifier such as ip, hostname or uid. A verified proxy peer and an end-user address are distinct.

## How OCSF represents an observer

Observer is a role in this glossary. OCSF 1.10.0 has no universal field named `observer`. Network Activity 4001 and HTTP Activity 4002 support optional `network_observation_point` for a third party observing traffic without being either endpoint. An app accepting the connection is an endpoint. A proxy can be an endpoint on one hop. Neither automatically qualifies as a third-party observation point.

Authentication 3002 and API Activity 6003 have no such field. Where applicable, `device` under the Host profile identifies where activity was observed. Across classes, `metadata.reporter` identifies the first reporting entity, `metadata.product` the reporting product, and `metadata.loggers` the logging pipeline hops. Use each only for its stated role. A reporter need not have directly observed the activity.

## Endpoint roles by class

Read the resolved class, including inherited definitions and class-specific overrides. In OCSF 1.10.0 the same attribute name can play different roles.

| Class | Source and destination | Requirements and exceptions |
|---|---|---|
| Network Activity 4001 | Observed source and destination of the network activity. Typically initiator and responder. | At least one endpoint. For reversed or asymmetric flows preserve orientation. Recommended initiator_id identifies the true initiator with 1 for source, 2 for destination or 0 for unknown. The older is_src_dst_assignment_known is deprecated. |
| HTTP Activity 4002 | Inherits initiator/client and responder/server of the network connection. | Both endpoints recommended. Requires request or response. Preserve the hop and proxy separately from a logical caller. |
| Authentication 3002 | Source of the IAM activity. Destination is the authentication target. | Source recommended. Requires user and at least one of service or dst_endpoint. Logon 1 describes the subject being authenticated. Keep a failed claim separate from a verified actor. |
| API Activity 6003 | Source of the activity and network destination. | Source, actor and api required. Destination recommended. Define which caller the observation can attribute. |
| Email Activity 4009 | Sending client and receiving server. | Both recommended. Mailbox addresses belong in email. Direction is relative to the observing host or organization. |

Example of a reverse flow from server B to client A in 4001. Keep source B and destination A when that is the reported flow orientation. Set initiator_id to 2 if A initiated the connection. Do not infer initiation from port numbers alone. This does not require reversing endpoints for HTTP response records.

For a failed Logon, use the safely identified authentication subject and targeted service. Record failure status and a bounded reason. Missing source can pass schema validation while preventing attribution. A proxy socket alone establishes only the last hop. If no safe subject satisfies the user constraint, retain the native failure and flag the mapping gap.

For the app-side connection in the [proxy example](network.md#proxy-example), src_endpoint.ip is 192.0.2.8 and dst_endpoint.ip is 192.0.2.20. For API Activity 6003 describing the logical request, a documented mapping can use 198.51.100.7 as src_endpoint.ip. Retain the proxy and attribution method separately. Do not combine endpoints from different hops into a fictitious connection. API Activity requires src_endpoint, but its identifier need not be an IP. Check the endpoint alternatives and use a verified identifier of the correct entity. If no valid source is known, keep the native event and report the mapping gap.
