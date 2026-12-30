---
title: "nano integration"
description: "Run a self-hosted SIEM that stores OCSF natively for search, detections, cases, and AI-assisted triage."
canonical: https://tenzir.com/product/integrations/nano
source: https://tenzir.com/product/integrations/nano.md
section: "Integrations"
---

# nano integration

> Run a self-hosted SIEM that stores OCSF natively for search, detections, cases, and AI-assisted triage.

[nano](https://nano.rs) is a self-hosted SIEM that stores security telemetry as OCSF. Tenzir collects your sources, maps them to OCSF, and sends the events to nano over HTTP with [`to_http`](../reference/operators/to_http.md). The events arrive in nano ready for search and investigation.

## Send OCSF events to nano

The direct OCSF endpoint, `POST /v1/direct-ocsf`, takes finished OCSF events and skips nano’s parsers. It accepts newline-delimited JSON, optionally compressed with gzip or Zstandard. A request can hold up to 50,000 events and 64 MiB.

Sending events this way requires nano 2.7.0 or later.

### Create an ingest token in nano

An ingest token in nano belongs to exactly one log source, and every event sent with the token lands in that source. Create one log source and one token for each feed that you send:

1. In nano, go to **Ingestion > Log Sources** and create a log source for the feed, such as `tenzir_zeek`.
2. Under **Credentials**, create an ingest token for that log source and select **Direct OCSF** as its mode. The endpoint answers a token of any other mode with `403`.
3. Copy the token, because nano shows it only once.
4. Store the token as a [secret](https://tenzir.com/docs/explanations/secrets) in the Tenzir Platform, such as `nano-zeek-token`.

By default, nano runs neither its own pipelines nor its enrichment on events that arrive with a Direct OCSF token. You can turn both back on when you create the token.

### Send the events

End a pipeline that produces OCSF events with [`to_http`](../reference/operators/to_http.md), wrapped in [`every`](../reference/operators/every.md) to send one request every few seconds:

```tql
subscribe "zeek-ocsf"
this = ocsf_cast(this, timestamp_to_ms=true)
every 5s {
  to_http "https://nano.example.com/v1/direct-ocsf",
    headers={
      "Authorization": f"Bearer {secret("nano-zeek-token")}",
      "Content-Type": "application/x-ndjson",
    },
    compress=true,
    buffer_all=true {
    write_ndjson strip_null_fields=true
  }
}
```

The pipeline shapes the request to what the endpoint expects:

* The [`ocsf_cast`](../reference/functions/ocsf_cast.md) function with `timestamp_to_ms=true` writes every OCSF timestamp as milliseconds since the Unix epoch, the form that OCSF specifies.
* The `compress=true` option compresses the body with gzip.
* The `buffer_all=true` option lets Tenzir retry a request that fails after it started to send the body.
* The `strip_null_fields=true` option leaves out fields without a value, which keeps requests small.

For a source with more than 10,000 events per second, shorten the interval so that a request stays within nano’s limits. To get OCSF events from your sources, see our guide on [mapping to OCSF](https://tenzir.com/docs/guides/normalize/map-to-ocsf).

Replace the URL with the address of your nano installation. A single-server installation serves ingest on port `18080` by default, separate from the port of the web interface.

### What nano checks

For each event, nano requires a `class_uid` and a `time` in seconds or milliseconds since the Unix epoch, and refuses the event without them. It doesn’t validate events against the OCSF schema, so check your mapping in Tenzir with [`ocsf_cast`](../reference/functions/ocsf_cast.md). See the [nano documentation](https://nano.rs/docs/) for the details of the endpoint.

### Notice refused events

By default, nano stores the valid events of a request and answers with `200` even when it refuses some of them, so Tenzir doesn’t report the refused events. To make nano refuse the whole request instead, add the `X-Nano-Batch-Policy` header with the value `strict`:

```tql
headers={
  "Authorization": f"Bearer {secret("nano-zeek-token")}",
  "Content-Type": "application/x-ndjson",
  "X-Nano-Batch-Policy": "strict",
},
```

The pipeline then fails with an error when nano refuses an event. Use the strict policy while you develop a mapping.

## See Also

* [`to_http`](../reference/operators/to_http.md)
* [`every`](../reference/operators/every.md)
* [`ocsf_cast`](../reference/functions/ocsf_cast.md)
* [Map to OCSF](../guides/normalize/map-to-ocsf.md)
