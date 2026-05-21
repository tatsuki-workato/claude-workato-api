# Workato Platform API — reference

A reference library for the [Workato Platform API](https://docs.workato.com/en/workato-api). Bundles two views of the same surface:

- **`workato_api_docs/`** — scraped HTML mirror of `docs.workato.com/en/workato-api`. **Canonical source.**
- **`openapi/`** — OpenAPI 3.0.3 spec **derived** from the HTML. Machine-readable, but a hand-curated view of what's in the HTML.

This is not the Workato product. It's a snapshot you can read offline, feed to tooling, and use as context when calling the API.

## Quick start

```sh
git clone <this-repo>
cd workato_api
cp .envrc.sample .envrc
# edit .envrc and paste your Workato API token
direnv allow
```

Verify auth (replace the host with your region — see `openapi/_common.yaml` for the full list):

```sh
curl -H "Authorization: Bearer $WORKATO_API_TOKEN" \
  https://app.jp.workato.com/api/users/me
```

A 401 from `https://www.workato.com` (the US default) means you're on the wrong region — switch hosts, not tokens.

## Layout

```
openapi/
  index.yaml              # tag list / resource directory
  _common.yaml            # security, common params, error responses, server list
  resources/*.yaml        # one file per API resource (35 files)
workato_api_docs/         # scraped HTML, one file per resource page
xiazai.py                 # the scraper that produced workato_api_docs/
CLAUDE.md                 # orientation for Claude Code sessions — non-obvious gotchas
.envrc.sample             # template for direnv-loaded API token
```

## Refreshing the spec

The HTML and OpenAPI in this repo are a snapshot. Workato updates their docs from time to time; here's how to bring this repo back in sync.

1. **Re-scrape the HTML** (one-time dependency install: `pip install requests beautifulsoup4`):
   ```sh
   python xiazai.py
   ```
   This repopulates `workato_api_docs/`.

2. **See what changed**:
   ```sh
   git diff --stat workato_api_docs/
   ```

3. **Regenerate the affected OpenAPI files**. The OpenAPI under `openapi/resources/` is hand-derived from the HTML — there is no automated converter. For each changed HTML page, update the matching `openapi/resources/<resource>.yaml` to reflect what the HTML says.

   The easiest way is to ask Claude Code: open the changed HTML and the existing YAML, and have Claude rewrite the YAML to match. The conventions the regenerated YAML must preserve:
   - `$ref` to `../_common.yaml` for security schemes, common parameters, and error responses (do not inline them).
   - Match the existing envelope shape per resource (recipes uses `{items, count, page, per_page}`; connections returns a bare array; data-tables uses `{data: [...]}`; data-table records use `{schema, data, count, limit}`).
   - Keep `additionalProperties: true` on response schemas where the existing files have it.
   - Keep the per-resource quirks documented in `CLAUDE.md` (notably: `optional` is required on every data-table column even though the spec marks it optional).

4. **Commit HTML + YAML together** so future diffs stay legible.

## See also

- [`CLAUDE.md`](./CLAUDE.md) — orientation for Claude Code sessions: auth, region, non-obvious gotchas (read this if you're going to make actual API calls).
- [Workato API docs (upstream)](https://docs.workato.com/en/workato-api) — the canonical source.
