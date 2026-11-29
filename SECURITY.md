# Security Policy for GridSync-EV

## Reporting Vulnerabilities

Security is vital for smart grid and EV charging infrastructure. If you discover a vulnerability or potential exploit affecting telemetry integrity, current throttling guardrails, or communication protocols, please follow responsible disclosure:

1. Do **not** open a public issue.
2. Email the maintainer directly at **swagatsouravdhar@gmail.com** or report through private GitHub Security Advisories.
3. Include detailed steps to reproduce the issue and any relevant telemetry logs.

## Security Practices in GridSync-EV

* **Input Sanitization:** All incoming OCPP messages and telemetry payloads are strictly validated against schema models.
* **Firmware & Hardware Guardrails:** Hardware protective relays are sovereign; software commands cannot alter protective trip parameters.
* **Secret Management:** API keys, database credentials, and utility gateway tokens are strictly loaded via environment variables and never committed to version control.
