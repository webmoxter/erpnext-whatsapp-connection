# Continuous integration

CI and release jobs use standard GitHub-hosted Ubuntu x64 runners. Compute on
these runners is free for public repositories. See [GitHub's runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#standard-github-hosted-runners-for-public-repositories).

| Required check | Evidence |
| --- | --- |
| Frappe application contract | Python compilation, unit and repository tests, full-history secret scan, wheel and source distribution build. |
| Gateway tests | Frozen-lockfile install, gateway tests and JavaScript syntax validation. |
| Real Frappe ERPNext installation | Pinned ERPNext image, installation on a disposable site, repeat migration and native acceptance evidence. |

The CI workflow has read-only repository access. It creates an isolated Compose
project for the integration run and removes its resources afterward. Use test
fixtures and the private capture gateway without production credentials, sites
or WhatsApp accounts.

After merging, check the CI run for the exact commit on `main`. All three jobs
must complete successfully before the authorized signer creates the tag. A
queued, skipped, cancelled or failed check blocks signing. Publication runs
separately with the permissions needed to upload the image and release assets.
Keep the signing key with the authorized signer. See the [release standard](RELEASES.md).
