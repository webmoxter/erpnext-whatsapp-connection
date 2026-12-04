## Unreleased — opt-in customer document notifications (experimental)

- Add disabled-by-default, per-company rules for submitted Sales Invoices and customer Receive Payment Entries.
- Offer approval-required requests or explicitly enabled automatic dispatch, with manager-only approval/rejection.
- Require Customer consent, validated linked recipient and consent evidence, plus source/Company/print authorization checks.
- Revalidate content, permissions and consent before dispatch; block stale or revoked requests.
- Use deterministic site-local request keys, protected approval state, existing private PDF delivery and after-commit queue.
- Prevent automatic extra company-group copies; preserve manual Send by WhatsApp, retries and group-copy behavior.
- Add read-only Pilot compatibility preflight, repeated-migrate installation checks and offline automation tests.
- This is **not a signed release** and has not been tested against a live Pilot gateway or WhatsApp provider.

# Changelog

This project follows Semantic Versioning.

## 0.1.7

- Wait up to 20 seconds for a linked-device connection to open before sending
  an individual delivery after a reconnect. Pairing remains asynchronous.
- Fail without sending on timeout, a QR requirement or authentication failure;
  remove readiness listeners on every completion path.
- Add isolated reconnect, timeout, tenant-boundary and no-duplicate-part tests.
- No dependency, document/report permission, automatic retry or group changes.

## 0.1.6

- Declare ERPNext 16 as a Bench application dependency, matching the existing
  `required_apps` hook and retaining the Frappe 16 range.
- Add a site-independent AST/TOML dependency contract regression test.
- Refresh signed-tag installation examples, persistent gateway and pairing
  guidance, and targeted Role Profile access instructions.
- Run CI and publication on standard GitHub-hosted Ubuntu runners for this
  public repository. Require all three checks on the exact release commit.
- No document/report sending, permission, provider or consumer-adapter behavior
  changes. No automatic sending, reminders or group-copy enablement.

## 0.1.5 — release preparation

- Add opt-in, company-specific Linked Device group copies and joined-group
  selection in WhatsApp settings, with current company/source/sender checks.
- Separate copy history, private snapshots and retry identity from the primary;
  block uncertain group submission replay using durable per-part checkpoints.
- Preserve configured zero retries and keep existing installations disabled.
- Route trusted ordinary CI to the separately registered GCP WhatsApp test lane;
  retain signed immutable publication controls and public-fork isolation.
- Prepare native Warehouse Type prerequisites for the disposable Company
  preservation fixture, retaining native validation and rollback on errors.
- Require actual enabled-group native document/report/RQ/browser acceptance and
  strict evidence, with isolated signed local capture and no live recipients.
- Version the composer browser asset from source, enforce native report and
  Company admission, and distinguish uncertain-copy reconciliation from retry
  exhaustion while excluding those records from scheduled retries.
- Use native selectable tree leaves in the isolated customer/item fixture.
- Supply the fresh-site selling Price List prerequisites and execute native
  migration jobs ahead of the exact expected delivery without purging queues.
- Bind built-in report customer scope to the native `party` field and its
  Link/MultiSelectList shape; reject empty, multiple and invalid selections.

Native end-to-end group delivery/browser acceptance remains pending. Signing,
publication and consumption remain blocked until that acceptance is complete;
this preparation entry does not publish artifacts or claim live delivery proof.

## 0.1.4

- Enforce a hard delivery-attempt ceiling of one initial attempt plus the configured automatic retries.
- Stop exhausted deliveries from retaining a stale retry timestamp that can trigger repeated scheduler enqueueing.
- Prevent duplicate or stale workers from bypassing Processing state or retry backoff.
- Claim due retries before enqueueing and restore retry eligibility if enqueueing itself fails.

## 0.1.3

- Allow a registered report adapter to provide a permission-checked PDF renderer.
- Exclude hidden report columns from the generic PDF fallback.

## 0.1.2

- Normalize gateway submission and acknowledgement timestamps before storing
  them in Frappe Datetime fields.

## 0.1.1

- Establish TNGSol.com as the sole public project owner, original Git initiator,
  product brand, and maintainer.

## 0.1.0

- Add permission-checked WhatsApp delivery for supported ERPNext documents and reports.
- Add customer/contact number selection, editable templates, print-format selection,
  PDF preview, a durable queue, retries, and delivery history.
- Add linked-device and official WhatsApp Business Cloud API transports.
- Add public adapter contracts for custom documents, reports, and transports.
- Add a private Unix-socket gateway with signed replay-resistant requests.
- Add signed, immutable, checksummed release publication.
