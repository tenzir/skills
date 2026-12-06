# Optional reference for network attribution

Use this when instrumenting request middleware, outbound clients, proxies or network telemetry. The first table defines networking concepts. For class-specific rules see [OCSF endpoint roles](ocsf-contract.md#endpoint-roles-by-class).

Before naming an address, complete this sentence. “This event describes ___, observed by ___, acting as ___.” Identify the connection or logical operation. A single request can cross several connections. Never infer field meaning from spelling alone.

## Concepts for describing a connection

| Term | Meaning | What to pay attention to |
|---|---|---|
| Observer (descriptive role only) | Component that saw the activity. | State what it could see. An app, proxy and network sensor can see different parts of the same request. |
| Source | Where the activity described by this event came from. | Specify whether you mean a network hop, a flow or the origin of an application action. In a reversed flow the source may be the responder. |
| Destination | Where the activity described by this event was directed. | Distinguish the next hop from the intended service. A destination alone proves no receipt. |
| Local endpoint | This process’s end of a connection. | It can be the calling or accepting side. A passive sensor may own neither end. |
| Peer | The other end of the connection as seen by the observer. | Read it from the socket before middleware rewrites addresses. It may be a proxy. |
| Client | The caller at the request or protocol layer being described. | Identify the layer and how you attributed the caller. An address alone cannot identify a person. |
| Server | The endpoint serving the request at that layer. | The intended service name and the address actually contacted may differ. |
| Initiator | The party that started the connection or operation. | A response can travel in the opposite direction. If you missed the start, initiation may be unknown. |
| Forwarded address | An address another component claims was upstream. | Check the proxy chain and trust policy. Keep the observed peer separately. Never borrow its port for the upstream address. |
| Actor | Person, service or process performing the action. | Separate verified identity, claimed identity and delegated authority. |
| Subject | Identity the action concerns, such as the account being authenticated. | A failed login can identify the account being tried without identifying whoever tried it. |
| Target | Resource, account or service the action affects or attempts to affect. | Identify its scope and owner. A document ID serves a different purpose from a destination address. |
| Log producer | Component that creates the record. | A supervisor reporting an app crash has its own identity and version. |
| Log sink | System receiving or storing the record. | Keep the logging destination separate from the destination of the business action. |

## Choosing names

Use an existing documented convention when it fits. The OpenTelemetry names in the example below illustrate the distinction between transport and logical roles. No SDK or transport is required. Dotted keys are literal JSON keys here. If using nested objects, test for flattening collisions. The app.* keys are illustrative custom fields. For OCSF follow the resolved class definition.

Avoid bare ip, source, destination, remote, host, real_ip, user_ip and source_peer in new general-purpose logs. src.ip, src_ip and source_ip are not interchangeable aliases. Keep existing names when compatibility requires them. Document observer, scope, type, producer and trust for each legacy field. Map only after checking the code and a representative record. If aliases disagree, flag the conflict. Never silently pick the first nonempty value.

## Which end is which?

| Observation | Source for the stated scope | Destination for the stated scope | Peer from this observer |
|---|---|---|---|
| App accepts a direct connection | Connecting client | Local server | Client |
| Reverse proxy connects to app, observed at app socket | Reverse proxy | Local server | Reverse proxy |
| Logical API call behind that proxy | Attributable caller if established by trusted policy | Addressed API service | Proxy on the last hop. Preserve separately. |
| App calls a dependency directly | App's local client endpoint | Dependency | Dependency |
| App connects to a forward proxy | App for this hop | Proxy for this hop | Proxy. Keep intended dependency separately. |
| Response on an existing connection | Original initiator for a connection/request record | Original responder | Unchanged. A packet record can reverse direction. |
| Worker processes a queued job | Initiating operation and executor are separate identities | Business target | No socket peer implied. A broker connection is a different observation. |

A passive observer need not own either endpoint. Do not populate local or peer from the sensor host. An initiating user's address carried into a job belongs to the initiating request. Do not reuse it as the worker's peer. A download recipient, mail recipient, document owner and log sink are different roles.

## Proxy example

An app behind a trusted proxy observes this inbound request.

```json
{
  "app.observer_role": "server",
  "app.observation_scope": "logical_request",
  "network.peer.address": "192.0.2.8",
  "network.local.address": "192.0.2.20",
  "client.address": "198.51.100.7",
  "server.address": "reports.example",
  "app.client_resolution": "trusted_xff",
  "app.proxy_policy_version": "ingress-3"
}
```

The peer is measured on the accepted socket. The client is the furthest address attributable under the configured trust policy. The server name comes from trusted routing configuration. A raw Host header or forwarded address is a claim. With no trusted forwarding evidence, preserve the peer and leave the upstream client unknown. On a known direct path the client and peer can coincide. Never pair a forwarded client's IP with the proxy's socket port. See [network trust rules](context.md#network-provenance).

Use address for values that can be names, IPs or socket paths. Use ip only for validated IP literals. Keep port numeric and separate. Do not split IPv6 on colons, resolve DNS just to fill a field, export sensitive socket paths, or substitute loopback or zero for unknown. Adapter-provided peer metadata needs its own provenance. Without socket evidence do not call it socket-observed.

## Test address attribution

Test a direct request with forged headers, trusted proxy chain, missing client, outbound call through a proxy, IPv6, response and async job. Assert exact endpoint values and prohibited substitutions. Swap the peer and client deliberately. A schema validator may accept both IPs. The semantic test must reject the swap.

## Other overloaded words

- Separate actor, claimed identity, affected subject and delegated executor. Separate acting tenant, resource owner and permitted audience.
- Qualify status as intended response, actual transport result or business outcome. Name bytes prepared, written and acknowledged separately.
- Qualify version as service release, native event contract, policy revision or normalization schema version.
- Distinguish event, operation, attempt, trace, span, run and business receipt IDs. State lifetime, scope and retry behavior.
- Keep occurrence time and observation time separate. Name timestamp units. Distinguish log level, impact, assessed risk and detector confidence.

## Sources

[OpenTelemetry network](https://opentelemetry.io/docs/specs/semconv/registry/attributes/network/), [client](https://opentelemetry.io/docs/specs/semconv/registry/attributes/client/), [server](https://opentelemetry.io/docs/specs/semconv/registry/attributes/server/) and [OCSF 1.10.0](https://github.com/ocsf/ocsf-schema/tree/2d209039d9c476ab76e83fb58b6f99374d40a994). The custom names and mapping choices are recommendations.
