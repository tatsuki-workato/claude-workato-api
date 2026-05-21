# Workato API reference repo

This repo is **reference material for the Workato Platform API**, not Workato source. It bundles two parallel sources:

- `openapi/` — OpenAPI 3.0.3 spec (machine-readable, canonical for schemas).
- `workato_api_docs/` — scraped HTML mirror of `docs.workato.com/en/workato-api` (human-readable, has curl examples and prose).

## Where to look things up

| Need | File |
|---|---|
| List of resources / tag index | `openapi/index.yaml` |
| Endpoints + schemas for one resource | `openapi/resources/<resource>.yaml` |
| Curl examples, prose, rate-limit tables | `workato_api_docs/en__workato-api__<resource>.html` |
| Auth scheme, common params, error responses, server list | `openapi/_common.yaml` |

When the YAML is ambiguous (descriptions vs. `required:` mismatch, optional/required wording, unusual envelopes), consult the matching HTML file — it has examples the spec omits.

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
- `xiazai.py` is a one-off scraper that re-downloads the HTML docs from `docs.workato.com`. Not part of the API surface — ignore unless explicitly refreshing docs.
