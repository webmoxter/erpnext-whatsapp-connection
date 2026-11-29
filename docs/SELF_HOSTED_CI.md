# GCP test runner

Ordinary CI requires a repository-authorized Linux x64 runner carrying all of
`self-hosted`, `linux`, `x64`, `gcp`, `whatsapp-ci`. A runner registered only to
another repository is not eligible. Keep any existing runner/service intact;
register an additional service in a separate directory and OS account, or use
an approved organization runner group explicitly accessible to this repository.

An administrator must open this repository's Settings → Actions → Runners →
New self-hosted runner, select Linux x64, and follow GitHub's current versioned,
checksummed installation commands **on the approved GCP CI host**. Configure
the runner with `gcp,whatsapp-ci` custom labels and a distinct service name,
such as `whatsapp-gcp-ci-01`. Registration uses GitHub's short-lived runner
registration token; do not create/store a new PAT, reuse another runner's
credentials, print the token, or place it in source/logs/artifacts.

The host needs Docker with Compose, Git, curl, Python/Node setup-action
prerequisites and sufficient free disk for one isolated Frappe image/site.
Run as a dedicated non-root CI account with its own writable home/tool cache.
Do not copy production databases, keys, WhatsApp authentication, signing keys
or live credentials to this account. Limit its access to this repository's
trusted CI workflows. Public fork pull requests are deliberately not executed
on the self-hosted lane; missing fork validation is not a passing check.

The three ordinary jobs may queue sequentially on a single runner. Docker
projects remain unique to run/attempt, with guarded project-scoped cleanup;
never prune another project's volumes, stop an existing repository's runner,
or run the tests against live sites. Do not assign publication privileges to this ordinary test lane. No
GitHub-hosted runner is required for ordinary CI or release publication.

Before declaring CI ready, verify the service is online for **this repository**,
all selected checks actually execute, and the real Frappe integration passes.
Workflow labels alone are not evidence of a registered/working runner.

## Separate release runner

The publication workflow requires all of `self-hosted`, `linux`, `x64`, `gcp`
and `whatsapp-release`. Do not add this label to the ordinary test runner.
Use a separate isolated, repository-authorized Linux x64 runner on an approved
non-production CI host, preferably a fresh ephemeral machine for each release.
Provision Git, Docker with Buildx, Compose, GitHub CLI, jq, curl, SSH signature
verification tools, and Python/Node setup-action prerequisites. Never share a
Docker daemon or writable workspace with untrusted builds or a production host.

Because the repository is public, runner labels alone are not a security
boundary. Restrict privileged runner access to the trusted release workflow
where supported, register it only for a reviewed, authorized release, and
do not execute untrusted PRs or arbitrary branch jobs on it. Keep signing keys
with the authorized signer, outside the runner. Use only the workflow-scoped
GitHub token for publication; never embed a PAT or credential in the repository.
Remove the dedicated release runner after publication and verification.

First run all three mandatory ordinary CI jobs on the exact release source
commit. A missing, queued, cancelled or failed check is a blocker. Only then
may the authorized signer create a signed annotated tag and trigger the
existing immutable release workflow. No check may be substituted by a manual
success status or skipped to accommodate unavailable runners. The release lane
reruns the release checks and creates a fresh versioned, digest-pinned image,
manifest and immutable release. If the release runner is unavailable, stop
without publishing. GitHub remains the source repository, check-result record,
workflow coordinator, registry and immutable release host; compute runs on
self-hosted infrastructure, not GitHub-hosted runners.
