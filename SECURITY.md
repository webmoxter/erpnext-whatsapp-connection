# Security policy

Please report security vulnerabilities privately to `support@tngsol.com`.
Do not open a public issue containing credentials, phone numbers, message bodies,
QR payloads, authentication state, private PDFs, tenant names, or deployment details.

## Security boundaries

- Every document and report action is permission-checked on the server.
- Recipient numbers must resolve from the permitted customer, contact, or address.
- Optional group copies resolve only from the source company's saved, opt-in
  rule and the current tenant account's joined groups. They require current
  source/company/sender authority, independent history and replay protection.
- Unknown group submission outcomes require reconciliation, never blind retry.
- PDF snapshots are private and their SHA-256 digest is checked before delivery.
- Gateway requests use signed, replay-resistant messages over a Unix-domain socket.
- Provider credentials and linked-device authentication remain outside the Frappe database.
- The gateway must not expose a public TCP listener.

The project does not support unsolicited bulk messaging, recipient scraping,
rate-limit evasion, or bypassing WhatsApp or Meta policies.
# Independent private snapshots

Delivery snapshots have distinct private storage URLs even when two users print
identical PDF bytes. They retain the original PDF and attachment filename. This
does not grant senders access to another user's delivery history or private files.
Normal File validation still runs. Only this app's private delivery attachments
use URL reference checks during rollback/deletion, so equal content at another
URL cannot strand a blob and a shared URL is never removed while referenced.

