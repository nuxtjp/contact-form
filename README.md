# Contact form

A standalone Nuxt form module and Rust/WebAssembly Cloudflare receiver. The Nuxt
module is available as [`@nuxtjp/contact-form` on npm](https://www.npmjs.com/package/@nuxtjp/contact-form).
The Graph-based Worker 0.3.0 is a separate source candidate and has not been deployed
to production.
GitHub Actions verifies the Nuxt module and Rust Worker source on pull requests
and main. The full local build and browserless Worker checks are listed below.

## Responsibilities and dependency review

- `packages/nuxt-contact-form`: UI and bounded browser transport; only `@nuxt/kit`
  is a direct production dependency. Nuxt and Vue are provided by the consumer.
  No Nuxt UI, Tailwind, charting, state library or Cloudflare SDK is required.
- `worker/src`: one Rust crate, with inquiry-specific validation separated into
  modules from the Cloudflare adapter. No separate general-purpose core crate
  is invented without a second consumer. `workers-rs` supplies bindings,
  `ipnet` parses CIDRs, RustCrypto implements HMAC/SHA-256; none is reimplemented.
- Zixcel owns Microsoft protocol and provider administration, not this deployed
  application. The portable `zixcel-microsoft-mail` crate is pinned to an immutable
  Git revision; it builds bounded OAuth/Graph messages without importing the
  native administration CLI, SMTP/TLS/MIME stack or credential store. The Worker
  owns HTTPS execution, admission, server-managed recipients and failure handling.
- Crowsi owns credential custody and host authorization. Its current network
  controller is a deny-by-default **host control dry-run**, not an HTTP admission
  library. It is not copied here. Runtime secrets are Cloudflare bindings;
  deployment credentials remain external and must never enter public UI config.
- Site operators own destinations, policies, allowed origins and IP/CIDR values.
  Shared code does not imply shared controllers or unrestricted cross-site access.

## Form

```ts
export default defineNuxtConfig({
 modules: ['@nuxtjp/contact-form'],
 contactForm: { mode: 'preview' }
})
```

Place `<NuxtContactForm />` explicitly. Preview never sends. See the
[package README](packages/nuxt-contact-form/README.md) for live configuration and
[design customization](docs/design.md) for CSS variables, classes and typed slots.

## Worker

Install Rust with `wasm32-unknown-unknown`, `worker-build` **0.8.7**, Node 24 and
pnpm 10.29.3. `worker-build` generates the minimal JS/Wasm runtime bridge; there
is no handwritten JS server, Node server, SMTP server or administrator API token
inside the deployed application.

```sh
pnpm install --frozen-lockfile
pnpm test
pnpm build:module
pnpm typecheck
pnpm security:check
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo check --locked --target wasm32-unknown-unknown
pnpm build:worker
pnpm check:worker
pnpm test:worker
```

Build commands should run sequentially under the host's memory/time/task limits.
The release artifact is distinct from `target/` and contains only the generated
Worker code/Wasm and notices. Local build output is ignored by Git.

`wrangler.jsonc` is deliberately disabled: no routes, Graph identity, limiter, secrets or
enabled sites are supplied. Missing dashboard variables fail closed. `keep_vars` preserves dashboard Text
variables on code deployments; no defaults in the manifest overwrite them. Do not
publish example addresses/CIDRs as live configuration. See
[operations](docs/operations.md) for activation prerequisites and limitations.

Build note: worker-build 0.8.7's optional panic-recovery wrappers fail generation
with the current toolchain (`externref table required for catch wrappers`). The
pinned build uses its official `--no-panic-recovery` switch. A Rust panic fails
that invocation; ordinary admission/provider errors are still explicitly
handled, and unknown delivery is never automatically retried. No custom panic
recovery or runtime is introduced. `--no-opt` skips the optional Binaryen pass;
Cargo release optimization remains enabled.

[npm module release procedure](docs/npm-release.md)

## npm release approval

Maintainers select an existing stable `npm/nuxtjp--contact-form/vX.Y.Z` tag and
its full SHA in **Actions → Request npm release approval** on `main`. The tag
must resolve to that run's `main` commit with successful source verification.
The resulting release run checks the request and prepares the archive without
npm credentials. Only its `npm-public` environment can request the npm OIDC
token, after browser approval. `NPM_BROWSER_PUBLISH_TAG` must match that exact
tag and `NPM_PUBLICATION_MODE` must be `direct`; leave the legacy
`REGISTRY_PUBLISH_ENABLED` unset for this repository. Clear the exact-tag gate
after release verification. A `main` merge or tag creation alone does not
publish a package.
