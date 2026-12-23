# Optional OCSF mapping

Use this page only when the task asks for OCSF output. The application keeps
writing the native records from the [event catalog](event-catalog.md); the
mapping runs afterwards, in a pipeline or a separate mapper, and the native
record stays available as the source.

The tables below name candidates from OCSF 1.10.0. Use the `tenzir-ocsf` skill
to confirm each class, activity, attribute and requirement for the target
version before writing the mapping. That skill is the authority for schema
facts.

## Steps

1. Pick the class from the event name with the first table.
2. Pick `activity_id` from the action and compute `type_uid` as
   `class_uid * 100 + activity_id`.
3. Map the common fields with the second table. For a fact the logging
   setup notes as supplied by the platform, take the value from the stored
   field named there.
4. Look up the class in `tenzir-ocsf` and fill its required attributes from
   the event-specific fields.
5. Put native fields without an OCSF attribute into `unmapped`.
6. Where a required attribute has no native evidence, keep the event native
   and report the gap. Fill attributes only from facts the record holds.

## Event to class

| Native event | Candidate class | Activity |
|---|---|---|
| `auth.login` | Authentication 3002 | Logon 1 |
| `auth.logout`, `session.expire`, `session.revoke` | Authentication 3002 | Logoff 2 |
| `impersonation.start` | Authentication 3002 | Account Switch 7, with `account_switch_type_id` Impersonate 2 |
| `credential.change`, `credential.reset` | User Management 3007 | Password Change 8, Password Reset 9; Enable MFA Factors 12 and Disable MFA Factors 13 for an MFA factor |
| `apikey.create`, `apikey.revoke` | User Management 3007 | Add Programmatic Credentials 18, Remove Programmatic Credentials 19 |
| `account.create`, `account.enable`, `account.disable`, `account.delete` | User Management 3007 | Create 1, Enable 4, Disable 5, Delete 3 |
| `account.lock`, `account.unlock` | User Management 3007 | Lock 6, Unlock 7 |
| `role.change` | User Management 3007 | Assign Roles 16, Remove Roles 17 |
| `permission.grant`, `permission.revoke` | User Management 3007 | Assign Privileges 14, Remove Privileges 15 |
| `group.member_add`, `group.member_remove` | Group Management 3006 | Add User 3, Remove User 4 |
| `<object>.read`, `.create`, `.update`, `.delete` | API Activity 6003 | Read 2, Create 1, Update 3, Delete 4 |
| `<object>.export`, `audit.export`, `share.create` | Web Resources Activity 6001 | Export 7, Share 8 |
| `audit.read`, `tool.call` | API Activity 6003 | Read 2; for a tool call the activity of what the tool did |
| `config.change`, `feature_flag.change`, `secret.rotate` | Entity Management 3004 | Update 3 |
| Approvals, payments and other business actions | API Activity 6003 | Update 3, or Other 99 with `activity_name` |
| `email.submit` | Email Activity 4009 | Send 1 |
| `job.create`, `job.attempt` | API Activity 6003 for the request that triggered it | Create 1, Update 3 |
| `request.reject` | API Activity 6003 | Other 99 |
| `app.error`, `log.write_failed` | Application Error 6008 | General Error 1 |
| `service.start`, `service.stop` | Application Lifecycle 6002 | Start 3, Stop 4 |

A refused or failed action maps to the same class as its success, with
`status_id` Failure.

User Management 3007 exists from OCSF 1.9.0, which deprecates Account Change
3001 and User Access Management 3005 in its favor. For a target version
before 1.9.0, use those two classes and look up their activity IDs, which
differ from the ones above.

Keep every other event native: `auth.mfa_challenge`, `auth.mfa_verify`
(their result goes to `is_mfa` and `auth_factors` on the Logon event that
follows), `impersonation.stop`,
`share.revoke`, `share.access`, `webhook.send`, `ratelimit.block`, a
rejected session, and any event of the product's own that fits no row. A
class chosen only to avoid a gap says something the record does not.

## Common fields to attributes

| Native field | OCSF attribute |
|---|---|
| `time` | `time` |
| `event_id` | `metadata.original_event_uid`; `metadata.uid` for the mapped event |
| `event` | `metadata.event_code`; drives `class_uid` and `activity_id` |
| `service`, `version` | `metadata.product.name`, `metadata.product.version` |
| `host` | `device.hostname` |
| `region` and other cloud facts | `cloud.region`, `cloud.provider`, `cloud.account.uid`, with the Cloud profile |
| `pod`, container and image facts | `device.container` (`pod_uuid`, `name`, `image`, `orchestrator`), with the Container profile |
| `level` | `severity_id` (`info` 1, `warning` 2 or 3, `error` 4, by documented rule) |
| `request_id` | `metadata.correlation_uid`; `api.request.uid` in API Activity |
| `trace_id`, `span_id` | `trace.uid`, `trace.span.uid`, with the Trace profile in API Activity |
| `tenant_id` | `metadata.tenant_uid` |
| `actor_id` | `actor.user.uid` |
| `session_id` | `actor.session.uid`; `session.uid` in Authentication |
| `peer_address` | `src_endpoint.ip` |
| `client_address` | `src_endpoint.ip`; `peer_address` then goes to `src_endpoint.intermediate_ips` |
| `target_type: "user"`, `target_id` | `user.uid` in the identity classes |
| `group_id` | `group.uid` in Group Management |
| other `target_type`, `target_id` | `resources[].type`, `resources[].uid` in API Activity; `web_resources[]` in Web Resources Activity |
| `outcome` | `status_id`: `success` 1, `denied`, `rejected` and `failed` 2, `unknown` 0 |
| `reason`, `error_code` | `status_detail`, `status_code` |
| `status` | `http_response.code` only when the app speaks HTTP |
| `schema_version`, `environment`, `instance_id`, `cluster`, `namespace`, `node`, `upstream_request_id`, `effect`, `decision`, `changed_fields`, `job_id`, `attempt_id`, `receipt_id` | `unmapped`, unless the target class has a matching attribute |
| Time the transport or collector stamped | `metadata.logged_time`, or an entry in `metadata.loggers[]` per hop; the app's `time` stays `time` |

## Requirements to check first

These decide whether a native record can be mapped at all. Confirm them in
`tenzir-ocsf` for the target version.

- Every class needs `metadata.product` and `metadata.version` (the OCSF
  version), `severity_id`, `time`, `class_uid`, `category_uid`, `activity_id`
  and `type_uid`.
- Authentication 3002 requires `user` and at least one of `service` and
  `dst_endpoint`. A failed sign-in whose name matched no account has no
  `target_id`; keep that record native.
- User Management 3007, and before 1.9.0 Account Change 3001 and User
  Access Management 3005, require `user`, the affected account. The
  administrator goes to `actor`.
- Group Management 3006 requires `group`, from `group_id`. The member goes
  to `users`.
- Entity Management 3004 requires `entity`, the setting that changed.
- API Activity 6003 requires `actor`, `api` (with `operation`) and
  `src_endpoint`. A record without a verified actor, such as a rejected
  session, lacks the first.
- Web Resources Activity 6001 requires `web_resources`.
- Application Lifecycle 6002 requires `application` (or the older `app`).
- Email Activity 4009 requires `email` and `direction_id`.

## Keep the meaning

- `user` in Authentication is the account being signed in to. It says nothing
  about who typed the credentials.
- `status_id` Success on a decision says the check passed. Carry `effect`
  along so that a mapped event cannot claim a change the native record marked
  `none` or `unknown`.
- Map a job attempt and the request that created the job as separate events
  and join them through `metadata.correlation_uid`.
- Fill `metadata.product`, `device` and `cloud` for this application's
  events from this application's record or from the stored fields its
  platform attached. Records of a proxy, identity provider or orchestrator
  about the same request are events of their own product; join them through
  the shared IDs and keep them separate.
- Validate the mapped events against the target schema, then compare a
  sample with the native records field by field.
