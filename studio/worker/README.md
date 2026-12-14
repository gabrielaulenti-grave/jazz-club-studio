# Authenticated studio editing

The public GitHub Pages editor remains usable for local drafts and JSON import/export. This Cloudflare Worker serves the same automatically updated HTML on a separate, Access-protected origin and exposes only one authenticated write operation: saving the layout patch to `studio/layout_patch.json` on the main branch.

## One-time setup

1. In Cloudflare Workers & Pages, create a Worker from the private GitHub repository `gabrielaulenti-grave/jazz-club-studio` (branch main). Grant Cloudflare access to this repo only. Root directory: `studio/worker`. Worker name: `jazz-club-studio`. Deploy command: `npx wrangler deploy`. No build command is needed.
2. Enable Cloudflare Access for this Worker's production workers.dev address. Use a policy allowing only your own email address, not an entire email domain. Keep preview URLs disabled. If Zero Trust has not been enabled, configure it first.
3. In Zero Trust > Access > Applications, open the Worker application and copy its Application Audience (AUD) and your team domain (e.g. example.cloudflareaccess.com).
4. In GitHub Settings > Developer settings > Personal access tokens > Fine-grained tokens, create an expiring token restricted to this repository, with Contents: Read and write and Metadata: Read. No Actions, Workflows, Administration or account-level scopes are required. Never send this token in chat or commit it.
5. In the Worker settings under Variables and Secrets, set `GITHUB_TOKEN` as a **secret**, `ACCESS_TEAM_DOMAIN` (hostname only), `ACCESS_AUD` and `OWNER_EMAIL`. The Worker fails closed until all four values are configured. GitHub tokens can write other content in the allowed repo; the Worker constrains its own API to the exact patch path.
6. Open the deployed workers.dev address, sign in via Access, then import any local JSON draft. Press Save to project. No copy/paste or GitHub confirmation is required. The public Pages URL remains available separately; local drafts are origin-specific.

## Safety and behavior

- Access JWT signature, issuer, audience, expiry and owner email verified in Worker. Do not disable Access.
- The Worker serves a fixed upstream Pages frontend and fetches the latest patch from GitHub, not a cached project layout.
- Only same-origin JSON saves are accepted. Schema, object IDs, numeric bounds and conservative collision checks run before writes; Blender repeats validation independently.
- GitHub file SHA is used for optimistic revision checks. On conflict, export the draft, reload and reconcile. A stale browser draft cannot silently replace a newer revision.
- The patch commit triggers the existing Blender validation and Pages release workflows. A successful commit is not yet a successful Blender build.
- No repository token is returned to the browser. Rotate the token before expiry in Worker settings.
- No deployment or end-to-end authentication has been verified yet. Unit tests: `node --test studio/worker/test.mjs`.
