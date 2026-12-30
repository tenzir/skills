---
title: "Grafana Loki integration"
description: "Query and stream live Grafana Loki clusters, read Loki 4 object-storage archives directly, and push logs via Loki's HTTP Push API."
canonical: https://tenzir.com/product/integrations/grafana-loki
source: https://tenzir.com/product/integrations/grafana-loki.md
section: "Integrations"
---

# Grafana Loki integration

> Query and stream live Grafana Loki clusters, read Loki 4 object-storage archives directly, and push logs via Loki's HTTP Push API.

[Grafana Loki](https://grafana.com/oss/loki/) is a horizontally scalable log aggregation system inspired by Prometheus. Tenzir integrates with Loki across live clusters, cold archives, and log ingestion:

* **Query and stream live clusters** over HTTP (`/loki/api/v1/query_range` and `/loki/api/v1/query`) with [`from_loki`](../reference/operators/from_loki.md), supporting LogQL pushdown, categorized JSON labels and structured metadata, automatic pagination, federated multi-tenant queries, metric queries, and continuous live polling.
* **Read Loki 4 archives directly** from object storage (`s3://`, `gs://`, `az://`, `abfs://`, `abfss://`, and Azure HTTPS endpoints) or local filesystems with [`from_loki_storage`](../reference/operators/from_loki_storage.md), strictly read-only and without running a Loki server.
* **Push live logs** to Loki’s HTTP Push API (`/loki/api/v1/push`) with [`to_loki`](../reference/operators/to_loki.md), supporting Snappy-compressed protobuf, gzip-compressed JSON, structured metadata, and multi-tenant fan-out.

## Query and stream logs from Grafana Loki

Use [`from_loki`](../reference/operators/from_loki.md) to run range queries, instant queries, or continuous live polling against a Loki 4 or Grafana Cloud Logs server. Downstream [`where`](../reference/operators/where.md) filters on `labels`, `line`, `timestamp`, and `tenant`, along with trailing [`head`](../reference/operators/head.md) limits, transpile directly into LogQL selectors, line filters, time bounds, and `X-Scope-OrgID` headers:

```tql
from_loki "https://loki.example.com",
  headers={Authorization: "Bearer " + secret("loki-token")}
where tenant == "prod-eu" and labels.app == "nginx" and "error" in line
where timestamp >= 2026-11-01T10:00:00Z and timestamp < 2026-11-01T11:00:00Z
head 100
```

Set `live=true` to stream new log entries continuously with bounded arrival lateness (`delay`, default `5s`) and automatic pagination, or pass a LogQL metric expression in `query=` with `step=` (or `time=` for instant queries). See our [LogQL optimizations reference](https://tenzir.com/docs/reference/optimizations/logql) for exact transpilation rules and semantic details.

## Send logs to Grafana Loki

Use [`to_loki`](../reference/operators/to_loki.md) to batch and push events to a Loki cluster or Grafana Cloud Logs endpoint. The operator defaults to Snappy-compressed protobuf, appends `/loki/api/v1/push` when you pass a base URL, sorts entries per stream by ascending timestamp, and serializes in-flight requests per tenant so retries never reorder a tenant’s streams.

```tql
from_kafka "app-logs" {
  read_json
}
to_loki "https://loki.example.com",
  labels={app: service, env: environment},
  line=this,
  timestamp=ts,
  structured_metadata={trace_id: trace_id},
  tenant=org_id,
  headers={Authorization: "Bearer " + secret("loki-token")}
```

Store authentication tokens and sensitive URLs as [secrets](https://tenzir.com/docs/explanations/secrets). If your downstream receiver only accepts JSON, pass `encoding="json"` (gzip-compressed by default).

## Read Grafana Loki 4 archives directly

Use [`from_loki_storage`](../reference/operators/from_loki_storage.md) to query archived Loki 4 TSDB indexes and MemChunk objects straight from object storage or local disk. Because `from_loki_storage` is strictly read-only and requires no running Loki server, you can investigate historical logs, audit delete requests, or rehydrate specific slices without spinning up query infrastructure.

```tql
from_loki_storage "s3://loki-prod-archive",
  index_cache="/var/cache/tenzir/loki-tsdb"
where timestamp >= 2026-11-01T10:00:00Z and timestamp < 2026-11-01T11:00:00Z
where tenant == "prod-eu" and labels.app == "nginx"
select timestamp, labels, line, structured_metadata
head 100
```

Downstream [`where`](../reference/operators/where.md) predicates on `timestamp`, `tenant`, and `labels.<k>` push down into TSDB period discovery, posting lookups, and chunk pruning, while exact TQL semantics remain intact. Use `mode="inventory"` to inspect tenants, periods, and chunk counts without decoding payloads, or `mode="delete_requests"` and `deletes="annotate"` to audit Loki delete requests during incident response.

## Grafana and observability ecosystem

Pair Grafana Loki with Tenzir’s other observability integrations when routing the full telemetry stack:

* Send metrics to Prometheus, Grafana Mimir, Cortex, or Thanos with [Prometheus](prometheus.md) (`to_prometheus`).
* Collect or forward OTLP logs, metrics, and traces with [OpenTelemetry](opentelemetry.md).

## See also

* [`from_loki`](../reference/operators/from_loki.md)
* [`from_loki_storage`](../reference/operators/from_loki_storage.md)
* [`to_loki`](../reference/operators/to_loki.md)
* [LogQL](../reference/optimizations/logql.md)
* [Push queries to data stores](../guides/search/push-queries-to-data-stores.md)
* [Query open archives in place](../guides/search/query-open-archives-in-place.md)
* [Send to destinations](../guides/route/send-to-destinations.md)
* [Secrets](../explanations/secrets.md)
