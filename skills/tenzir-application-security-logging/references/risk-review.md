# Review events against security risks

Use the [security scenarios](security-scenarios.md) and [event fields](event-fields.md) to decide which cases to exercise. The suggested associations and tests do not establish compliance or detection coverage.

## Apply the review

1. Select applicable capabilities, high-impact assets and trust boundaries. Include service accounts, privileged support users and internal workers. Start with authentication, authorization, sensitive effects and changes to monitoring.
2. Assign the event to the component that can observe it. Identify telemetry needed from an identity provider, gateway, host, cloud administrator, CI system or destination. An application cannot certify external activity through its own logs.
3. Define a safe reason code, rule revision, scope and effect. Preserve original events. Link detections to source event IDs, analytic revision, observation window, confidence and alternative explanations.
4. Compare ordinary use with an abusive fixture and a failure or outage. Verify the action independently, then check alert creation, delivery, acknowledgment and escalation. Track missing intervals and false positives. Bound noise and document aggregation, dropped counts and sampling exceptions. Never silently sample mandatory audit evidence.

## OWASP ASVS 5.0.0 chapter 16 review

| Requirements | What to verify |
|---|---|
| 16.1.1 | Inventory each layer, event, format, use, storage destination, reader permissions and retention. |
| 16.2.1–16.2.5 | Supply context, synchronize clocks, label time zones, restrict destinations, verify correlation and apply data-specific protection. |
| 16.3.1–16.3.4 | Record successful and failed authentication, denied authorization, documented security events, bypass attempts, unexpected errors and failed security controls. L3 extends authorization logging to every decision. |
| 16.4.1–16.4.3 | Test injection-safe encoding, unauthorized access and modification, secure delivery to a logically separate system and independent alerting. |
| 16.5.1–16.5.4 | Return safe public errors. Test unavailable dependencies, graceful secure failure and a last-resort exception handler. Inspect actual effects. These requirements also concern application behavior. |

## Matrix keys and sources

- A01–A10 refer to the [OWASP Web Top 10 2025](https://owasp.org/Top10/2025/).
- API1–API10 refer to the [API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/).
- LLM01–LLM10 refer to the [LLM Top 10 2025](https://genai.owasp.org/llm-top-10/).
- ASI01–ASI10 refer to the [Agentic Applications Top 10 2026](https://genai.owasp.org/risk-maps-supported/top-10-for-agentic-apps-2026/).
- Use [ASVS chapter 16](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), the [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) and [Logging Vocabulary](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html) for requirements and event design.

## MITRE ATT&CK® interpretation

Use the [technique index and scenario associations](../mitre/attack.md) to form hypotheses. Check each detection strategy’s platform requirements. A listed strategy does not establish that a rule ran or an alert fired. An outcome code, permission change, destination or invalid claim alone does not establish adversarial intent.
