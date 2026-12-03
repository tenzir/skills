---
title: OCSF version and deprecation guidance
type: change
authors:
  - zedoraps
prs:
  - 51
created: 2026-12-02T17:50:42Z
---

The `tenzir-ocsf` skill now works in the OCSF version that the task fixes: the version you name, the version a mapping or package targets, or the `metadata.version` of the events at hand. A new mapping follows the version of the surrounding mappings and its consumers, as long as the target engine supports it, and general schema questions use the latest stable version, as does a mapping that nothing else pins. Previously, it defaulted to the latest stable version, which put mappings for packages pinned to an older version on the wrong schema.

The skill also steers mappings to current classes, attributes, and enum values and points to the replacement of deprecated ones, states that every version ships complete with the skill, and adds lookups by class name, UID, and index path as well as a pointer to the `read_docs` search of the Tenzir MCP server. Its description now covers writing and reviewing OCSF mappings and checking a product's OCSF output.
