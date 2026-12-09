---
title: "to_clickhouse"
canonical: https://tenzir.com/docs/reference/operators/to_clickhouse
source: https://tenzir.com/docs/reference/operators/to_clickhouse.md
section: "Docs"
---

# to_clickhouse

> Sends events to an existing ClickHouse table.

Sends events to an existing ClickHouse table.

```tql
to_clickhouse [table=string,
               uri=string, host=string, port=int, user=string, password=string,
               max_batch_rows=int, batch_timeout=duration, compress=bool,
               tls=bool|record]
```

## Catch-all columns

In an existing table, mark one writable, top-level `JSON` column with `COMMENT 'tenzir:catch_all'` to collect fields that do not map to other columns. The catch-all column must be a `JSON` column without a default expression. It may set `max_dynamic_paths` and `max_dynamic_types`, but not typed paths or `SKIP` clauses, and its name must not contain dots.

Our [ClickHouse integration guide](https://tenzir.com/product/integrations/clickhouse.md#catch-all-columns) covers table setup, OCSF examples, type and JSON behavior, restrictions, and schema changes.

## Description

### `table = string`

The name of the table you want to write to.

This can be a dynamic expression, allowing you to automatically write to different tables based on the data.

The `<database>.<table>` notation can be used to also specify a table. If no `<database>` is provided, Tenzir writes to the database selected by the URI, if any, or the server default.

The table and its database must already exist. Create them in ClickHouse ahead of time, for example by running a `CREATE TABLE` statement with [`from_clickhouse`](from_clickhouse.md).

### `uri = string (optional)`

A ClickHouse connection URI in the format:

```text
clickhouse://[user[:password]@]host[:port][/database]
```

When present, the URI supplies the connection endpoint and optionally the current database.

If the URI includes `/database` and `table` is unqualified, Tenzir writes to that database.

Use `tls` separately to control TLS.

### `host = string (optional)`

The hostname for the ClickHouse server.

Defaults to `"localhost"`.

Mutually exclusive with `uri`.

### `port = int (optional)`

The port for the ClickHouse server.

Defaults to `9000` without TLS and `9440` with TLS.

Mutually exclusive with `uri`.

### `user = string (optional)`

The user to use for authentication.

Defaults to `"default"`.

Mutually exclusive with `uri`.

### `password = string (optional)`

The password for the given user.

Defaults to `""`.

Mutually exclusive with `uri`.

### `max_batch_rows = int (optional)`

The operator accumulates incoming events per target table and flushes its buffer when it reaches this many rows or `batch_timeout` elapses. It also flushes remaining events when the pipeline finishes or checkpoints. Batching combines small groups of events into larger inserts.

Defaults to `8192`.

### `batch_timeout = duration (optional)`

The time after which the operator flushes a table’s buffered events, even if the buffer has not reached `max_batch_rows`. Queued writes and backpressure can delay insertion beyond this timeout.

Defaults to `1s`.

### `compress = bool (optional)`

Whether to compress the inserted data with ZSTD. ClickHouse decompresses it transparently, so compression reduces network traffic at a moderate CPU cost.

Defaults to `true`.

### `tls = record (optional)`

TLS configuration. Provide an empty record (`tls={}`) to enable TLS with defaults or set fields to customize it.

```tql
{
  skip_peer_verification: bool, // skip certificate verification.
  cacert: string,               // CA bundle to verify peers.
  certfile: string,             // client certificate to present.
  keyfile: string,              // private key for the client certificate.
  min_version: string,          // minimum TLS version (`"1.0"`, `"1.1"`, `"1.2"`, "1.3"`).
  ciphers: string,              // OpenSSL cipher list string.
  client_ca: string,            // CA to validate client certificates.
  require_client_cert: bool,    // require clients to present a certificate.
}
```

The `client_ca` and `require_client_cert` options are only valid for operators that accept incoming client connections.

A field that the record leaves out takes its value from the deployment’s `TENZIR_TLS__*` environment variables, as our reference on [deployment settings](../deployment.md#tls-for-operators) describes. Without such a variable, the operator doesn’t use the field.

## Types

This section describes how Tenzir writes to tables without a catch-all column. Our ClickHouse integration guide describes the [type and JSON behavior of catch-all tables](https://tenzir.com/product/integrations/clickhouse.md#json-values-and-type-restrictions).

Tenzir uses ClickHouse’s [clickhouse-cpp](https://github.com/ClickHouse/clickhouse-cpp) client library to communicate with ClickHouse. The below table lists the ClickHouse column type that each Tenzir type writes to:

| Tenzir     | ClickHouse                     | Comment                                                                                           |
| ---------- | ------------------------------ | ------------------------------------------------------------------------------------------------- |
| `bool`     | `Bool`                         |                                                                                                   |
| `string`   | `String`                       |                                                                                                   |
| `int64`    | `Int64`                        |                                                                                                   |
| `uint64`   | `UInt64`                       |                                                                                                   |
| `double`   | `Float64`                      |                                                                                                   |
| `ip`       | `IPv6`                         |                                                                                                   |
| `subnet`   | `Tuple(ip IPv6, length UInt8)` |                                                                                                   |
| `time`     | `DateTime64(9)`                |                                                                                                   |
| `duration` | `Int64`                        | Converted as `nanoseconds(duration)`                                                              |
| `record`   | `Tuple(...)`                   | Fields in the tuple will be named with the field name. The record must have at least one element. |
| `list<T>`  | `Array(T)`                     |                                                                                                   |
| `blob`     | `Array(UInt8)`                 | Blobs that are `null` will be represented by an empty array                                       |

### Nullable

Tenzir also supports `Nullable` versions of the above types (or their nested types). If a `list` itself is `null`, it will be represented by an empty `Array`. If a `record` is `null`, all elements of the `Tuple` will be null, if possible. Otherwise the event will be dropped.

### Clickhouse JSON

[`to_clickhouse`](to_clickhouse.md) can write to a ClickHouse `JSON` column for columns that already have this type in the table. Create the table on the server ahead of time with the `JSON` columns you need.

A `record` maps to a JSON object. A `string` is also accepted and written verbatim if its first non-whitespace character is `{`; ClickHouse validates the JSON. A value that is neither a record nor a JSON-object string is written as an empty object (`{}`) with a warning, because ClickHouse `JSON` columns only accept objects at the top level.

### Appending to existing columns

When appending to existing tables, the operator supports `UInt16`, `UInt32`, `Int8`, `Int16`, `Int32`, and `Float32` columns in addition to the types listed above. Values must fit the destination’s range and precision. Incompatible values for these typed columns produce a warning and drop the affected event, including in tables with a catch-all. In tables without a catch-all column, `UInt8` retains the legacy boolean mapping: `false` becomes `0` and `true` becomes `1`.

The operator also writes to:

* `LowCardinality(String)` and `LowCardinality(Nullable(String))` columns by sending string values.
* `DateTime64(N)` and `DateTime64(N, 'tz')` columns with precision `N` from 0 to 9 and an optional timezone. Tenzir rounds `time` values down to the column’s precision, so you can write to a coarser column such as `DateTime64(3, 'UTC')`.

Both also apply within nested `Tuple` and `Array` columns and in their `Nullable` forms, such as `LowCardinality(Nullable(String))`.

An existing table may contain writable columns with unsupported types, such as `Enum`. If such a column has a `DEFAULT` expression, the operator can omit it and let ClickHouse fill in the default. Providing a value for that column causes the event to be dropped with a warning. An unsupported writable column without a default raises an error.

ClickHouse computes `MATERIALIZED` and `ALIAS` columns. In tables without a catch-all, Tenzir ignores supplied values for these columns with a warning. In tables with a catch-all, input matching `MATERIALIZED`, `ALIAS`, or `EPHEMERAL` columns remains in the catch-all.

### Batching

The operator buffers events per destination table and writes them in inserts, regardless of their schema. The `max_batch_rows` and `batch_timeout` options control when buffers are flushed.

## Examples

### Append a CSV file to an existing local table

Create `my_table` with columns matching the CSV fields before running:

```tql
from_file "my_file.csv"
to_clickhouse table="my_table", tls=false
```

### Use a connection URI

```tql
from_file "my_file.csv"
to_clickhouse uri="clickhouse://default:secret@clickhouse.example.com:9000/security",
              table="alerts",
              tls=false
```

This writes to the existing table `security.alerts`.

### Send OCSF data to ClickHouse

Use [`ocsf_cast`](../functions/ocsf_cast.md) to cast events to their OCSF class. Free-form fields and differences in OCSF classes, versions, profiles, or extensions can still produce different schemas.

```tql
subscribe "ocsf"
this = ocsf_cast(this)
to_clickhouse table=f"ocsf.{class_name.replace(" ","_")}"
```

Create one table per OCSF class ahead of time, with a `JSON` column for every free-form field such as `unmapped`. Our [ClickHouse integration guide](https://tenzir.com/product/integrations/clickhouse.md#catch-all-columns) shows how to set up such tables.

Alternatively, for a single high-volume landing table, serialize each event to a JSON string and write it into one `JSON` column. All events then share one schema and [batch](to_clickhouse.md#batching) into large inserts:

```tql
subscribe "ocsf"
this = { event: this.print_json(), source_type: class_name }
to_clickhouse table="ocsf_logs"
```

Here `ocsf_logs` is pre-created on the server with an `event JSON` column, so the serialized events go straight in.

## See Also

* [`from_clickhouse`](from_clickhouse.md)
* [`ocsf_cast`](../functions/ocsf_cast.md)
* [Send to destinations](../../guides/route/send-to-destinations.md)
* [ClickHouse](https://tenzir.com/product/integrations/clickhouse.md)
* [nano](https://tenzir.com/product/integrations/nano.md)

Stability: Evolving. Ready to use. Its interface may change or go away in any release, and the changelog announces each change.
