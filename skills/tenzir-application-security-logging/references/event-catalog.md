# Event catalog

Look up the event you are about to log. Each entry says when to write the
record, which fields it needs beyond the
[common fields](../SKILL.md#common-fields), what to leave out, and shows one
record. Every record also carries the common fields; the examples show them
once in full under [Sign-in](#sign-in) and shorten them to `...` afterwards.

**Always** lists what every record of the event carries when the action
completed. A refusal or failure keeps what the app knew at that point: it
has no fields that describe a result, such as `new_state`, a new
`session_id` or a `receipt_id`, it has `actor_id` only where an identity
was verified, and it has `effect: "none"` where the action would have
changed something. The entries name further differences.

Some events happen partly in another system: an identity provider, a
gateway, a queue, the orchestrator. Those entries have a line starting
**When ... handles it**. The app then records its own part and the reference
that joins it to the other system's record, following
[Facts supplied from outside the app](../SKILL.md#facts-supplied-from-outside-the-app).

**Identity**: [Sign-in](#sign-in) · [Sign-out and session end](#sign-out-and-session-end) · [Rejected session](#rejected-session) · [MFA challenge](#mfa-challenge) · [Password and credential change](#password-and-credential-change)

**Accounts and permissions**: [Account lifecycle](#account-lifecycle) · [Role or permission change](#role-or-permission-change) · [Impersonation and delegated access](#impersonation-and-delegated-access)

**Data**: [Refused access](#refused-access) · [Sensitive read](#sensitive-read) · [Create, update, delete](#create-update-delete) · [Approval or state change](#approval-or-state-change) · [Export, download, bulk read](#export-download-bulk-read) · [Sharing](#sharing)

**External effects and background work**: [Payment or other external effect](#payment-or-other-external-effect) · [Outbound message or webhook](#outbound-message-or-webhook) · [Background job](#background-job) · [Agent or tool call](#agent-or-tool-call)

**Input and errors**: [Rejected input](#rejected-input) · [Security control failure](#security-control-failure) · [Unexpected error](#unexpected-error)

**Service operation**: [Service start and stop](#service-start-and-stop) · [Configuration change](#configuration-change) · [Rate limit or lockout](#rate-limit-or-lockout) · [Audit log access and log failure](#audit-log-access-and-log-failure)

[Any other event](#any-other-event)

## Sign-in

Event `auth.login`. Write one record when the sign-in attempt ends, whether
it succeeded or not. A correct password followed by a failed second factor
is one failed sign-in with `reason: "mfa_failed"`.

- **Always**: `outcome`, `peer_address`, `method` (`password`, `sso`,
  `api_key`, ...), `target_type: "user"`.
- **On success**: `actor_id` and `target_id` (the account), `tenant_id`,
  `session_id` of the new session.
- **On failure**: `reason` (`invalid_credentials`, `account_disabled`,
  `account_locked`). `target_id` when the submitted name resolved to an
  existing account. No `actor_id`, no `session_id`.
- **When an identity provider handles it**: the provider records the
  credential check and its failures. Write `auth.login` when the app accepts
  or refuses the assertion and creates its session, with `method: "sso"`,
  `idp` (the configured provider name) and `idp_session_id` when the
  assertion carries a session reference. A refused assertion has `reason`
  such as `assertion_invalid` or `account_not_provisioned`.
- **When every request carries the credential**, as with basic auth or an
  API key: no sign-in takes place, so write no `auth.login`. A failed check
  is a refusal of the attempted action: write the record under that
  action's event name, as for a [rejected session](#rejected-session), with
  `method`, `reason: "invalid_credentials"` or `credentials_missing`, the
  requested target, and `claimed_actor_id` when the presented name or key
  resolved to an existing account. A passed check needs no record of its own; the
  record of the action carries `actor_id`, `method` and, where an account
  can hold several keys, `credential_id`. No `session_id` exists. `actor_id` is the account the credential belongs to, also when
  the account is a configured name shared by several people.
- **Keep out**: the password, the issued token, the submitted login name,
  the assertion and ID token. People type passwords into the name field,
  so an unresolved name is dropped; a record without `target_id` says the
  name matched no account. Where the product has to count attempts across
  unknown names, add `login_name_digest`, a keyed digest of the normalised
  name under a key that rotates, as the owner's decision. The public response stays the same for every
  failure reason; the record carries the precise one.
- **Check**: a failed sign-in creates no session; the token never appears in
  the log.

```json
{"time":"2026-03-01T09:30:00.120Z","event_id":"0f3c9a52-7d1e-4a55-9a0b-5a1f0a6f2c11","event":"auth.login","schema_version":1,"level":"warning","service":"billing-portal","version":"2.4.1","environment":"production","instance_id":"7b1d4e0a-93c5-4f0e-8a3e-2f6f3f1c9d20","request_id":"c1a2e0f4-5b7d-4c3a-9e1f-8d2b6a4c0e9f","peer_address":"198.51.100.24","method":"password","target_type":"user","target_id":"u42","outcome":"denied","reason":"invalid_credentials","status":401,"duration_ms":38}
```

## Sign-out and session end

Events `auth.logout`, `session.expire`, `session.revoke`. Write the record
when the session stops being valid.

- **Always**: `session_id` when one session ends, `effect`, and `actor_id`
  when a signed-in identity ended it. An expiry has no actor, and neither
  has a revocation that follows a reset by emailed link.
- **When someone else or a rule ended it**: `target_type: "user"`,
  `target_id` (whose session) and `reason` (`password_changed`,
  `account_disabled`, `admin_revoked`, `idle_timeout`).
- **When several sessions end at once**: `sessions_revoked` with the count.
- **Keep out**: the token.

```json
{"...":"...","event":"session.revoke","actor_id":"u42","tenant_id":"t1","target_type":"user","target_id":"u42","reason":"password_changed","sessions_revoked":2,"outcome":"success","effect":"committed"}
```

## Rejected session

Event: the name of the action that was attempted when it is known, otherwise
`auth.session`. Write it when a request arrives with a missing, unknown,
expired or revoked token.

- **Always**: `outcome: "denied"`, `reason` (`session_missing`,
  `session_invalid`, `session_expired`, `session_revoked`), `peer_address`.
- **When the app still knows the ended session**: its `session_id`, and
  `claimed_actor_id` with the account it belonged to. No `actor_id`; nobody
  was verified. `target_type` and `target_id` stay the object the request
  asked for, under the refusal rule.
- **When a gateway handles it**: requests the gateway turns away never reach
  the app, and the gateway's log is their only record. Write this event for
  every token the app itself checks and refuses.
- **Keep out**: the presented token and any part of it.

```json
{"...":"...","event":"report.read","peer_address":"198.51.100.24","target_type":"report","target_id":"r7","claimed_actor_id":"u42","outcome":"denied","reason":"session_expired","session_id":"5d0c7a8e-1b2f-4c6d-9e3a-7f8b9c0d1e2f","status":401}
```

## MFA challenge

Events `auth.mfa_challenge`, `auth.mfa_verify`. Write one record when the
challenge is issued and one when it is answered, expires or is abandoned.

- **Always**: `target_id` (the account), `factor` (`totp`, `webauthn`,
  `sms`), `outcome`, `challenge_id` (a non-secret reference linking both
  records).
- **When an identity provider handles it**: the provider records the
  challenge. Record on `auth.login` what the assertion states about it, as
  `mfa: true` or the factor names.
- **Keep out**: codes, secrets, recovery codes.
- **During sign-in**: no `actor_id` and no `session_id`; they appear on the
  sign-in record written after verification succeeded.
- **As a step-up for a signed-in user**: `actor_id` and `session_id` of the
  existing session, since that identity is already verified.

```json
{"...":"...","event":"auth.mfa_verify","peer_address":"198.51.100.24","target_type":"user","target_id":"u42","factor":"totp","challenge_id":"4b1e6f0c-8a2d-4c9e-b3f7-0d5a6c7e8f91","outcome":"denied","reason":"invalid_code","status":401}
```

## Password and credential change

Events `credential.change`, `credential.reset_request`, `credential.reset`,
`apikey.create`, `apikey.revoke`, `account.contact_change`. Write the record
when the change is stored, and `credential.reset_request` when a reset is
asked for.

- **Always**: `target_type: "user"`, `target_id` (the account whose
  credential it is), `credential_type` (`password`, `api_key`,
  `mfa_factor`), `effect`. `actor_id` when a signed-in identity makes the
  change, which may be an administrator acting on someone else's account.
- **For an API key or token**: `credential_id`, the internal reference that
  later records of its use carry.
- **For a reset by emailed link or code**: no `actor_id`, because nobody is
  signed in; `method: "reset_token"`. A `credential.reset_request` has no
  actor either, and `target_id` only when the submitted name resolved to an
  account. Its answer to the caller is the same in both cases. A reset
  refused for its token has `outcome: "denied"` and `reason`
  (`token_invalid`, `token_expired`, `token_used`).
- **For a change of login email, phone or recovery address**
  (`account.contact_change`): `changed_fields` with the field names. This
  change often precedes a hostile password reset.
- **On refusal**: `reason` distinguishing a wrong current credential
  (`invalid_credentials`) from a new value that violates policy
  (`validation_failed` with `field: "new_password"`, `rule: "length"`).
- **When it ends sessions**: `sessions_revoked`.
- **When an identity provider handles it**: the provider records the change.
  Write `session.revoke` with `reason: "password_changed"` when the app ends
  its own sessions on the provider's notice.
- **Keep out**: old and new values, key material, the reset link and its
  token. Refer to a key by its `credential_id`.

```json
{"...":"...","event":"credential.change","actor_id":"u42","tenant_id":"t1","target_type":"user","target_id":"u42","credential_type":"password","outcome":"success","effect":"committed","sessions_revoked":2,"status":200}
```

## Account lifecycle

Events `account.create`, `account.disable`, `account.enable`,
`account.delete`. Write the record when the change is stored.

- **Always**: `target_type: "user"`, `target_id` (the affected account),
  `effect`, and the resulting state as `new_state` (`active`, `disabled`).
- **Who**: `actor_id` of the administrator. A self sign-up has no actor.
  An account created by provisioning, such as SCIM or first sign-in through
  an identity provider, has `actor_type: "system"` and `source` naming the
  system that delivered it.
- **When it ends sessions**: `sessions_revoked`.
- **On refusal**: the requested `target_id`, `reason` (`role_required`,
  `not_found`).

```json
{"...":"...","event":"account.disable","actor_id":"u7","tenant_id":"t1","target_type":"user","target_id":"u42","decision":"allow","outcome":"success","effect":"committed","new_state":"disabled","sessions_revoked":1,"status":200}
```

## Role or permission change

Events `role.change`, `group.member_add`, `group.member_remove`,
`permission.grant`, `permission.revoke`. Write the record after the write is
confirmed, or when the change is refused or fails.

- **Always**: `actor_id` (who made the change), `target_type: "user"`,
  `target_id` (whose permissions change), `old_role` and `new_role` (or the
  permission and scope granted or revoked), `decision`, `effect`.
- **For a group membership**: `group_id` of the group the user joins or
  leaves.
- **On refusal**: the requested `target_id` (see
  [Refused access](#refused-access)) on every refusal, including a missing
  role and an invalid role value; the requested `new_role` when it is one of
  the known roles; `reason` (`role_required`, `not_found`,
  `validation_failed` with `field: "role"`, `rule: "allowed_values"`).
- **When nothing changes**: `effect: "none"`, `reason: "unchanged"`.
- **When the write fails**: `outcome: "failed"`, `error_code`,
  `effect: "none"` after a confirmed rollback or `effect: "unknown"`.
- **Check**: read the role back after each case and compare it with `effect`.

```json
{"...":"...","event":"role.change","actor_id":"u7","tenant_id":"t1","session_id":"9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d","target_type":"user","target_id":"u42","old_role":"member","new_role":"reviewer","decision":"allow","outcome":"success","effect":"committed","status":200}
```

## Impersonation and delegated access

Events `impersonation.start`, `impersonation.stop`. Write them when an
administrator, support user or service begins and stops acting as someone
else.

- **Always**: `actor_id` (the real identity), `target_id` (the identity being
  assumed), `approval_id` or ticket reference when one exists, `expires_at`.
- **On every record written while impersonating**: `actor_id` stays the real
  identity and `on_behalf_of` names the assumed one.

```json
{"...":"...","event":"impersonation.start","actor_id":"u7","tenant_id":"t1","target_type":"user","target_id":"u42","approval_id":"SUP-1182","expires_at":"2026-03-01T10:30:00Z","decision":"allow","outcome":"success","effect":"committed","status":200}
```

## Refused access

Event: the name of the action that was attempted, such as `report.read` or
`claim.update`. Write the record when an authenticated caller is refused.

- **Always**: `actor_id`, `tenant_id`, `decision: "deny"`,
  `outcome: "denied"`, `target_type`, the requested `target_id`, `reason`.
  A refusal by role check carries the requested `target_id` too, even though
  the object was never looked up.
- **When the refused action would have changed something**:
  `effect: "none"`. A refused read has no `effect`.
- **Requested `target_id`**: record it when it has the exact format the app
  generates (a UUID, an integer within the range the app assigns, a fixed
  prefix plus digits) or when a lookup the handler makes anyway found the
  object. Leave any other caller-supplied string out.
- **When the identifier grants access**, such as the token of a private
  link: leave it out whether the lookup succeeded or not. Name a found
  object by its internal ID. See
  [Keep identifiers that grant access out of the log](../SKILL.md#rules-that-make-records-trustworthy).
- **When the caller is anonymous**: the same record without `actor_id` and
  `tenant_id`.
- **Outcome**: `denied` for every reason below, since the caller was
  refused what was asked for.
- **Reasons**: `role_required` when the role is insufficient; `not_found`
  for a missing object and `not_permitted` for one the caller may not see,
  wherever the app can tell them apart, even though the public answer is
  the same for both; a rule name such as `self_approval` when a business
  rule refuses the action. A query scoped to the caller's tenant finds
  neither, and `not_found` is then the correct reason for both.
- **Keep out**: the owner, tenant and state of an object the caller may not
  see.
- **Check**: request another tenant's object and a random ID. The caller
  gets the same answer, and both records carry the requested ID. Request an
  ID made of arbitrary text; the record has no `target_id`.

```json
{"...":"...","event":"report.read","actor_id":"u42","tenant_id":"t1","session_id":"9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d","target_type":"report","target_id":"3f2b8c1e-6a4d-4e7f-9b0a-2c5d8e1f4a7b","decision":"deny","outcome":"denied","reason":"not_found","status":404}
```

## Sensitive read

Event `<object>.read`, such as `report.read`. Write the record when the app
releases personal, financial, confidential or security-relevant data.

- **Always**: `actor_id`, `tenant_id`, `target_type`, `target_id`,
  `decision`, `outcome`.
- **For lists and searches**: `result_count` in place of `target_id`, and
  the selection as `scope` or a filter name. For sensitive records, see
  [bulk actions](../SKILL.md#rules-that-make-records-trustworthy).
- **Keep out**: the content that was read and the search text.

```json
{"...":"...","event":"report.read","actor_id":"u42","tenant_id":"t1","target_type":"report","target_id":"r7","decision":"allow","outcome":"success","status":200}
```

## Create, update, delete

Events `<object>.create`, `<object>.update`, `<object>.delete`. Write the
record after the write is confirmed, or when it is refused or fails.

- **Always**: `actor_id`, `tenant_id`, `target_type`, `target_id` (for a
  create, the ID the app assigned), `effect`.
- **On update**: `changed_fields` with the names of the fields whose values
  differ from before. When none differ: `effect: "none"`,
  `reason: "unchanged"`, `changed_fields: []`.
- **When the object has a state**: `new_state` on create; `state` on an
  update or delete that leaves the state as it was.
- **When the write fails**: `outcome: "failed"`, `error_code`,
  `effect: "none"` when nothing was stored, `effect: "unknown"` otherwise.
- **When the object is in the wrong state**: `outcome: "rejected"`,
  `reason: "invalid_state"`, `state` with the current state.
- **For an upload or import**: `record_count` or `size_bytes`, `format`,
  and the ID the app assigned. The file name is user-written content.
- **For consent** (`consent.give`, `consent.withdraw`): `purpose` and the
  version of the text the person agreed to.
- **Keep out**: old and new values of free-text and sensitive fields.

```json
{"...":"...","event":"claim.update","actor_id":"u42","tenant_id":"t1","target_type":"claim","target_id":"c81","changed_fields":["amount"],"state":"draft","outcome":"success","effect":"committed","status":200}
```

## Approval or state change

Events named after the transition, such as `claim.submit`, `claim.approve`,
`claim.reject`. Write the record when the new state is stored, or when the
transition is refused.

- **Always**: `actor_id`, `tenant_id`, `target_type`, `target_id`,
  `old_state`, `new_state`, `effect`.
- **On refusal**: `reason` such as `role_required`, `self_approval`,
  `invalid_state`. `state` (the current, unchanged state) when the caller
  may see the object, and on every `invalid_state` refusal, where the answer
  itself tells the caller the state is wrong.
- **Check**: a successful rejection of a claim is `outcome: "success"` with
  `new_state: "rejected"`; a refused approval is `outcome: "denied"`.

```json
{"...":"...","event":"claim.approve","actor_id":"u9","tenant_id":"t1","target_type":"claim","target_id":"c81","old_state":"submitted","new_state":"approved","decision":"allow","outcome":"success","effect":"committed","status":200}
```

## Export, download, bulk read

Event `<object>.export` or `data.export`. Write the record when the data is
produced, and again when it is handed over if that happens later.

- **Always**: `actor_id`, `tenant_id`, `target_type` (the kind of record
  exported), `scope` (what was selected, such as `tenant` or a filter
  name), `record_count`, `format`, `decision`, `outcome`.
- **When a destination exists**: a destination reference such as a recipient
  ID or bucket name.
- **Keep out**: exported rows, file contents, download links.
- **Check**: `record_count` equals the number of rows actually returned.

```json
{"...":"...","event":"claim.export","actor_id":"u7","tenant_id":"t1","target_type":"claim","scope":"tenant","format":"csv","record_count":3,"decision":"allow","outcome":"success","status":200}
```

## Sharing

Events `share.create`, `share.revoke`, `share.access`. Write a record when
access is opened to another user, group or the public, when it is withdrawn,
and when a shared link is used.

- **Always**: `actor_id`, `target_type`, `target_id`, `audience` (`user`,
  `group`, `public`), `share_id`, `expires_at` when set.
- **`share_id`**: an internal reference stored beside the share. It is a
  different value from the token in the link and grants no access.
- **On `share.access`**: `share_id`, `target_type`, `target_id` and
  `peer_address`; `actor_id` only when the visitor is signed in. A link that
  matches no share gives a record without `share_id` and `target_id`, with
  `reason: "not_found"`.
- **Keep out**: the link and its token, on every one of these records.

```json
{"...":"...","event":"share.access","peer_address":"203.0.113.9","target_type":"report","target_id":"r7","share_id":"s-3391","audience":"public","outcome":"success","status":200}
```

## Payment or other external effect

Events such as `payment.charge`, `payment.refund`. Write the record when the
external system answers or the call gives up.

- **Always**: `actor_id`, `tenant_id`, `target_type`, `target_id`,
  `provider`, `amount` and `currency` for money, `outcome`, `effect`.
- **On confirmation**: `outcome: "success"`, `effect: "committed"`,
  `receipt_id`, `old_state`, `new_state`.
- **On decline**: `outcome: "rejected"`, `reason: "declined"`,
  `effect: "none"`.
- **On timeout or lost answer**: `outcome: "unknown"`,
  `reason: "dependency_timeout"`, `effect: "unknown"`. The charge may or may
  not have happened.
- **When an approval preceded it**: `approved_by` with the approver's ID.
- **What the provider holds**: its ledger is the second record of the same
  effect. `receipt_id` is the join, so record it exactly as returned.
- **On an object in the wrong state**: `outcome: "rejected"`,
  `reason: "invalid_state"`, `state` with the current state,
  `effect: "none"`.
- **On a repeat of a completed action**: `effect: "none"`,
  `reason: "already_completed"` and the earlier `receipt_id`. `outcome` is
  what the caller was told: `success` where the app returns the earlier
  result, `rejected` where it refuses the repeat.
- **Keep out**: card data, provider credentials, raw provider responses.
- **Check**: count the calls the provider actually received and compare.

```json
{"...":"...","event":"payment.charge","actor_id":"u7","tenant_id":"t1","target_type":"claim","target_id":"c81","provider":"gateway","amount":"120.00","currency":"EUR","outcome":"unknown","reason":"dependency_timeout","effect":"unknown","level":"error","status":504}
```

## Outbound message or webhook

Events such as `email.submit`, `webhook.send`. Write the record when the
provider accepts or refuses the message, and a separate record when a
delivery confirmation or bounce arrives.

- **Always**: `provider`, `message_type`, `outcome`, `effect`, the `job_id`
  or `request_id` that caused it, and `target_type` with `target_id` for
  the account or object the message concerns. `actor_id` only when a
  verified identity triggered it; a reset mail asked for without sign-in
  has none.
- **On acceptance**: `receipt_id`, `delivery: "accepted"`. Acceptance is the
  only fact known at this point.
- **On failure**: `outcome: "failed"`, `error_code`, `effect: "none"` when
  the provider refused before accepting, `effect: "unknown"` on timeout.
- **Keep out**: message bodies, recipient addresses unless policy allows
  them, links and tokens inside the message.

```json
{"...":"...","event":"email.submit","request_id":"c1a2e0f4-5b7d-4c3a-9e1f-8d2b6a4c0e9f","target_type":"user","target_id":"u42","provider":"mailer","message_type":"password_reset","receipt_id":"msg-77120","delivery":"accepted","outcome":"success","effect":"committed"}
```

## Background job

Events `job.create`, `job.attempt`. Write `job.create` when the job is
stored and `job.attempt` each time a worker finishes or abandons a run.

- **On `job.create`**: `actor_id`, `tenant_id`, `job_id`, `job_type`,
  `target_type`, `target_id`. When an existing job is returned for a repeated
  request: `effect: "none"`, `reason: "duplicate_request"` and the existing
  `job_id`.
- **On `job.attempt`**: `job_id`, a fresh `attempt_id`, `attempt` (1, 2,
  ...), `origin_request_id`, `actor_id` of whoever triggered this run (for a
  scheduled run, `actor_type: "system"` and the schedule's name), `outcome`,
  `effect`, and `receipt_id` when an external system confirmed.
- **On failure**: `error_code`, `retryable` (true or false).
- **On a run that finds the job already done**: `effect: "none"`,
  `reason: "already_completed"`, the earlier `receipt_id`.
- **When a queue or scheduler handles it**: keep the app's own `job_id` and
  `attempt_id`, and add the platform's references, such as
  `queue_message_id` and the delivery count it reports as `attempt`.
- **Keep out**: job payloads, caller-supplied idempotency keys, links and
  secrets handed to the worker.

```json
{"...":"...","event":"job.attempt","request_id":"e4d3c2b1-0a9f-4e8d-b7c6-a5f4e3d2c1b0","origin_request_id":"c1a2e0f4-5b7d-4c3a-9e1f-8d2b6a4c0e9f","actor_id":"u7","tenant_id":"t1","job_id":"j-5521","attempt_id":"6c5b4a39-2817-4f6e-9d0c-b1a2f3e4d5c6","attempt":2,"job_type":"report_export","outcome":"success","effect":"committed","receipt_id":"rcpt-8841","delivery":"accepted","status":200}
```

## Agent or tool call

Events `tool.call`, `agent.action`. Write the record when an AI agent or
automation invokes a tool that reads sensitive data or changes something.

- **Always**: `actor_id` (the agent or service identity), `on_behalf_of`
  (the user who delegated), `tool`, `tool_version`, `target_type`,
  `target_id`, `decision`, `outcome`, `effect`.
- **When approval was required**: `approval_id`.
- **Keep out**: prompts, model output, raw tool arguments and results.

```json
{"...":"...","event":"tool.call","actor_id":"svc-assistant","on_behalf_of":"u42","tenant_id":"t1","tool":"refund_payment","tool_version":"3","target_type":"claim","target_id":"c81","approval_id":"ap-204","decision":"allow","outcome":"success","effect":"committed"}
```

## Rejected input

Event: the name of the attempted action when it is known, such as
`claim.create`; `request.reject` when it is not. Write the record when
input fails parsing or validation.

- **Always**: `outcome: "rejected"`, `reason` (`validation_failed`,
  `malformed_request`, `unknown_operation`), and `effect: "none"` when the
  action would have changed something.
- **For a validation failure**: `field` with the known field name and `rule`
  with one of `required`, `type`, `range`, `length`, `format`,
  `allowed_values`. For a property the app does not know: `rule:
  "unknown_field"` and no `field`.
- **For a body that cannot be parsed**: `reason: "malformed_request"` and
  nothing derived from the body: no target and no operation name from it.
  What was established before parsing still counts: the verified actor,
  `peer_address` and an event name the route determines.
- **When the request names a target**: `target_type` and `target_id` under
  the rule in [Refused access](#refused-access), so a rejected attempt on an
  object stays linked to it.
- **Keep out**: the rejected value, the unknown property name, any fragment
  of the body.
- **Check**: a wrong type and an out-of-range value on the same field
  produce different `rule` values.

```json
{"...":"...","event":"claim.create","actor_id":"u42","tenant_id":"t1","outcome":"rejected","reason":"validation_failed","field":"amount","rule":"range","effect":"none","status":400}
```

## Security control failure

Event: the name of the attempted action when it is known, otherwise
`control.fail`. Write the record when a protective check refuses a request:
a CSRF token, a webhook or message signature, a decryption or integrity
check, a certificate or backend TLS verification, a deserialisation guard.

- **Always**: `control` (`csrf`, `signature`, `decrypt`, `tls_verify`, ...),
  `outcome: "denied"`, `reason` (`missing`, `invalid`, `expired`,
  `replayed`), `peer_address`, and `actor_id` when a session was verified
  before the check ran.
- **For an inbound webhook**: `provider` and the sender's event reference
  when its format is fixed.
- **Keep out**: the token, signature, ciphertext and key identifiers that
  grant access.

```json
{"...":"...","event":"webhook.receive","peer_address":"203.0.113.40","provider":"gateway","control":"signature","outcome":"denied","reason":"invalid","level":"warning","status":401}
```

## Unexpected error

Event: the action's own event name with `outcome: "failed"` when the
failing action is known, `app.error` otherwise. One record, never both. Write it at the boundary that catches the error.

- **Always**: `outcome: "failed"`, `error_code` (a fixed code such as
  `db_write_failed`), `error_class` (the exception type name), `stage`
  (such as `startup`, `validate`, `authorize`, `write`, `dependency`,
  `respond`), `effect`.
- **For a dependency**: `dependency` with its configured name, `retryable`.
- **Keep out**: the exception message, SQL, connection strings and anything
  the dependency returned as text. The stack trace goes where
  [Diagnostic detail](../SKILL.md#what-stays-out-of-the-log) says.
- **Check**: inject an error whose message contains a marker and assert the
  marker is absent from the log and from the response.

```json
{"...":"...","event":"claim.update","actor_id":"u42","tenant_id":"t1","target_type":"claim","target_id":"c81","outcome":"failed","error_code":"db_write_failed","error_class":"WriteError","stage":"write","effect":"none","level":"error","status":500}
```

## Service start and stop

Events `service.start`, `service.stop`. Write `service.start` once per
run, at the moment the service is ready to serve. Records written earlier in
the run, such as a migration, carry the same `instance_id`. Write
`service.stop` on every orderly exit: end of input, shutdown request,
termination signal.

- **Always**: all common fields of the first table, in particular `version`,
  `environment` and `instance_id`, written by the app on these two records
  in every deployment.
- **On start**: where the process runs, as far as the app can read it:
  `host`, and `region`, `cluster`, `namespace`, `pod`, `node` where they
  exist. The configuration revision or image digest when the deployment
  passes one in.
- **What the orchestrator holds**: kills, out-of-memory exits and restarts
  leave no `service.stop`. A `service.start` with a new `instance_id` and no
  earlier stop marks such an exit; the orchestrator's events say why.
- **On stop**: `reason` (`end_of_input`, `signal`, `shutdown_requested`,
  `fatal_error`).
- **Keep out**: environment variables, configuration values, secrets.
- **When the run fails before it is ready**: no `service.start`; a
  `service.stop` with `reason: "fatal_error"`.
- **Check**: run the process to a normal end and assert exactly one
  `service.start` per process, written before the first request record, and
  `service.stop` as the last record.

```json
{"time":"2026-03-01T09:00:00.000Z","event_id":"a7c4e1b8-2d5f-4a9c-8e3b-6f0d1c2e3a4b","event":"service.start","schema_version":1,"level":"info","service":"billing-portal","version":"2.4.1","environment":"production","instance_id":"7b1d4e0a-93c5-4f0e-8a3e-2f6f3f1c9d20","host":"app-1","region":"eu-central"}
{"time":"2026-03-01T17:45:10.310Z","event_id":"d2b9f6a3-8c1e-4b7d-a5f0-9e8d7c6b5a40","event":"service.stop","schema_version":1,"level":"info","service":"billing-portal","version":"2.4.1","environment":"production","instance_id":"7b1d4e0a-93c5-4f0e-8a3e-2f6f3f1c9d20","reason":"signal"}
```

## Configuration change

Events `config.change`, `feature_flag.change`, `secret.rotate`. Write the
record when a setting that affects security or behavior changes at runtime.

- **Always**: `actor_id` (person or deploy identity), `setting` (the key
  name), `old_revision` and `new_revision` or non-sensitive old and new
  values, `effect`.
- **When a deploy pipeline or secret manager handles it**: the change
  reaches the app as a restart or a reload. Record the revision the app now
  runs with on `service.start`, or write `config.change` on reload with
  `actor_id` left out and `source` naming the system that delivered it.
- **Keep out**: secret values and key material. Refer to a key by ID and
  version.

```json
{"...":"...","event":"feature_flag.change","actor_id":"u7","tenant_id":"t1","setting":"export.enabled","old_revision":"41","new_revision":"42","decision":"allow","outcome":"success","effect":"committed","status":200}
```

## Rate limit or lockout

Events `ratelimit.block`, `account.lock`, `account.unlock`. Write the record
when a protective control acts.

- **Always**: `control` (the control's name), `threshold`, `window_s`,
  `peer_address`, `target_id` when an account is affected, `action_taken`
  (`blocked`, `locked`, `challenged`).
- **Volume**: after the first record of a block, write one summary record
  per window with `suppressed_count`. The same form serves the general
  [bound on unverified callers](../SKILL.md#rules-that-make-records-trustworthy).
- **When a gateway or WAF handles it**: its log is the record of what it
  blocked. Write these events for the controls the app enforces itself, and
  record `upstream_request_id` on the requests that pass, so both logs join.

```json
{"...":"...","event":"ratelimit.block","peer_address":"198.51.100.24","control":"login_per_address","threshold":10,"window_s":60,"action_taken":"blocked","suppressed_count":37,"outcome":"denied","reason":"rate_limited","level":"warning","status":429}
```

## Audit log access and log failure

Events `audit.read`, `audit.export`, `log.write_failed`. Write a record when
someone reads or exports the audit trail, changes its settings, or when the
app cannot write a record.

- **On access**: `actor_id`, `scope`, `record_count`.
- **On write failure**: report through a second channel, such as a health
  signal, a metric or standard error, because the log itself is
  unavailable. Write `log.write_failed` with `lost_count` when the log
  accepts records again.
- **What the log store holds**: reads and exports made in the store, and
  losses after the record left the process. The app covers its own audit
  views and its own write errors.

```json
{"...":"...","event":"audit.export","actor_id":"u7","tenant_id":"t1","scope":"tenant","record_count":1240,"format":"csv","decision":"allow","outcome":"success","status":200}
```

## Any other event

For an action the catalog lacks, write one record with:

- `event`: `<object>.<action>` in the product's own words.
- Who: `actor_id`, `tenant_id`, `session_id`, as far as the app has them.
- Joins: the reference another system uses for the same occurrence, when
  one took part.
- To what: `target_type`, `target_id`.
- How it ended: `decision` when a permission check ran, `outcome`, `reason`
  when it is anything other than success, `effect` when it tries to change
  something.
- Enough event-specific fields to tell this occurrence from a similar one:
  counts, state before and after, names of changed fields, references
  returned by other systems.

An action with a beginning and an end, such as an interactive terminal, a
stream or a support session, gets one record when it opens and one when it
closes, joined by an ID of its own, with `duration_ms` on the second. What
passes through it stays out of the log.
