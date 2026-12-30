---
title: "OpenAI Codex integration"
description: "Turn coding agent activity into OCSF security telemetry: commands, files, sandbox verdicts, and model traffic."
canonical: https://tenzir.com/product/integrations/openai
source: https://tenzir.com/product/integrations/openai.md
section: "Integrations"
---

# OpenAI Codex integration

> Turn coding agent activity into OCSF security telemetry: commands, files, sandbox verdicts, and model traffic.

[Codex](https://developers.openai.com/codex) exports coding-agent activity over OpenTelemetry, including shell commands, file operations, tool calls, and sandbox outcomes. Our integration maps that telemetry to OCSF so you can investigate agent activity alongside your other security data. Coverage depends on the agent version and export settings.

## Enable telemetry

Configure telemetry in `~/.codex/config.toml`. Replace `tenzir.example.com` with the receiving deployment’s address:

```toml
[otel]
environment = "production"
log_user_prompt = false  # set true to capture prompt text
exporter = { otlp-grpc = { endpoint = "http://tenzir.example.com:4317" } }
trace_exporter = { otlp-grpc = { endpoint = "http://tenzir.example.com:4317" } }
metrics_exporter = { otlp-grpc = { endpoint = "http://tenzir.example.com:4317" } }
```

Check that exported resource attributes include `host.name` for the workstation’s hostname or `host.id` for its stable host identifier. The normalizer maps these to `device.hostname` and `device.uid`. File System Activity requires this host identity; a tool-call or session ID does not identify the host. Without host identity, the normalizer emits a warning telling you to add `host.name` or `host.id`. The record retains its File or Process Activity class. OCSF validation reports the missing required device until you supply the real host context.

## Receive and normalize

[Install our OpenAI package](https://tenzir.com/docs/guides/packages/install-a-package) in the receiving workspace, then run:

```tql
accept_otlp "0.0.0.0:4317", transport="grpc", schema="record"
where @name in ["otel.log", "otel.span"]
openai::codex::ocsf::normalize
```

This example receives native OTLP logs and spans, excluding metrics. Add your destination operator after normalization. Configure TLS before exposing the receiver beyond a trusted network.

Shell and file activity use their existing OCSF classes; remote calls use API Activity. Records without enough information for a specific class remain Base Events. Our [package README](https://github.com/tenzir/library/blob/otel/openai/README.md) covers the complete mapping table, identifiers, filtering, and edge cases.

## Find blocked sandbox actions

Append this query after normalization to inspect blocked sandbox outcomes:

```tql
where metadata.event_code == "codex.sandbox_outcome" and disposition_id == 2
select time, message, policy.type, call_id=unmapped.tool_use_id
```

Keep Base Events in your output: they include these sandbox outcomes.

## Control content retention

The export configuration disables prompt logging. Check the raw records from your installed agent version before relying on these settings as privacy controls.

By default, normalization omits copied prompt, response, and tool-input text from content fields. Set `include_content=true` on the normalizer to include them where your policy allows.

This option does not redact `raw_data`, which retains the complete input. Shell commands also remain in `process.cmd_line`. Apply access controls and retention limits to those fields.

## See also

* [Install a package](https://tenzir.com/docs/guides/packages/install-a-package)
* [Normalization](../explanations/normalization.md)
