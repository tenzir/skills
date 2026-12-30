---
title: "Snowflake integration"
description: "Store, analyze, and share structured and semi-structured data with a cloud-based warehouse."
canonical: https://tenzir.com/product/integrations/snowflake
source: https://tenzir.com/product/integrations/snowflake.md
section: "Integrations"
---

# Snowflake integration

> Store, analyze, and share structured and semi-structured data with a cloud-based warehouse.

[Snowflake](https://snowflake.com) is a multi-cloud data warehouse. Tenzir can send events from a pipeline to [Snowflake databases](https://docs.snowflake.com/en/sql-reference/ddl-database).

Use the [`to_snowflake`](../reference/operators/to_snowflake.md) output operator at the end of a pipeline to send events to a specific table.

Tenzir uploads compressed files to a temporary Snowflake stage over HTTPS and loads them into the table with `COPY INTO`. To load files concurrently, wrap the sink in [`parallel`](../reference/operators/parallel.md).

You can use the operator with the static Linux binary and the Docker images. If you select plugins explicitly, use `to_snowflake` in your plugin list. Earlier versions called the plugin `snowflake`.

## Examples

### Send data to a Snowflake database

```tql
from {foo: 42, bar: true}
to_snowflake \
  account_identifier="asldyuf-xgb47555",
  user_name="tenzir_user",
  password=secret("SNOWFLAKE_PASSWORD"),
  database="MY_DB",
  schema="MY_SCHEMA",
  table="TENZIR"
```
