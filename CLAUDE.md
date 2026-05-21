# Workato API reference repo

This repo is **reference material for the Workato Platform API**, not Workato source. It bundles two views of the same surface:

- `workato_api_docs/` — scraped HTML mirror of `docs.workato.com/en/workato-api`. **Canonical source**; HTML wins on conflicts.
- `openapi/` — OpenAPI 3.0.3 spec **derived** from the HTML. Machine-readable, but hand-curated.

## Where to look things up

| Need | File |
|---|---|
| List of resources / tag index | `openapi/index.yaml` |
| Endpoints + schemas for one resource | `openapi/resources/<resource>.yaml` |
| Curl examples, prose, rate-limit tables | `workato_api_docs/en__workato-api__<resource>.html` |
| Auth scheme, common params, error responses, server list | `openapi/_common.yaml` |

When the YAML is ambiguous or contradicts the HTML, the HTML is the source of truth — the OpenAPI is a derived view and may lag.

## Auth & region

- **First-time setup**: `cp .envrc.sample .envrc`, fill in your token, then `direnv allow`.
- Bearer token is in `$WORKATO_API_TOKEN`, loaded by `direnv` from `.envrc`. Invoke API calls via `direnv exec . sh -c '...'` so the var is in scope.
- **This workspace is on the JP region**: `https://app.jp.workato.com`. A `401 Unauthorized` from `https://www.workato.com` means you defaulted to US — switch hosts, not tokens.
- Six regional servers are listed in `openapi/_common.yaml`. Pick one and stay on it for the session.
- Verify with: `curl -H "Authorization: Bearer $WORKATO_API_TOKEN" https://app.jp.workato.com/api/users/me` — returns workspace info including `root_folder_id`.

## Non-obvious gotchas

- **Data tables: `optional` is required on every schema field** even though `openapi/resources/data-tables.yaml` only lists `[type, name]` in `required:`. Omitting it returns `Missing parameter optional`. Set `"optional": true|false` on every column.
- **`folder_id` cannot be the root folder.** `GET /api/users/me` returns `root_folder_id`, but passing it to `POST /api/data_tables` (and other create endpoints) returns `Folder can't be assigned to the root folder`. List sub-folders with `GET /api/folders` and use one of those.
- **Data-table record APIs use a different URL prefix** (`/api/v1/tables/...`) than table-management (`/api/data_tables`), and may require a regional data-tables host distinct from the workspace host — calling on the workspace host can return 403. Per-resource rate limit is 60 req/min (`openapi/resources/data-tables.yaml:15`).
- **`folder_id` is required when creating recipes/connections as of 2026-05-07** (`openapi/resources/recipes.yaml:133`, `openapi/resources/connections.yaml:279`). Always supply it.
- **List-response envelopes are not uniform.** Don't assume a `data.` wrapper:
  - recipes → `{items, count, page, per_page}`
  - connections → bare array
  - data-tables → `{data: [...]}`
  - data-table records (v1) → `{schema, data, count, limit}`
- **Pagination** (`openapi/_common.yaml`): standard endpoints use `page` (1-indexed) + `per_page` (default 100, max 100). Data-table records use cursor-based `continuation_token` + `limit`.
- **Standard error responses** live in `openapi/_common.yaml`: 401 / 403 / 404 / 422 / 429, all using `ErrorResponse` (`{id, message, errors[]}`).

## Workflow

- The token targets a shared sandbox workspace (`tomomichi.noguchi+test`). Before any mutating call (create/update/delete on recipes, connections, data tables, etc.), confirm with the user. Read-only calls (`GET /api/users/me`, `GET /api/folders`, list endpoints) are fine without confirmation.
- Never echo `$WORKATO_API_TOKEN` to the terminal or commit anything from `.envrc`.

## Regenerating the OpenAPI spec

`openapi/resources/*.yaml` is hand-derived from the scraped HTML. When the user wants to refresh the spec to match upstream changes:

1. They run `python xiazai.py` to re-scrape HTML into `workato_api_docs/`.
2. `git diff workato_api_docs/` shows which resource pages changed.
3. For each changed page, regenerate the matching `openapi/resources/<resource>.yaml`. There is no automated converter — this is a Claude task.

When asked to regenerate a resource YAML:
- Read the changed HTML page in `workato_api_docs/en__workato-api__<resource>.html`.
- Read the existing `openapi/resources/<resource>.yaml` to mirror its style and structure.
- Read `openapi/_common.yaml` — security, common params, error responses, and servers are referenced via `$ref: "../_common.yaml#/components/..."`. Do not inline them.
- Preserve per-resource envelope shapes, `additionalProperties: true` where present, and the gotchas in the section above (e.g. data-table `optional` on every column).
