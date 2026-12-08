# Contact form npm release

This workflow releases only the Nuxt module `@nuxtjp/contact-form`. It does not
deploy the shared Cloudflare Worker, change Microsoft Graph configuration, or
release the Rust workspace.

1. When package content warrants a release, change the module manifest version,
   update the lockfile as needed, and review the release PR. Wait for
   [Verify contact form source](../.github/workflows/verify.yml) to succeed for
   the exact merged `main` commit.
2. Keep the `npm-public` GitHub Environment protected by required reviewers and
   the release tag ruleset. Before the first approved run, configure the npm
   Trusted Publisher for GitHub Actions: owner `nuxtjp`, repository
   `contact-form`, workflow `publish-npm.yml`, environment `npm-public`, and
   allowed action `npm publish`. Do not enable dist-tag management or supply an
   npm access token. Complete the first validated publication within two days
   of setting up the publisher.
3. Keep `REGISTRY_PUBLISH_ENABLED` disabled until the trust and GitHub
   protection settings are verified. For the approved release, set it to
   `true` and set `NPM_PUBLICATION_MODE` to `direct`. Push
   `npm/nuxtjp--contact-form/v<version>` at the reviewed commit. The version
   must match the stable manifest version and be absent from the existing
   package on npm. Do not move a published tag or re-upload an existing version.

The uncredentialed preparation job packages only the built module on a
GitHub-hosted runner, inspects the archive, and binds it to the tag, source SHA,
package identity, and SHA-256. Publication verifies that exact artifact ID and
hash before using short-lived OIDC credentials, publishes provenance, and checks
the official registry SHA-512 integrity against the artifact. GitHub Environment
approval is separate from npm authentication; direct Trusted Publishing avoids
a second npm staging approval and does not bypass GitHub reviewers.

Merging the workflow does not configure trust, create a tag, or publish an
artifact. An already published version is not a live acceptance test.
