---
title: "Databricks integration"
description: "Load normalized security events into Delta tables in Databricks Unity Catalog."
canonical: https://tenzir.com/product/integrations/databricks
source: https://tenzir.com/product/integrations/databricks.md
section: "Integrations"
---

# Databricks integration

> Load normalized security events into Delta tables in Databricks Unity Catalog.

[Databricks](https://www.databricks.com) is a data and AI platform that stores data as Delta tables in an open lakehouse and governs it with Unity Catalog. Use Tenzir to collect, parse, and normalize security events, for example to OCSF, and load them into Databricks with [`to_databricks`](https://tenzir.com/docs/reference/operators/to_databricks.md), so that your analysts and detection engineers query clean, typed tables instead of raw logs.

The operator stages events as Parquet files in a Unity Catalog volume and loads them with `COPY INTO` on a SQL warehouse. It creates a missing Delta table, adds columns for new fields, and skips files it already loaded on retries.

## Prepare Databricks

The operator needs a volume for staging files, a SQL warehouse to load them, and a principal that may use both.

1. Create a service principal as the Databricks guide on [OAuth machine-to-machine authentication](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m) describes, and generate an OAuth secret for it. Alternatively, create a [personal access token](https://docs.databricks.com/aws/en/dev-tools/auth/pat).

2. Create a volume for staging files, for example `security.ocsf.staging`:

   ```sql
   CREATE VOLUME security.ocsf.staging;
   ```

3. Grant the principal access to the schema, the volume, and a SQL warehouse. For a service principal, replace `<application-id>` with its [application ID](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-principal) and keep the backticks. Use the same ID for OAuth `client_id`.

   ```sql
   GRANT USE CATALOG ON CATALOG security TO `<application-id>`;
   GRANT USE SCHEMA ON SCHEMA security.ocsf TO `<application-id>`;
   GRANT READ VOLUME, WRITE VOLUME ON VOLUME security.ocsf.staging TO `<application-id>`;
   ```

   If the destination table exists, grant access to it:

   ```sql
   GRANT SELECT, MODIFY ON TABLE security.ocsf.events TO `<application-id>`;
   ```

   Only grant creation privileges if the operator needs to create the table:

   ```sql
   GRANT CREATE TABLE ON SCHEMA security.ocsf TO `<application-id>`;
   ```

   Then give the principal the `CAN USE` permission on the warehouse in its permission settings, and note the ID of the warehouse from its connection details.

4. Store the client ID and the OAuth secret as [secrets](https://tenzir.com/docs/explanations/secrets) named `databricks-client-id` and `databricks-client-secret`, so that the pipeline doesn’t contain them in plain text.

If you want to [cluster or partition the table](https://tenzir.com/docs/reference/operators/to_databricks#table-layout), create it in Databricks before sending events.

## Send events

Pass the table, the workspace URL, the warehouse, the volume, and the credentials to [`to_databricks`](https://tenzir.com/docs/reference/operators/to_databricks.md):

```tql
subscribe "ocsf"
to_databricks "security.ocsf.events",
  workspace="https://dbc-a1b2c3d4-e5f6.cloud.databricks.com",
  warehouse_id="abcdef0123456789",
  volume="/Volumes/security/ocsf/staging",
  client_id=secret("databricks-client-id"),
  client_secret=secret("databricks-client-secret")
```

The first load creates the table if needed. Later loads append rows and add columns for new fields, even after a restart. Existing columns stay in place. Check the info log for table creation and schema changes that the operator observes through Unity Catalog. Records become `STRUCT` columns and lists become `ARRAY` columns, so nested OCSF objects stay queryable with dot notation in Databricks SQL.

## Balance freshness against cost

Every batch runs a statement on the SQL warehouse, and the warehouse costs money while it runs. By default, the operator starts a load when it has buffered 128 MiB of events or after 5 minutes, whichever comes first. Frequent loads can keep the warehouse running. Raise `batch_timeout` above the auto-stop delay to give the warehouse time to stop between loads, or lower it for fresher data.

```tql
subscribe "ocsf"
to_databricks "security.ocsf.events",
  workspace="https://dbc-a1b2c3d4-e5f6.cloud.databricks.com",
  warehouse_id="abcdef0123456789",
  volume="/Volumes/security/ocsf/staging",
  client_id=secret("databricks-client-id"),
  client_secret=secret("databricks-client-secret"),
  max_batch_bytes=128Mi,
  batch_timeout=30min
```

A serverless warehouse starts within seconds and can stop after a few idle minutes. The [cost and latency](https://tenzir.com/docs/reference/operators/to_databricks#cost-and-latency) section of the operator reference explains how your event rate affects batching.

## Keep column types stable

An incompatible field type, such as a string for a `BIGINT` column, stops the pipeline. Normalize events upstream, for example with our OCSF packages, so that every field keeps its type. The [`to_databricks`](https://tenzir.com/docs/reference/operators/to_databricks.md) reference lists how [Tenzir types map to Delta types](https://tenzir.com/docs/reference/operators/to_databricks#types).

Unsigned integers use `DECIMAL(20,0)`. Check existing `BIGINT` columns before sending unsigned counters. For failed loads, follow the [batch recovery steps](https://tenzir.com/docs/reference/operators/to_databricks#recover-a-failed-batch) before replaying any events.

## See also

* [Secrets](../explanations/secrets.md)
