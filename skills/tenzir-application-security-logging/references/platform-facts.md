# Platform facts

What common platforms attach to a log record on their own, and what is still
missing afterwards. Use this to know what to look for when settling
[who supplies each fact](../SKILL.md#facts-supplied-from-outside-the-app).
Platform defaults change between versions and configurations, so the stored
record decides.

| Platform | Attaches to each record | Still missing |
|---|---|---|
| Syslog (RFC 5424) | Timestamp, hostname, app name, process ID, severity | Release, environment, a per-run instance. Receivers may truncate messages over 2048 bytes. |
| journald | `_HOSTNAME`, `_MACHINE_ID`, `_BOOT_ID`, `_SYSTEMD_UNIT`, `_SYSTEMD_INVOCATION_ID` (one per run of the unit), `_PID`, receive time | Release, environment. Lines over 48 KB are split and a burst above the rate limit is dropped, by default. Every line of a multi-line message, such as a stack trace, becomes an entry of its own. |
| Container runtime alone | Timestamp and stream (`stdout` or `stderr`) | Everything else. The container is known only from the file path or a configured log tag. |
| Kubernetes with a collector | Namespace, pod name and UID, container name, node, pod labels, image. The OpenTelemetry Collector adds `k8s.deployment.name` by default | Release, unless the image tag or an `app.kubernetes.io/version` label is kept. Environment, unless a namespace or label names it. Without a collector nothing leaves the node. |
| OpenTelemetry SDK | Resource attributes `service.name`, `service.version`, `service.instance.id`, `deployment.environment.name`; trace and span ID | Whatever the resource was not configured with. Only `service.name` has a default. |
| Cloud logging | AWS CloudWatch: log group and stream. Google Cloud: resource labels such as `service_name`, `revision_name` and `location`, or cluster, namespace, pod and container. Azure Container Apps: app, revision, replica, environment and location | Release and environment, unless a name encodes them. |
| Reverse proxy, gateway, mesh | Client address, its own request ID, status and timing, in its own access log | The join: the app's record needs the proxy's request ID. |

Collectors also change records on the way. Some keep the JSON line as a
string inside a wrapper field until a parser is configured. Some lift fields
such as `time`, `severity` or `message` out of the payload into their own
envelope. Read a stored record to see which names survived.
