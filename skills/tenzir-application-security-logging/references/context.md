# Evidence and metadata contract

[Field ownership](#assign-ownership-before-writing-logs) · [Infrastructure](#infrastructure-identity) · [Classification](#classification-and-assessment) · [Kubernetes](#minimal-kubernetes-wiring)

Apply this to every event family, including background work and events with no human actor. These are recommended application defaults. Schema requirements come from the pinned class, active profiles and nested constraints. A supported profile is a possibility. Check actual profile selection, required fields and consumer semantics. Native names below use OTel conventions where available. Other descriptions are design choices.

## Assign ownership before writing logs

| Lifetime | Capture and authority | Emission |
|---|---|---|
| Build | CI supplies service release, source revision and immutable artifact digest. Verify with deployment inventory or provenance. Mutable image tags and Git branches are weak evidence. | Bind once from an allowlisted manifest. Preserve missing or conflicting evidence. |
| Deployment | Operator supplies service.namespace, service.name, deployment.environment.name, deployment revision, region, owner reference and relevant config or policy version. | Bind to resource. Use an immutable versioned snapshot for changing config. Never dump environment or flags. |
| Running instance | Runtime supplies service.instance.id unique within namespace/name across environments. Prefer a random UUID per independently emitting worker after fork. Record process start, PID and separate run ID if service instance can survive a process restart. | Rebind on restart, fork or snapshot restore. Keep stable across events, retries of the same record and log rotation. |
| Operation | Trusted request, message or job boundary supplies request, operation, attempt, parent, tenant, verified actor, delegated service, client, policy and resource. | Scope to this operation. Clear between requests and workers. Recheck identity and source at every stage. |
| Observation | Emitter supplies event ID, event name, native contract version, UTC occurrence time, stage, outcome, safe reason, actual effect and known severity. | Fresh ID per distinct observation. Replay delivery with the same ID. Keep trace and local span when valid, even if spans are unsampled. |
| Collection and assessment | Receiver adds observation time, pipeline version, origin of enrichment and delivery status. Detector adds assessment time, evidence references and model/rule version. | Preserve original facts. Never replace app host, version or occurrence time with collector values. |

For JSON Lines attach the small stable resource block with a bound logger to every record. For OTLP attach the resource to each group of log records. Verify flattening and export preserve it. Large SBOMs, deployment descriptions and provenance belong in protected versioned inventory accessible by digest with retention at least as long as the events. A startup-only record is insufficient. Test one late record after discarding startup and after rollback. Keep fast-changing values on the event. Do not put tenant, user, URL or request ID on a global resource. Avoid high-cardinality metric labels.

Keep metadata.version for OCSF schema version. metadata.product identifies the reporting product and its version. application.version is the affected application's semantic version where the class supports application. Preserve arbitrary build strings separately. A supervisor may report a different product and release from the application. Keep native event contract, mapper, instrumentation scope, SDK and policy versions distinct. metadata.original_event_uid preserves the source ID. metadata.uid identifies the normalized event. Preserve native context in a documented extension or allowed unmapped fields when no honest target exists. Never invent top-level attributes.

## Infrastructure identity

| Environment | Preferred source and lifetime | Pitfall and fallback |
|---|---|---|
| Physical host | Provisioned asset UID plus actual host.name and inventory scope. Validate uniqueness across clones and reinstallation. | Hostnames, IPs, MACs and PIDs can repeat. Avoid exporting raw machine-id. Prefer a managed opaque ID or purpose-specific keyed derivation with key version. |
| VM | Provider control plane or trusted agent supplies instance ID plus provider, account/project, region and zone as relevant. A device UID can be a separately scoped asset ID. | Reboot can keep VM ID. Replacement may reuse name. Avoid privileged probes or ad hoc metadata-service calls merely to fill fields. |
| Container | Runtime container ID, name and deployed image digest, with separately verified host or VM context. | In-container hostname often names the container. A tag does not identify bytes. |
| Kubernetes | Downward API supplies metadata.uid, metadata.name, metadata.namespace and spec.nodeName. Enrich cluster UID, node UID, owner workload, container ID, restart count and image digest through a trusted agent with least-privilege access. | A pod can restart containers without changing UID. Replicas share deployment names. Node name is a Kubernetes reference, not automatically a host DNS name. Pod name, IP and gateway peer are unsafe join keys alone. |
| Serverless | Function resource, revision, region, execution environment ID if exposed and per-invocation ID. | Warm invocations share an environment. No host required. Handle frozen or cloned execution contexts. |
| Browser/mobile | Approved app build and short-lived instance context if justified. Verify account and action at the server. | Treat client telemetry as asserted. Avoid fingerprinting, stable hardware identifiers and inferred host identities. |

device.hostname is the actual device hostname. device.uid identifies that device. device.instance_uid identifies a VM instance. Never place a pod UID, worker ID or request ID there. For 6002 the Host profile recommends device. If present it needs type_id and at least one allowed identifier. Use type_id 0 only for unknown type with a real identifier. Without an identifier omit device and report the evidence gap. A required but unavailable value blocks that mapping. Where device.container applies, enable the relevant profiles and check parent constraints. container.uid is the full runtime container ID, container.pod_uuid the pod UUID. Pod UUID alone does not satisfy the container name-or-UID constraint. Keep Kubernetes fields natively if parents cannot be populated honestly. Cloud requires provider when populated.

Associate by authenticated workload or trusted log-file/runtime binding and cluster plus pod UID and container identity at occurrence time. A client-supplied pod UID is only a claim. Reject cross-tenant conflicts, stale inventory and ambiguous matches. Never silently substitute the collector's resource. Keep source, lookup time, effective interval and unresolved reason. Limit label and annotation extraction to an allowlist.

## Network provenance
Apply the [network attribution guide](network.md) to distinguish the connection from the logical request.

Record socket peer and port before middleware rewrites, separately from resolved client and resolution method, trust decision and proxy policy version. With OTel use network.peer.address and client.address according to the observation. Define what src_endpoint means for the chosen OCSF class and vantage point. http_request.x_forwarded_for is an optional array of IP addresses. It does not attest their authenticity.

Default to no trusted proxy. Ignore forwarding headers on direct or untrusted paths. Record the observed peer and leave the upstream origin unknown where appropriate. For a known proxy, restrict ingress, verify the hop and configure it to strip or overwrite client-supplied forwarding data. Choose one authoritative header family per route. Use the framework's vetted parser and explicit trusted proxy addresses or authenticated infrastructure. For append-style XFF walk from the socket through the chain right to left, stopping at the nearest untrusted hop. This is the furthest attributable source, which may itself be a proxy. Never trust the leftmost value, all private networks or a fixed hop count across variable routes.

Bound bytes and hops. Handle IPv6, IPv4-mapped addresses, duplicate or conflicting headers, absent values and malformed tokens according to an explicit policy. RFC Forwarded has different syntax, including obfuscated values. Do not parse it as XFF. On ambiguity preserve peer and a bounded reason, without guessing. Apply equivalent trust to forwarded host, scheme, port, authenticated-user headers, PROXY protocol and vendor-specific headers. Exclude raw chains by default. IP, geolocation and user agent do not prove identity. Treat trace headers, baggage and caller request IDs as untrusted. Reuse a trusted server-side reference when correlation is needed. Generate one only if none exists.

## Classification and assessment

| Dimension | Rule |
|---|---|
| Outcome and effect | State what succeeded or failed at this stage. A policy denial can be successful enforcement. Keep decision, attempted action, committed effect, receipt, rollback and uncertainty distinct. Preserve protocol status independently. |
| Log verbosity | Keep source level and OTel SeverityText/SeverityNumber. Never cast their numbers to OCSF. Use independent delivery and retention rules for audit events. |
| Event severity | OCSF severity_id is required. Use documented, versioned impact criteria and retain native severity. 0 unknown, 1 informational, 2 low, 3 medium, 4 high, 5 critical, 6 fatal, 99 other. Preserve source wording for Other. Missing assessment differs from known routine activity. |
| Risk | Optional assessment for a stated subject, scope and time window. Preserve source, score, scale, direction, thresholds, model version, factors, timestamp and expiry. No universal 0–100 scale. Never manufacture a score from HTTP status, exception level or MITRE ATT&CK® association. |
| Confidence | Keep detector confidence distinct from source trust, completeness, likelihood and severity. Document scale and evidence. Avoid invented probabilities. |
| Priority and alert | Operational routing, urgency and actual notification are separate. Record rule version, suppression, deduplication, delivery and acknowledgement independently. |

OCSF risk_level_id 0 means Info. Omit absent risk. On ordinary 6002 events risk and confidence are scoped to security_control. Detection Finding 2004 has its own risk fields. Check the class before mapping. Keep fractional or incompatible scores native unless an approved transformation preserves meaning. Preserve the original event and link later assessments. A routine export can be informational while a separately evaluated pattern of exports merits investigation. A failed dependency can be high impact without evidence of malicious activity.

## Additional checks for every review

- Time and ordering. Occurrence versus receipt, skew, clock uncertainty, monotonic duration, sequence scope and missing or duplicate records.
- Authority. Identity issuer, tenant and subject scope, impersonation, workload versus human, claimed versus verified target, delegated grants and approval chain.
- Data and business impact. Sensitivity, count, volume, destination, safe change summary, reason, policy revision, partial success and compensating action.
- Context changes. Feature flag or policy revision, migrations, rolling deployments, resource conflicts and stale collector cache. Keep only approved identifiers.
- Privacy. Field purpose, access, residency, retention, keyed pseudonym scope and rotation. Remove credentials, message bodies and raw arbitrary payloads before any sink.
- Evidence integrity. Authenticated producer, bounded values, injection resistance, truncation, redaction and tamper evidence where required. Distinguish absence, redaction, unknown and inapplicability.
- Delivery. Buffer exhaustion, outages, retry, duplicate replay, exception paths, sampling, shutdown flush, independent loss telemetry and recovery. Verify at the retained destination.
- Application-specific gaps. Follow routes, permission guards, database commits, queues, integrations, admin controls and background tasks beyond the supplied scenario list.

## Minimal Kubernetes wiring

Add these entries under the application container. Read them during resource initialization. These environment variable names are an example contract. They require explicit wiring to logger or SDK attributes.

    env:
      - name: POD_UID
        valueFrom:
          fieldRef: {fieldPath: metadata.uid}
      - name: POD_NAMESPACE
        valueFrom:
          fieldRef: {fieldPath: metadata.namespace}
      - name: NODE_NAME
        valueFrom:
          fieldRef: {fieldPath: spec.nodeName}

Inject the deployed release from a build manifest. Compare it with inventory. Generate the run ID inside the worker. A rollout label is mutable and may disagree with the binary. Test resource merge precedence in the actual SDK and collector.

## Optional OCSF worksheet

See the [inspection tools](ocsf-contract.md#inspect-the-target-schema) for prerequisites and version selection.

    python scripts/worksheet.py 6002 start --profile host --profile container --expand application --expand device.container

Every row starts unverified. Regenerate with additional dotted paths for any included object marked unexpanded. Requirements are conditional on the parent being present. Check narrative constraints and class-specific overrides in the pinned schema. Add native-only rows for evidence such as run ID, provenance, proxy policy, risk model and config revision. Group irrelevant fields with reasons. Escalate missing critical evidence, unresolved trust, unexpanded selected objects and untested delivery. This worksheet does not perform conformance validation.

## Primary references

- [OTel service](https://opentelemetry.io/docs/specs/semconv/resource/service/)
- [OTel host](https://opentelemetry.io/docs/specs/semconv/resource/host/)
- [OTel Kubernetes](https://opentelemetry.io/docs/specs/semconv/resource/k8s/)
- [Kubernetes Downward API](https://kubernetes.io/docs/concepts/workloads/pods/downward-api/)
- [Collector Kubernetes attributes](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/k8sattributesprocessor/README.md)
- [OTel log data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/)
- [systemd machine identity](https://www.freedesktop.org/software/systemd/man/latest/machine-id.html)
- [OTel deployment](https://opentelemetry.io/docs/specs/semconv/resource/deployment-environment/)
- [OTel functions](https://opentelemetry.io/docs/specs/semconv/resource/faas/)
- [SLSA build provenance](https://slsa.dev/spec/v1.2/build-provenance)
- [OWASP logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [W3C trace context](https://www.w3.org/TR/trace-context/)
- [Kubernetes names and UIDs](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/)
- [OCI annotations](https://github.com/opencontainers/image-spec/blob/main/annotations.md)
- [OTel resource SDK](https://opentelemetry.io/docs/specs/otel/resource/sdk/)
- [RFC 7239](https://www.rfc-editor.org/rfc/rfc7239.html)
- [Express proxy trust](https://expressjs.com/en/guide/behind-proxies.html)
- [OTel HTTP](https://opentelemetry.io/docs/specs/semconv/http/http-spans/)
- [NIST risk assessment](https://csrc.nist.gov/pubs/sp/800/30/r1/final)
