---
title: "ocsf_populate_observables"
canonical: https://tenzir.com/docs/reference/functions/ocsf_populate_observables
source: https://tenzir.com/docs/reference/functions/ocsf_populate_observables.md
section: "Docs"
---

# ocsf_populate_observables

> Populates an OCSF event’s observables from schema-declared fields.

Populates an OCSF event’s observables from schema-declared fields.

```tql
ocsf_populate_observables(x:record, [types:list<string>]) -> record
```

## Description

The `ocsf_populate_observables` function populates the `observables` field inside the OCSF event `x` from fields declared as observables in its schema. It selects the schema from `metadata.version` and `class_uid`.

The function reads schema-declared fields present in the event without checking whether their profiles or extensions are enabled. Use [`ocsf_cast`](ocsf_cast.md) first to remove inactive fields.

### Output

* Scalar entries contain `name`, `type_id`, `type`, and a string `value`. Object entries omit `value`. Selecting an object does not select its fields.
* Missing and null source values produce no entries. Empty strings do.
* Names use indexed paths relative to `x`, such as `email.to[0]`.
* Each path has at most one entry. The first existing entry with that `name` wins, regardless of its type, value, or extra fields. The function preserves entries without a string `name` and adds no duplicates on repeated calls.

Existing entries are not updated when array indexes shift. After inserting, removing, or reordering array elements, remove their observable entries before populating again.

Skipped fields and values

The function skips `unmapped`, opaque JSON fields, and existing observables. For selected observables, it warns and skips native times, durations, blobs, secrets, and non-finite floats.

Traversal follows the bundled schema’s nesting limits. Fields beyond those limits produce no observables and remain unchanged in the event.

## Parameters

### `x: record`

The OCSF event to populate. It must contain these fields for schema selection:

* `metadata.version`: a supported OCSF version string, such as `"1.9.0"`.
* `class_uid`: an integer class ID defined in that version, such as `4001`.

You can pass `this` as the first argument. The calls `ocsf_populate_observables(this, ["Process ID", "IP Address"])` and `this.ocsf_populate_observables(["Process ID", "IP Address"])` are equivalent. Assign the result to `this` to update the whole event.

### `types: list<string>`

An optional constant list of type names. The default is:

```tql
["Hostname", "IP Address", "Email Address", "URL String", "Hash",
 "User Name", "File Path", "Command Line"]
```

The default selects only types available in the event’s schema version. If an explicitly listed type is unavailable, the function warns at runtime and returns the event unchanged. Repeated names have no effect. An empty list adds no observables but still keeps only the first existing entry for each path.

## Observable types

The tables list OCSF 1.9.0 types. Each ID links to its schema definition. The [latest upstream observable schema](https://schema.ocsf.io/objects/observable) lists the current `type_id` values.

Type names must match the enum captions exactly, including case, spaces, and punctuation. For example, use `["IP Address", "Process ID"]`.

Unknown names are compile-time errors. The error identifies the name and its list position and lists the available enum captions. Numeric IDs, booleans, and non-string list entries are errors.

### Scalar types

| `type_id`                                                        | Accepted name                   |
| ---------------------------------------------------------------- | ------------------------------- |
| [1](https://schema.ocsf.io/1.9.0/objects/observable#type_id-1)   | `Hostname`                      |
| [2](https://schema.ocsf.io/1.9.0/objects/observable#type_id-2)   | `IP Address`                    |
| [3](https://schema.ocsf.io/1.9.0/objects/observable#type_id-3)   | `MAC Address`                   |
| [4](https://schema.ocsf.io/1.9.0/objects/observable#type_id-4)   | `User Name`                     |
| [5](https://schema.ocsf.io/1.9.0/objects/observable#type_id-5)   | `Email Address`                 |
| [6](https://schema.ocsf.io/1.9.0/objects/observable#type_id-6)   | `URL String`                    |
| [7](https://schema.ocsf.io/1.9.0/objects/observable#type_id-7)   | `File Name`                     |
| [8](https://schema.ocsf.io/1.9.0/objects/observable#type_id-8)   | `Hash`                          |
| [9](https://schema.ocsf.io/1.9.0/objects/observable#type_id-9)   | `Process Name`                  |
| [10](https://schema.ocsf.io/1.9.0/objects/observable#type_id-10) | `Resource UID`                  |
| [11](https://schema.ocsf.io/1.9.0/objects/observable#type_id-11) | `Port`                          |
| [12](https://schema.ocsf.io/1.9.0/objects/observable#type_id-12) | `Subnet`                        |
| [13](https://schema.ocsf.io/1.9.0/objects/observable#type_id-13) | `Command Line`                  |
| [14](https://schema.ocsf.io/1.9.0/objects/observable#type_id-14) | `Country`                       |
| [15](https://schema.ocsf.io/1.9.0/objects/observable#type_id-15) | `Process ID`                    |
| [16](https://schema.ocsf.io/1.9.0/objects/observable#type_id-16) | `HTTP User-Agent`               |
| [17](https://schema.ocsf.io/1.9.0/objects/observable#type_id-17) | `CWE Object: uid`               |
| [18](https://schema.ocsf.io/1.9.0/objects/observable#type_id-18) | `CVE Object: uid`               |
| [19](https://schema.ocsf.io/1.9.0/objects/observable#type_id-19) | `User Credential ID`            |
| [31](https://schema.ocsf.io/1.9.0/objects/observable#type_id-31) | `User Object: uid`              |
| [32](https://schema.ocsf.io/1.9.0/objects/observable#type_id-32) | `Group Object: name`            |
| [33](https://schema.ocsf.io/1.9.0/objects/observable#type_id-33) | `Group Object: uid`             |
| [34](https://schema.ocsf.io/1.9.0/objects/observable#type_id-34) | `Account Object: name`          |
| [35](https://schema.ocsf.io/1.9.0/objects/observable#type_id-35) | `Account Object: uid`           |
| [37](https://schema.ocsf.io/1.9.0/objects/observable#type_id-37) | `Serial Number`                 |
| [38](https://schema.ocsf.io/1.9.0/objects/observable#type_id-38) | `Resource Details Object: name` |
| [39](https://schema.ocsf.io/1.9.0/objects/observable#type_id-39) | `Process Entity Object: uid`    |
| [40](https://schema.ocsf.io/1.9.0/objects/observable#type_id-40) | `Email Object: subject`         |
| [41](https://schema.ocsf.io/1.9.0/objects/observable#type_id-41) | `Email Object: uid`             |
| [42](https://schema.ocsf.io/1.9.0/objects/observable#type_id-42) | `Message UID`                   |
| [43](https://schema.ocsf.io/1.9.0/objects/observable#type_id-43) | `Registry Value Object: name`   |
| [44](https://schema.ocsf.io/1.9.0/objects/observable#type_id-44) | `Advisory Object: uid`          |
| [45](https://schema.ocsf.io/1.9.0/objects/observable#type_id-45) | `File Path`                     |
| [46](https://schema.ocsf.io/1.9.0/objects/observable#type_id-46) | `Registry Key Path`             |
| [47](https://schema.ocsf.io/1.9.0/objects/observable#type_id-47) | `Device Object: uid`            |
| [48](https://schema.ocsf.io/1.9.0/objects/observable#type_id-48) | `Network Endpoint Object: uid`  |
| [49](https://schema.ocsf.io/1.9.0/objects/observable#type_id-49) | `IAM Role Object: name`         |
| [50](https://schema.ocsf.io/1.9.0/objects/observable#type_id-50) | `IAM Role Object: uid`          |

### Object types

| `type_id`                                                        | Accepted name              |
| ---------------------------------------------------------------- | -------------------------- |
| [20](https://schema.ocsf.io/1.9.0/objects/observable#type_id-20) | `Endpoint`                 |
| [21](https://schema.ocsf.io/1.9.0/objects/observable#type_id-21) | `User`                     |
| [22](https://schema.ocsf.io/1.9.0/objects/observable#type_id-22) | `Email`                    |
| [23](https://schema.ocsf.io/1.9.0/objects/observable#type_id-23) | `Uniform Resource Locator` |
| [24](https://schema.ocsf.io/1.9.0/objects/observable#type_id-24) | `File`                     |
| [25](https://schema.ocsf.io/1.9.0/objects/observable#type_id-25) | `Process`                  |
| [26](https://schema.ocsf.io/1.9.0/objects/observable#type_id-26) | `Geo Location`             |
| [27](https://schema.ocsf.io/1.9.0/objects/observable#type_id-27) | `Container`                |
| [28](https://schema.ocsf.io/1.9.0/objects/observable#type_id-28) | `Registry Key`             |
| [29](https://schema.ocsf.io/1.9.0/objects/observable#type_id-29) | `Registry Value`           |
| [30](https://schema.ocsf.io/1.9.0/objects/observable#type_id-30) | `Fingerprint`              |
| [36](https://schema.ocsf.io/1.9.0/objects/observable#type_id-36) | `Script Content`           |

## Invalid input

An unknown version or class, or a non-record `x`, produces a warning and returns `x` unchanged. A null `x` returns `null` without a warning.

Existing `observables` can be missing, null, or a list of records and nulls. For other values, the function warns and leaves the field unchanged. If it adds or removes no entries, it preserves the field as it is.

## Examples

### Populate the default observable types

```tql
from {
  metadata: {version: "1.9.0"},
  class_uid: 4001,
  activity_id: 1,
  src_endpoint: {hostname: "host.example", ip: 192.0.2.1},
}
// Defaults: Hostname, IP Address, Email Address, URL String, Hash,
// User Name, File Path, Command Line.
this = this.ocsf_populate_observables()
select observables
```

```tql
{
  observables: [
    {
      name: "src_endpoint.hostname",
      type_id: 1,
      value: "host.example",
      type: "Hostname",
    },
    {
      name: "src_endpoint.ip",
      type_id: 2,
      value: "192.0.2.1",
      type: "IP Address",
    },
  ],
}
```

### Select observable types

```tql
from {
  metadata: {version: "1.9.0"},
  class_uid: 1007,
  process: {pid: 42},
}
this = this.ocsf_populate_observables(["Process ID", "IP Address"])
select observables
```

```tql
{
  observables: [
    {name: "process.pid", type_id: 15, type: "Process ID", value: "42"},
  ],
}
```

### Populate object observables

```tql
from {
  metadata: {version: "1.9.0"},
  class_uid: 1007,
  process: {pid: 42},
}
this = this.ocsf_populate_observables(["Process", "Process ID"])
select observables
```

```tql
{
  observables: [
    {name: "process", type_id: 25, type: "Process"},
    {name: "process.pid", type_id: 15, type: "Process ID", value: "42"},
  ],
}
```

## See also

* [`ocsf_derive`](ocsf_derive.md)
* [`ocsf_cast`](ocsf_cast.md)
* [Map to OCSF](../../guides/normalize/map-to-ocsf.md)

Stability: Evolving. Ready to use. Its interface may change or go away in any release, and the changelog announces each change.
