# ERPNext WhatsApp Connection by TNGSol.com

**Project owner, original Git initiator, and maintainer: [TNGSol.com](https://tngsol.com)**

> Independent third-party software maintained by TNGSol.com. This project is not
> affiliated with, sponsored by, or endorsed by Frappe Technologies, ERPNext,
> Meta, or WhatsApp. Product names are used only to describe compatibility.

An installable Frappe/ERPNext add-on for permission-checked document and report
delivery through WhatsApp. It provides:

- **Send by WhatsApp** actions on supported documents and reports;
- customer/contact number selection;
- print-format selection and PDF preview;
- site-managed message templates;
- a durable outbound queue with retries and delivery history;
- opt-in company-specific Linked Device group copies with independent history;
- linked-device and official WhatsApp Business Cloud API transports;
- an extension contract for custom applications and reports.

The outbound transport is also replaceable through
`erpnext_whatsapp_transport_adapter_providers`. This keeps the document workflow
independent from a particular WhatsApp library. The official Frappe WhatsApp
application can be integrated through this contract after it publishes a stable,
versioned release; it is not silently downloaded from an untagged development branch.

Releases are published from signed semantic-version tags. GitHub release
immutability, checksummed Python/source artifacts, a digest-pinned gateway image,
and a machine-readable release manifest form the supported supply-chain contract.

## Design boundary

The Frappe app decides whether the current user may read, print, and send a
record. The private gateway has no public TCP port and only accepts signed
requests over a Unix-domain socket. Credentials and linked-device state never
enter the Frappe database, Git repository, normal site backup, or PDF payload. Persist gateway authentication and state and
mount separate protected HMAC and authentication-encryption key files. Pair each
new Linked Device site separately with its owner's QR scan. Installing the app
never enables document-triggered sends, reminders or group copies automatically.
An enabled transport is not proof of a paired or connected account.

## Installation

```sh
: "${SITE:?Set SITE to the selected site name}"
bench get-app --branch v0.1.6 https://github.com/webmoxter/erpnext-whatsapp-connection
bench --site "$SITE" install-app erpnext_whatsapp_connection
bench --site "$SITE" migrate
```

Before installation, verify the signed tag, immutable release attestation and
artifact checksums against the manifest,
pin the gateway by digest from `release-manifest.json`, and follow
[`docs/INSTALLATION.md`](docs/INSTALLATION.md). Never install from a moving branch.

## Compatibility and upgrades

- Supported: Frappe 16 and ERPNext 16 on Python 3.14 and Node 24.
- Each site owns separate settings, templates, history, credentials, and gateway state.
- Upgrade with a protected backup, a signed release, `bench update --reset`, and
  `bench --site <site> migrate`.
- Extension hooks are versioned public API. Breaking changes require a new major version.

See [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md),
[`docs/RELEASES.md`](docs/RELEASES.md), and [`CHANGELOG.md`](CHANGELOG.md).

See [company group copies](docs/GROUP_COPIES.md) for behavior and acceptance
evidence, and [CI](docs/CI.md) for the required checks on the release commit.

## License and provider notice

The add-on is GPL-3.0. The bundled gateway uses Baileys under the MIT
license and can alternatively use Meta's official WhatsApp Business Cloud API.
Baileys is unofficial and may carry account-policy risk. This project prohibits
bulk marketing, number scraping, anti-spam evasion, and sending without a valid
business purpose and recipient consent.

## Keyboard shortcut

On any saved document supported by this app, **Alt + W** opens the same permission-checked WhatsApp composer as **Send by WhatsApp**. It does not queue or send a message until the user explicitly clicks **Send**. The shortcut is scoped to the active form and is part of the app, with regression coverage in CI.
