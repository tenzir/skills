---
title: "Axiom integration"
description: "Ingest events into Axiom datasets and query them with APL transpilation."
canonical: https://tenzir.com/product/integrations/axiom
source: https://tenzir.com/product/integrations/axiom.md
section: "Integrations"
---

# Axiom integration

> Ingest events into Axiom datasets and query them with APL transpilation.

[Axiom](https://axiom.co) is a serverless log management and observability platform built around columnar datasets and the Axiom Processing Language (APL). Tenzir integrates bidirectionally with Axiom through its regional edge APIs, so you can normalize and stream events into Axiom with [`to_axiom`](../reference/operators/to_axiom.md) and run federated queries back out with [`from_axiom`](../reference/operators/from_axiom.md).

## Authentication and endpoints

Create an Advanced API token (`xaat-`) in Axiom with dataset-level capabilities:

* **`ingest:create`** on target datasets for [`to_axiom`](../reference/operators/to_axiom.md) (Basic API tokens also support ingest).
* **`query:read`** on target datasets for [`from_axiom`](../reference/operators/from_axiom.md).

Store the token in Tenzir’s secret store (for example, `secret("axiom_token")`). API tokens do not require an `X-Axiom-Org-Id` header. Personal Access Tokens (`xapt-`) are rejected by Axiom’s edge ingest endpoint.

Both operators default to Axiom’s US East 1 edge deployment (`https://us-east-1.aws.edge.axiom.co`). Set `endpoint` to another regional edge URL such as `https://eu-central-1.aws.edge.axiom.co` when targeting datasets in another region.

## Send events to Axiom

Use [`to_axiom`](../reference/operators/to_axiom.md) to stream gzip-compressed NDJSON batches into an existing Axiom dataset:

```tql
from_file "http-logs.ndjson"
to_axiom "http-logs",
  token=secret("axiom_token"),
  timestamp_field="time",
  labels={env: "prod"}
```

Pass `timestamp_field` when your events store their timestamp outside `_time` (along with `timestamp_format` for non-RFC3339 layouts) and `labels` to attach batch-wide fields via `X-Axiom-Event-Labels`. Batches flush every 10,000 events, 4 MiB uncompressed, or `batch_timeout` (default `5s`). The operator inspects every HTTP `200` ingest response and emits warnings if Axiom rejects individual events (for example, timestamps earlier than 1970 or more than 24 hours in the future) or drops excess fields beyond the dataset’s column limit.

Axiom flattens nested JSON objects into dotted top-level fields on ingest, so a nested `{geo: {country: "DE"}}` record comes back as `this["geo.country"]` when queried.

## Query events from Axiom

Use [`from_axiom`](../reference/operators/from_axiom.md) to query a dataset or run a raw APL query. Eligible operators directly after `from_axiom` ([`where`](../reference/operators/where.md), [`select`](../reference/operators/select.md),

[`drop`](../reference/operators/drop.md), [`summarize`](../reference/operators/summarize.md), [`sort`](../reference/operators/sort.md), and [`head`](../reference/operators/head.md)) transpile into APL and execute inside Axiom before results cross the network:

```tql
from_axiom "http-logs",
  token=secret("axiom_token"),
  start=2026-11-21T00:00:00Z,
  end=2026-11-22T00:00:00Z
where status >= 400 and uri.starts_with("/api/")
bucket = _time.floor(5min)
summarize bucket, method, errors = count(), unique_ips = count_distinct(src_ip)
sort -errors, bucket, method
head 10
```

Tenzir compiles that pipeline into a single APL query, including a two-stage exact `summarize` for `count_distinct`, and arranges the returned columns back into TQL fields. Pass `pushdown=false` to evaluate downstream operators locally in Tenzir instead.

Our [Axiom optimization reference](https://tenzir.com/docs/reference/optimizations/axiom) lists every transpiled function, aggregation, and APL semantic difference, and our [transpilation explanation](https://tenzir.com/docs/explanations/transpilation) covers how Tenzir plans remote versus local execution.

## See also

* [`from_axiom`](../reference/operators/from_axiom.md)
* [`to_axiom`](../reference/operators/to_axiom.md)
* [Axiom](../reference/optimizations/axiom.md)
* [Transpilation](../explanations/transpilation.md)
