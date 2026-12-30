---
title: "Apache Iceberg integration"
description: "An open table format for building lakehouses on object storage, with atomic commits, hidden partitioning, and schema evolution."
canonical: https://tenzir.com/product/integrations/iceberg
source: https://tenzir.com/product/integrations/iceberg.md
section: "Integrations"
---

# Apache Iceberg integration

> An open table format for building lakehouses on object storage, with atomic commits, hidden partitioning, and schema evolution.

[Apache Iceberg](https://iceberg.apache.org) is an open table format for analytic datasets on object storage. Tables live as Parquet files plus metadata, coordinated through a catalog, and any Iceberg-aware engine such as Spark, Trino, DuckDB, or Snowflake can query them. Tenzir writes events into Iceberg tables with [`to_iceberg`](../reference/operators/to_iceberg.md) and reads them back with [`from_iceberg`](../reference/operators/from_iceberg.md), connecting pipelines directly to both sides of your lakehouse.

Tenzir connects to an Iceberg REST catalog and handles the full write path: it creates missing tables from the shape of the first arriving events, evolves the table schema as new fields appear in the stream, writes Zstandard-compressed Parquet data files with per-column metrics, and commits them as atomic snapshots. Tables partition through Iceberg’s hidden partitioning, so recommendations like partitioning OCSF events by `class_uid` and `day(time)` need no helper columns. Both operators support tables backed by Amazon S3 and S3-compatible stores (`s3://`, `s3a://`, `s3n://`, `oss://`), Google Cloud Storage (`gs://`), Azure Blob Storage and ADLS Gen2 (`abfs://`, `abfss://`, `az://`, and Azure HTTPS Blob or DFS URLs), and local filesystems (`file://`), including catalog-vended storage credentials.

## Examples

### Build an OCSF lakehouse

Map events to [OCSF](https://schema.ocsf.io) upstream, cast them with [`ocsf_cast`](../reference/functions/ocsf_cast.md), and let [`to_iceberg`](../reference/operators/to_iceberg.md) create and maintain a single wide table:

```tql
subscribe "ocsf"
this = ocsf_cast(this)
to_iceberg "security.ocsf",
  catalog="https://catalog.example.com",
  partition_by=[class_uid, day(time)]
```

New OCSF classes appearing in the stream widen the table with a metadata-only schema update; no name mappings or manual `ALTER TABLE` steps required.

### Write to MinIO or another S3-compatible store

```tql
subscribe "events"
to_iceberg "lake.events",
  catalog="http://localhost:8181",
  s3_endpoint="http://localhost:9000",
  aws_iam={access_key_id: "minioadmin", secret_access_key: "minioadmin"}
```

### Append to a table managed outside of Tenzir

```tql
subscribe "events"
to_iceberg "lake.events",
  catalog="https://catalog.example.com",
  mode="append",
  token=secret("CATALOG_TOKEN")
```

Existing tables keep their own partition spec and schema governance; Tenzir appends and evolves within what the table allows.

### Query an Iceberg table

Filter, project, and cap results with [`from_iceberg`](../reference/operators/from_iceberg.md); Tenzir prunes manifests and data files using Iceberg partition and column metrics while evaluating exact TQL predicates locally:

```tql
from_iceberg "security.ocsf",
  catalog="https://catalog.example.com",
  token=secret("CATALOG_TOKEN")
where class_uid == 1001 and time >= 2026-07-01
select time, src_endpoint, dst_endpoint
head 100
```

## See Also

* [`from_iceberg`](../reference/operators/from_iceberg.md)
* [`to_iceberg`](../reference/operators/to_iceberg.md)
* [AWS Glue](amazon/glue.md)
* [Cloud Lakehouse](google/cloud-lakehouse.md)
* [Send to destinations](../guides/route/send-to-destinations.md)
