---
title: Application security logging guidance
type: feature
authors:
  - zedoraps
prs:
  - 52
created: 2026-12-06T23:11:37.605462Z
---

Use `tenzir-application-security-logging` while building an application to log what a security investigation needs. The skill defines a common set of fields for every record, lists the events worth logging, says what stays out of logs, and includes a catalog with the fields for each event type, such as sign-in, role changes and sensitive reads. It also covers facts that the platform around the app may already supply, such as the host, the workload or a proxy's request ID: the app writes each fact itself unless a stored record shows it arriving. To check an app that already exists, the skill has a review procedure with checks to run and a report format. Further references hold the tests for the records, a comparison with OWASP, NIST and PCI DSS guidance that includes the field names in OpenTelemetry and ECS, and an optional mapping to OCSF.
