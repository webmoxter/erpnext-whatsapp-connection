# Repository instructions

This repository is a generic Frappe/ERPNext WhatsApp add-on. Keep it independent
from every consuming application, tenant, company, deployment host, phone number,
credential, logo, and private DocType.

Enforce document and report permissions on the server. Never trust a hidden
button, caller-selected DocType, report, attachment, print format, recipient, or
message template without validation. Do not log message contents, recipient
numbers, credentials, QR payloads, PDF bytes, or authentication state.

Public releases require a clean secret-history scan, dependency-license review,
tests, tagged immutable artifacts, and security documentation.

Run ordinary CI on the authorized self-hosted test lane and publication on the
separate trusted self-hosted release lane documented in docs/SELF_HOSTED_CI.md.
Do not consume GitHub-hosted runner minutes. Preserve all three named
exact-commit CI checks, real disposable-site acceptance, trusted signing,
unique image identity and immutable release controls. No production deployment
or bypass is permitted if a runner or required check is unavailable.
