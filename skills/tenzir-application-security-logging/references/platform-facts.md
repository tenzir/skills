# Platform facts

What common platforms attach to a log record on their own, and what is still
missing afterwards. Use this to know what to look for when settling
[who supplies each fact](../SKILL.md#facts-supplied-from-outside-the-app).
Platform defaults change between versions and configurations, so the stored
record decides.

| Platform | Attaches to each record | Still missing |
|---|---|---|
| Syslog (RFC 5424) | Timestamp, hostname, app name, process ID, severity | Release, environment, a per-run instance. A receiver may cut or drop a message over 2048 bytes, and has to accept only 480. |
| journald | `_HOSTNAME`, `_MACHINE_ID`, `_BOOT_ID`, `_SYSTEMD_UNIT`, `_SYSTEMD_INVOCATION_ID` (one per run of the unit), `_PID`, receive time | Release, environment. Lines over 48 KB are split and a burst above the rate limit is dropped, by default. Every line of a multi-line message on standard output or standard error, such as a stack trace, becomes an entry of its own. |
| Container runtime alone | Timestamp and stream (`stdout` or `stderr`) | Everything else. The container is known only from the file path or a configured log tag. Lines over 16 KB are split, by containerd and by Docker's file drivers, and arrive as parts until a collector joins them. |
| Kubernetes with a collector | Depends on the collector. The OpenTelemetry Collector's `k8sattributes` processor, once configured, adds namespace, pod name and UID, node and `k8s.deployment.name` by default; labels, container name and image need configuration. Fluent Bit's Kubernetes filter adds labels, container name and image by default | Release, unless the image tag or an `app.kubernetes.io/version` label is kept. Environment, unless a namespace or label names it. Without a collector nothing leaves the node. |
| OpenTelemetry SDK | Resource attributes `service.name`, `service.version`, `service.instance.id`, `deployment.environment.name`; trace and span ID | Whatever the resource was not configured with. Of these four, only `service.name` has a default. |
| Cloud logging | AWS CloudWatch: log group and stream. Google Cloud: resource labels such as `service_name`, `revision_name` and `location`, or cluster, namespace, pod and container. Azure Container Apps: app, revision, replica, environment, location and image | Release and environment, unless a name encodes them. |
| Reverse proxy, gateway, mesh | Client address and status in its own access log. Envoy's default format adds a request ID and timing. nginx's default `combined` format has neither, and writes the raw request line with its query string | The join: the app's record needs the proxy's request ID, which nginx supplies only with a custom `log_format` and a forwarded `$request_id`. |

Collectors also change records on the way. Some keep the JSON line as a
string inside a wrapper field until a parser is configured. Some lift fields
such as `time`, `severity` or `message` out of the payload into their own
envelope. Read a stored record to see which names survived.

## Who supplies each fact

For each common field: who else may hold the fact, and what the app does.

| Fact | Who else may hold it | What the app does |
|---|---|---|
| `service`, `environment`, `instance_id` | Syslog and journald name the program and process; a Kubernetes collector adds namespace, pod and labels; a cloud agent adds the resource; an OpenTelemetry resource carries all three | Write them, unless step 2 confirmed a stored field for the same fact. A pod name tells replicas apart and survives a container restart, so `instance_id` stays the field that tells runs apart. |
| `version` | Rarely anyone. An image tag or revision name arrives only where a collector keeps it, and a tag such as `latest` names no release | Write it. The build knows the release. |
| Host, node, pod, region | Syslog and journald add the host; collectors and cloud agents add node, pod, zone and account | Add `host`, and the others where they exist, when nothing stamps them. |
| `time`, `level`, `event_id` | Every transport adds the time it received the line, often a priority, sometimes a record ID of its own | Always write all three. `time` is the moment of the action, and `event_id` is the one ID that survives re-delivery. Keep the transport's time as a second fact; the gap shows delay. |
| `request_id` | A proxy, gateway or tracing library has its own ID for the same request | Always write your own `request_id`. Add `upstream_request_id`, `trace_id` and `span_id` so the records join. |
| `peer_address` | The proxy's access log has the client address | Write what the app observed, and `client_address` when a trusted proxy resolved the caller. |
| `actor_id`, `tenant_id`, `session_id` | A gateway or identity provider verified the token and logged the sign-in | Write them on every record from the verified token. The app's records are the only ones that tie the identity to the action. |
