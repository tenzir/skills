# What to capture at an application hook

These are evidence requirements for designing instrumentation. Field names and nesting in native logs are up to the app. For OCSF output consult the pinned schema and [source contract](ocsf-contract.md). The examples below use 1.10.0. Never collect a secret to satisfy a field requirement.

## Rejected requests

Two questions matter even when the app refuses to act.

- Which check failed? Separate parsing, validation, authorization and workflow rules. For a validation failure, record the allowlisted field and rule, such as quantity out of range, wrong type, text too long or forbidden property. Never echo the rejected value or an arbitrary property name. Use a fixed code for unknown properties. For malformed input, record the parser stage and a safe code. Leave fields you could not establish unset.
- What did the caller try to access? Where policy permits, capture a validated, bounded, non-sensitive ID as a **requested** reference before lookup or permission checks. Scope it to the caller’s verified tenant. Use the same scheme for hidden and missing targets. Keep resolved owner, tenant, state and existence out of caller-visible records. Validation establishes the ID’s form only. For sensitive identifiers, use an approved tenant-scoped keyed pseudonym or omit the reference and document the lost correlation. Never log raw paths, arbitrary strings or credentials as IDs.

Test two failures on the same field and repeated attempts on hidden and missing objects. Check that allowed references link attempts and that untrusted inputs cannot add fields, expose another tenant or become verified identities.

## Common fields and ownership

The trusted emitter supplies a unique event ID, event name, contract version, UTC occurrence time with units, service, release and environment. Keep operation, request, trace, policy decision and delegation IDs distinct. Carry each only where it exists. Add the verified tenant and scope identifiers to their issuer or namespace. Record the stage, decision, observed outcome and a stable reason. Freeze source IDs and time across redelivery. Obtain product and deployment metadata from controlled configuration. Allowlist public inputs. Never accept client overrides of reserved fields.

## Identify each party separately

| Question | Safe evidence |
|---|---|
| Who initiated the action? | Verified principal ID, service identity, client application or process. Include a separate effective principal and assumed role during impersonation. |
| Whose account is involved? | Resolved subject ID. For a failed sign-in, finding an account does not authenticate the caller. For an admin reset, the subject is the account being reset. |
| Who executed delegated work? | Verified agent or worker ID, tool revision and delegation reference. Retain the principal and restrict authority to the approved scope. |
| Which resource or service received the action? | Stable scoped ID and type, relying service or destination. Private content is unnecessary. |

## Sign-in and session outcomes

When a session is created, generate a separate random ID for logging and store it with the session. Reuse it to link that session’s sign-in, use and revocation. Never accept it for authentication, recovery or access. Never log the session cookie, bearer token or a fragment of either. Test that the logging ID alone grants no access. Restrict who can read it because it links user activity. If no session was created, reuse the request or attempt reference if available.

| Observation | Capture at source | Independent check |
|---|---|---|
| Sign-in completed | Resolved subject, relying service, outcome, protocol, verified issuer and client when available, actual factor use, safe session reference if issued, peer and tenant when trusted | Session can access the intended scope. |
| Sign-in rejected | Relying service, failure stage, safe internal reason, resolved subject only when permitted, observed peer, challenge reference if safe | No new session. Public response does not disclose account existence. |
| MFA challenge | Issuance, method category, verification outcome, expiry or abandonment when observed | Pending or failed verification grants no session. Enrollment alone never proves factor use. |
| Logout, expiry, refresh or revocation | Distinct operation, initiating principal if known, affected session reference, scope, reason, effective time and result | Check old session and refresh credentials separately. |

For Authentication 3002 use Logon 1 or Logoff 2 when observed. Include user and service or dst_endpoint. Capture status even though status_id is recommended. Keep unknown MFA use absent. Omit raw claims, passwords, recovery codes, access tokens and bearer session IDs. If subject evidence is unavailable, retain the native failure and document the mapping gap.

## Errors and failures

Capture the emitting component and release, failed operation and stage, sanitized message template, stable error code and code namespace, exception category, affected dependency, severity based on impact, and request or job reference. Record whether the operation committed, rolled back, partially completed or remains unknown. Include retryability only when established, attempt number and eventual recovery. Add host, process, container or actor only if observed. Use a restricted diagnostic reference for deeper debugging. Never copy raw exception strings, SQL, paths, headers, stack locals or payloads indiscriminately.

| Observation | How to represent it |
|---|---|
| Bad password, denied read or HTTP 500 alone | Record the observed activity and status. Do not infer an exception or a root cause. |
| App reports an internal or dependency error | Application Error 6008, General Error 1. Record a safe message and source status_code. Link the failed business action without counting two attempts. |
| Mapper fails to translate a raw event into OCSF | Application Error 6008, Translation Error 2. Capture mapper revision, schema version, source event reference, failing field and validation reason. Quarantine safely. Exclude unsafe raw data. |
| OS, service or database reports a failure | Prefer the specific observed process, file, service or datastore activity with failure status where applicable. Retain source subsystem and native error code. Keep ambiguous system diagnostics native. |

Application Error requires the common class fields. Message and status details are recommended by the schema. Require a useful sanitized explanation in the application contract. Verify the actual effect independently. A timeout alone cannot establish rollback.

## Other sensitive operations

| Family | Additional evidence to request |
|---|---|
| HTTP and API | Method, sanitized route, actual response or abort, duration and measurement boundary, operation, caller, peer and target. Compare transport status with business outcome. |
| Accounts and permissions | Initiator, affected account or group and members, exact role, policy, privilege, factor or safe credential reference, change direction and effective scope. Check persisted state. |
| Data access and change | Resource type and scoped ID, decision, action, count, destination and commit or rollback. Check denied reads for leaked bytes. |
| Jobs and agents | Job and attempt IDs, executor, delegator, approval scope and expiry, tool revision, stage, retry and receipt. Check substitution, revocation and duplicates. |
| Audit health | Destination, affected interval, missing IDs or counts, queue capacity, rejection reason and reconciliation result. Verify via an independent channel. |

## Example native details

These examples omit the shared event envelope. The internal account identifier on the first event is resolved by the authentication service. No verified initiating user or issued session is implied.

```json
{"event":"signin.rejected","subject_id":"u42","service":"portal","stage":"password","outcome":"failure","reason":"invalid_credentials"}
{"event":"app.error","service":"worker","stage":"write","error_code":"sqlite.SQLITE_CONSTRAINT_UNIQUE","safe_message":"Duplicate record","effect":"rolled_back"}
```

In OCSF 1.10.0 Application Error does not support the trace profile. Keep safe request or trace references in native context and link the operation through metadata.correlation_uid where appropriate. A failed factor attempt does not prove MFA completed. Keep attempted, verified and session-issued evidence distinct.
