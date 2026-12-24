# Published guidance

How the rules of this skill relate to the published guidance on application
logging. Read this when someone asks why a rule is as it is, when a
compliance requirement applies to the app, or when the app already logs
under OpenTelemetry or ECS names. The comparison was made against the
versions named below; check the current text before quoting a requirement.

## Sources

| Source | Version read | What it covers |
|---|---|---|
| [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) and [Logging Vocabulary Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html) | December 2026 | Events, attributes, exclusions and event names for applications |
| [OWASP ASVS](https://github.com/OWASP/ASVS) V16 Security Logging and Error Handling | 5.0.0 | Verifiable requirements |
| [OWASP Top 10](https://owasp.org/Top10/) A09 | 2021 and 2025 | Typical failures |
| [NIST SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) AU family and SI-11 | Rev. 5 | Controls for audit records, their failure, protection and retention |
| [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) | 2006 | Log management |
| PCI DSS Requirement 10 | 4.0 wording, from a reproduction; 4.0.1 is the current version | Audit logs in systems that handle card data |
| [CWE-117](https://cwe.mitre.org/data/definitions/117.html), [CWE-532](https://cwe.mitre.org/data/definitions/532.html), [CWE-778](https://cwe.mitre.org/data/definitions/778.html), [CWE-779](https://cwe.mitre.org/data/definitions/779.html) | December 2026 | Forged log lines, secrets in logs, too little and too much logging |
| [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/) and [logs data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) | 1.46.0 | Attribute names |
| [Elastic Common Schema](https://www.elastic.co/docs/reference/ecs) | 9.x | Field names |
| [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110#section-17.9) section 17.9 and [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700) | 2022, 2025 | Secrets in URLs reach logs |

## Where the skill follows them

- **Events.** Sign-in success and failure, access-control failures, input
  validation failures, session failures, administrative and permission
  changes, sensitive data access, and start and stop appear in the lists
  of the OWASP cheat sheet, ASVS 16.3 and PCI 10.2. The table further down
  names what those lists ask for beyond the skill.
- **Attributes.** When, where, who and what, with outcome and reason, are
  the OWASP attribute list and NIST AU-3.
- **Exclusions.** Passwords, tokens, keys, session identifiers and payment
  data stay out (OWASP, ASVS 16.2.5, CWE-532). Route patterns replace raw
  paths because URLs carry secrets (RFC 9110, RFC 9700).
- **Forged lines.** Encoding every value is the defence CWE-117 and ASVS
  16.4.1 ask for.
- **Uniform answers, precise records.** A generic message goes to the caller
  (ASVS 16.5.1) and the failed authorization is logged (ASVS 16.3.2). The
  OWASP vocabulary keeps separate events for a refused access and for a
  reference to someone else's object.
- **A failed log write.** OWASP: logging failures do not prevent the
  application from running. NIST AU-5: alert, then take the actions the
  organization defines, which may be none, a degraded mode or a shutdown.
  PCI 10.7: detect, alert and respond. The skill's default follows OWASP;
  the transactional record and the stop on request cover the stricter
  readings.
- **Flooding.** OWASP and CWE-779 name logging that exhausts disk space as
  an attack; the bound on unverified callers answers it.
- **Integrity and time.** ASVS 16.4.2 and 16.4.3, NIST AU-9 and PCI 10.3
  ask that records are protected from change and shipped to a separate
  system. ASVS 16.2.2, NIST SC-45 and PCI 10.6 ask for synchronised
  clocks; NIST AU-8 asks for time stamps in UTC or with an offset.

## Where the skill is stricter, on purpose

| Rule here | What the sources say | Why the skill differs |
|---|---|---|
| The typed login name of a failed sign-in stays out; only a resolved account is named | The OWASP vocabulary logs it (`authn_login_fail:<name>`). NIST SI-11 and AWS guidance warn that people type passwords into that field | A resolved account is enough to investigate an attack on it. Where spraying across unknown names has to be counted, the product may add a keyed digest of the normalised name, with a key that rotates |
| No fragment or hash of a secret; a separate `session_id` | ASVS 16.2.5 allows a hashed or masked session token | A separate reference cannot be reversed or matched against a stolen token, and costs one stored value |
| Rejected values and unknown property names stay out | The OWASP cheat sheet lists invalid parameter names and values among the things to log, sanitised, and says to replace a field that cannot be made safe and keep the event | The field name and the rule identify the failure. A bounded addition is the length of the value |
| The user agent is recorded only by decision, and cut to length | The OWASP vocabulary format carries it on every event | It is text the caller chooses |
| Stack traces go to a diagnostic record or channel of their own | OWASP: consider separate files or tables for stack traces. ASVS 16.5.4: error details must reach the log | Same position; the skill keeps the message and local values out of the security record |
| Refusals are `warning` | The OWASP vocabulary rates a refused access critical | Severity for alerting is decided in the detection, which has the precise `reason` to go by |

## Where the skill asks for less

Tell the owner about these when one of the standards applies to the app.

| The source asks for | The skill | To meet the source |
|---|---|---|
| Every authentication operation, successful or not (ASVS 16.3.1) | Records each sign-in. With a credential on every request, a passed check has no record of its own; the action's record carries the actor | Add a record per passed check, or an access record per request that carries `actor_id` |
| Every invalid access attempt (PCI 10.2.1.4) | Summarises a flood from one address beyond a threshold | Turn the bound off, or set the threshold above any volume the app serves |
| All actions by anyone with administrative access (PCI 10.2.1.2) | Records the events of its table, whoever acts | Add a record for every action of an administrator, including reads |
| All authorization decisions at ASVS level 3 (16.3.2) | Records refusals, and allowed reads of sensitive data | Add a record for every allowed decision |

## What the sources add for regulated apps

- **Retention.** PCI DSS: twelve months, three of them immediately
  available. UK NCSC: six months as a minimum. CNIL: six to twelve months
  by default. Report these as references; the period is the owner's
  decision.
- **Alerting.** NIST AU-5 requires that a failure of logging raises an
  alert to a named role within a set time. PCI 10.7.2 requires that such
  failures are detected, alerted and addressed promptly.
- **Review.** PCI 10.4 and NIST AU-6 require that someone reads the
  records. That is the detection side, outside this skill.

## Names in OpenTelemetry and ECS

An app that already logs through an OpenTelemetry SDK or an ECS logger keeps
that schema's names for the facts it defines and uses the names of this
skill for the rest. Note the mapping beside the logger setup.

| Field here | OpenTelemetry | ECS |
|---|---|---|
| `time` | LogRecord `Timestamp` | `@timestamp` |
| `event_id` | `log.record.uid` | `event.id` |
| `event` | LogRecord `EventName` | `event.action` |
| `level` | `SeverityText` | `log.level` |
| `service`, `version` | `service.name`, `service.version` | `service.name`, `service.version` |
| `environment` | `deployment.environment.name` | `service.environment` |
| `instance_id` | `service.instance.id` | `service.ephemeral_id` |
| `request_id` | none; the trace is the join | `http.request.id` |
| `peer_address` | `network.peer.address` | `source.ip` |
| `client_address` | `client.address` | `client.ip` |
| `actor_id` | `user.id` | `user.id` |
| `tenant_id` | none | `organization.id` |
| `outcome` | none; `error.type` on failure | `event.outcome` (`success`, `failure`, `unknown`) |
| `reason` | none | `event.reason` |
| `status` | `http.response.status_code` | `http.response.status_code` |
| `error_class` | `exception.type` | `error.type` |
| `trace_id`, `span_id` | LogRecord `TraceId`, `SpanId` | `trace.id`, `span.id` |
| `http_method`, `route` | `http.request.method`, `http.route` | `http.request.method` |
| `user_agent` | `user_agent.original` | `user_agent.original` |
| `host`, `region` | `host.name`, `cloud.region` | `host.name`, `cloud.region` |
| `namespace`, `pod`, `node` | `k8s.namespace.name`, `k8s.pod.name`, `k8s.node.name` | `orchestrator.namespace`, `orchestrator.resource.name` |
| `session_id`, `target_type`, `target_id`, `effect`, `decision`, `changed_fields`, `job_id`, `attempt_id`, `receipt_id` | none | none, except `user.target.id` for a user target |

`effect`, `decision` and the target have no home in either schema, which is
why the skill keeps its own flat names.
