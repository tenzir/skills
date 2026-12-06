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

The technique names, IDs and detection strategy links below come from Enterprise ATT&CK 20.1. They are covered by [MITRE’s copyright notice and license](../licenses/mitre-attack.txt). Include that file when redistributing these excerpts.

> Copyright 2015-2026, The MITRE Corporation. MITRE ATT&CK and ATT&CK are registered trademarks of The MITRE Corporation.

The table follows MITRE’s `detects` relationships. The [scenario associations](security-scenarios.md) are suggestions from the skill authors. Consult the strategies for platform requirements. They are not executable rules. A blank association means no technique was selected. Agent-specific risks do not automatically imply an Enterprise technique. Never assign adversarial intent from an outcome code, permission change, destination or invalid claim alone.

[Official STIX dataset](https://github.com/mitre-attack/attack-stix-data/blob/f59b03ecf828579d5f9e93683ce25b7e2e5fd9d7/enterprise-attack/enterprise-attack-20.1.json) SHA-256 is 539a843a7b53ed9749740b2123dddae3726b1a4831841c32aca740b011b910b5. Recheck revoked and deprecated IDs on upgrades.

| Technique | Related detection strategies |
|---|---|
| [T1078 Valid Accounts](https://attack.mitre.org/techniques/T1078) | DET0560 |
| [T1098 Account Manipulation](https://attack.mitre.org/techniques/T1098) | DET0096 |
| [T1098.001 Additional Cloud Credentials](https://attack.mitre.org/techniques/T1098/001) | DET0531 |
| [T1110.001 Password Guessing](https://attack.mitre.org/techniques/T1110/001) | DET0551 |
| [T1110.003 Password Spraying](https://attack.mitre.org/techniques/T1110/003) | DET0487 |
| [T1110.004 Credential Stuffing](https://attack.mitre.org/techniques/T1110/004) | DET0460 |
| [T1136 Create Account](https://attack.mitre.org/techniques/T1136) | DET0583 |
| [T1190 Exploit Public-Facing Application](https://attack.mitre.org/techniques/T1190) | DET0080 |
| [T1195.002 Compromise Software Supply Chain](https://attack.mitre.org/techniques/T1195/002) | DET0309 |
| [T1213 Data from Information Repositories](https://attack.mitre.org/techniques/T1213) | DET0413 |
| [T1484.002 Trust Modification](https://attack.mitre.org/techniques/T1484/002) | DET0458 |
| [T1485 Data Destruction](https://attack.mitre.org/techniques/T1485) | DET0146 |
| [T1490 Inhibit System Recovery](https://attack.mitre.org/techniques/T1490) | DET0329 |
| [T1550.001 Application Access Token](https://attack.mitre.org/techniques/T1550/001) | DET0185 |
| [T1550.004 Web Session Cookie](https://attack.mitre.org/techniques/T1550/004) | DET0074 |
| [T1556.006 Multi-Factor Authentication](https://attack.mitre.org/techniques/T1556/006) | DET0190 |
| [T1567.002 Exfiltration to Cloud Storage](https://attack.mitre.org/techniques/T1567/002) | DET0570 |
| [T1567.004 Exfiltration Over Webhook](https://attack.mitre.org/techniques/T1567/004) | DET0153 |
| [T1621 Multi-Factor Authentication Request Generation](https://attack.mitre.org/techniques/T1621) | DET0160 |
| [T1685 Disable or Modify Tools](https://attack.mitre.org/techniques/T1685) | DET0497 |
| [T1685.002 Disable or Modify Cloud Log](https://attack.mitre.org/techniques/T1685/002) | DET0289 |
