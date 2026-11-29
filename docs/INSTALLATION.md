# Production installation

## 1. Verify the release

Start in a trusted checkout of this repository, such as the previously verified
release, so that Git uses an independently trusted signer list. Run these
commands in Bash with Git, the GitHub CLI, jq, GNU sha256sum and Docker:

```bash
set -euo pipefail
repo=webmoxter/erpnext-whatsapp-connection
tag=v0.1.6

git fetch --no-tags "https://github.com/$repo.git" "refs/tags/$tag:refs/tags/$tag"
bash scripts/verify-release-tag.sh "$tag"
commit=$(git rev-parse "$tag^{commit}")
gh release verify "$tag" --repo "$repo"
assets=$(mktemp -d)
gh release download "$tag" --repo "$repo" --dir "$assets"
(
  cd "$assets"
  for file in *; do
    gh release verify-asset "$tag" "$file" --repo "$repo"
  done
  jq -e --arg commit "$commit" --arg version "${tag#v}" \
    '.schema_version == 1 and .source_commit == $commit and .release == $version' \
    release-manifest.json >/dev/null
  jq -r '.assets | to_entries[] | "\(.value.sha256)  \(.key)"' release-manifest.json \
    | sha256sum --check --strict
)
manifest="$assets/release-manifest.json"
image=$(jq -er '.gateway_image | select(test("^ghcr[.]io/webmoxter/erpnext-whatsapp-connection-gateway@sha256:[0-9a-f]{64}$"))' "$manifest")
docker pull "$image"
test "$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$image")" = "$commit"
test "$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.version"}}' "$image")" = "${tag#v}"
```

Use the resulting `$image` value, including its digest, as the gateway image in
your service definition. GitHub verifies the manifest as an attached release
asset. The manifest separately records the SHA-256 of each Python and source
artifact. See [GitHub release verification](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity).

## 2. Back up the site

Create and verify a complete database and private/public file backup before
installing or upgrading the application.

## 3. Install the Frappe application

Use a Frappe 16 bench with ERPNext 16 available and installed on the selected
site. Bench reads both application dependencies from the packaging metadata.
For Pilot, set `BENCH` and `SITE` to the selected bench and site names. Use
the `commit` obtained from the verified tag in step 1. Pilot's `--commit` option
pins the import to that revision and keeps the normal dependency checks enabled.

```sh
: "${BENCH:?Set BENCH to the selected Pilot bench name}"
: "${SITE:?Set SITE to the selected site name}"
: "${commit:?Verify the release in step 1 first}"
pilot -b "$BENCH" get-app https://github.com/webmoxter/erpnext-whatsapp-connection --branch main --commit "$commit"
pilot -b "$BENCH" install-app "$SITE" erpnext_whatsapp_connection
pilot -b "$BENCH" frappe --site "$SITE" migrate
pilot -b "$BENCH" list-site-apps "$SITE"
```

See the [Pilot command reference](https://github.com/frappe/pilot/blob/develop/docs/commands.md).
On a Bench CLI-managed installation, run the following from the target bench:

```sh
: "${SITE:?Set SITE to the selected site name}"
bench get-app --branch v0.1.6 https://github.com/webmoxter/erpnext-whatsapp-connection
bench --site "$SITE" install-app erpnext_whatsapp_connection
bench --site "$SITE" migrate
```

## 4. Deploy the gateway

Run the gateway image from the exact digest in the release manifest, not a
mutable image tag. The app and gateway communicate through a private Unix
socket; no public TCP port is needed. Mount:

- a private Unix-socket directory shared only with Frappe web/workers;
- a persistent linked-device authentication volume;
- a persistent encrypted state volume;
- a 32-byte-or-longer HMAC secret file;
- a separate 32-byte-or-longer authentication-encryption secret file.

Do not publish a TCP port. The gateway refuses sockets outside
`/run/erpnext-whatsapp`.

Persist authentication and state across container restarts and image upgrades.
Keep site authentication isolated; never copy existing linked-device
authentication automatically into a new site.

Set matching `ERPNEXT_WHATSAPP_SOCKET` and
`ERPNEXT_WHATSAPP_HMAC_KEY_FILE` paths in Frappe web, worker, and scheduler
processes, with the same socket and HMAC key available to the gateway. Mount a
separate authentication-encryption key file for the gateway's
`ERPNEXT_WHATSAPP_MASTER_KEY_FILE`. Restrict access to these independent files
and their parent directories. Environment variables may contain file paths,
never secret contents. Secret contents must not enter environment variables,
site configuration, logs, source control or normal site backups. Protect
gateway storage and any separately authorized recovery material independently.

## 5. Configure and verify

Grant `ERPNext WhatsApp Manager` only to authorized administrators and
`ERPNext WhatsApp Sender` only to approved senders. Frappe v16 rebuilds roles
from assigned Role Profiles when a User is saved, so direct role additions may
disappear. In the native Role Profile doctype, create supplemental profiles
containing only the required connector role (one Sender profile and one Manager
profile). On each individually approved User, retain the existing business Role
Profiles and add the appropriate supplemental profile in the Role Profiles
table. Save, reopen and confirm the effective roles; confirm document/report
read and print permissions separately. Do not modify a shared business profile
to grant connector access to everyone. The generic app creates connector roles,
not tenant-specific Role Profiles or user assignments.

Configure one provider. For Linked Device, the authorized account owner must
scan a fresh QR for each new site; do not automatically copy existing
authentication. Check the actual connection status: enabling the transport
does not mean WhatsApp is paired or connected. After explicit pairing, perform
a manual authorized internal test send and confirm the private PDF checksum
and delivery-history entry before normal use.

A new installation must not automatically enable document-triggered sends,
reminders or company group copies. Keep group copies opt-in and verify
per-company authorization before any deliberate activation. Preserve existing
approved settings on upgrades; do not reset or expand them automatically.

## Upgrade and rollback

Upgrade only from a signed immutable tag and run `migrate`. If a database
migration fails, stop sending and restore the protected pre-upgrade backup with
the former pinned application and gateway image. Never delete delivery history
to make an upgrade pass.
