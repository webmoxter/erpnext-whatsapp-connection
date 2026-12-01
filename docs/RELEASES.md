# Release standard

Production releases use signed annotated tags named `vMAJOR.MINOR.PATCH`.

The additional release signer approved on 2026-12-01 has fingerprint
`SHA256:QMMEwqkKBptpbFxCLS250v34eDZjJP7wTmreu16xEVU`.
The previous public signer remains trusted so historical releases can still be
verified. No private key is included in the repository or CI. Consumers adding
a signer must verify its fingerprint through independently authenticated access;
a new key's signature alone is not evidence that the key should be trusted.

CI and publication use separate jobs on standard GitHub-hosted Ubuntu runners.
Before signing, verify that **Frappe application contract**, **Gateway tests**
and **Real Frappe ERPNext installation** all succeeded on the exact commit on
`main`. The release signer creates the annotated tag outside Actions and pushes
it to start publication. See [CI](CI.md).

The release workflow:

1. verifies the tag against `release/trusted-release-signers` and requires the
   three successful exact-commit CI checks;
2. reruns Python, repository, gateway, syntax, package, and secret checks;
3. builds the Python wheel, source distribution, and tagged source archive;
4. publishes the gateway under a unique semantic version and source-commit tag;
5. records the gateway digest and every asset SHA-256 in `release-manifest.json`;
6. creates a draft release with every asset, then publishes it atomically.

Repository-level immutable releases must remain enabled. GitHub then locks the
tag and assets and generates a release attestation. A release fails closed if the
tag or image identity was previously used.

Consumers must verify the GitHub release attestation, manifest commit, artifact
checksums, and gateway digest before installation. The [installation guide](INSTALLATION.md)
includes the commands.
