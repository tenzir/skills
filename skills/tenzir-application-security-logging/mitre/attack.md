# MITRE ATT&CK® references

The technique names, IDs and detection strategy relationships below are excerpts from Enterprise ATT&CK 20.1. Include the [MITRE license](LICENSE.txt) and the following dataset notice when redistributing the excerpts.

> Copyright 2015-2026, The MITRE Corporation. MITRE ATT&CK and ATT&CK are registered trademarks of The MITRE Corporation.

[Official STIX dataset](https://github.com/mitre-attack/attack-stix-data/blob/f59b03ecf828579d5f9e93683ce25b7e2e5fd9d7/enterprise-attack/enterprise-attack-20.1.json) SHA-256 is 539a843a7b53ed9749740b2123dddae3726b1a4831841c32aca740b011b910b5. Recheck revoked and deprecated IDs on upgrades.

## Technique index

The table follows the dataset’s `detects` relationships. The [scenario associations](#scenario-associations) are the skill authors’ interpretations.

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

## Scenario associations

The skill authors selected these hypotheses for the [logging scenarios](../references/security-scenarios.md). The selections do not imply endorsement by MITRE or establish detection coverage.

### Sign-in across accounts and success after failures

T1110.001, T1110.003, T1110.004, T1078 · [Evidence and test](../references/security-scenarios.md#sign-in-across-accounts-and-success-after-failures)

### MFA prompt bursts and recovery

T1621, T1556.006 · [Evidence and test](../references/security-scenarios.md#mfa-prompt-bursts-and-recovery)

### Federation trust and identity linking

T1484.002 · [Evidence and test](../references/security-scenarios.md#federation-trust-and-identity-linking)

### Token and cookie validation

T1550.001, T1550.004 · [Evidence and test](../references/security-scenarios.md#token-and-cookie-validation)

### OAuth consent and service credentials

T1098.001 · [Evidence and test](../references/security-scenarios.md#oauth-consent-and-service-credentials)

### Emergency or shared account and elevated sessions

T1078 · [Evidence and test](../references/security-scenarios.md#emergency-or-shared-account-and-elevated-sessions)

### Account, policy and group administration

T1098, T1136 · [Evidence and test](../references/security-scenarios.md#account-policy-and-group-administration)

### Role and membership changes

T1098 · [Evidence and test](../references/security-scenarios.md#role-and-membership-changes)

### Input and output validation and deserialization

T1190 · [Evidence and test](../references/security-scenarios.md#input-and-output-validation-and-deserialization)

### Sensitive search, bulk export and public sharing

T1213, T1567.002 · [Evidence and test](../references/security-scenarios.md#sensitive-search-bulk-export-and-public-sharing)

### Backup, restore and destructive operations

T1490, T1485 · [Evidence and test](../references/security-scenarios.md#backup-restore-and-destructive-operations)

### Webhook registration and delivery

T1567.004 · [Evidence and test](../references/security-scenarios.md#webhook-registration-and-delivery)

### Deployment, dependencies and integrity

T1195.002 · [Evidence and test](../references/security-scenarios.md#deployment-dependencies-and-integrity)

### Audit pipeline and detector tampering

T1685, T1685.002 · [Evidence and test](../references/security-scenarios.md#audit-pipeline-and-detector-tampering)
