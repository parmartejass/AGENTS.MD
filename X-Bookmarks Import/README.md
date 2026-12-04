# X Bookmarks Import (local workflow)

OAuth 2.0 PKCE helper exporting your X bookmarks into `data/` (gitignored). X API capability planning stays with **`docs/agents/governance/skills/x-api-data-access/`**; this folder ships no second copy.

## Setup

1. Create a developer app with an OAuth 2.0 client ID and secret.
2. Supply `X_CLIENT_ID` and `X_CLIENT_SECRET` as process variables or in an untracked `.env`. `x_runtime.load_env` uses the first `.env` found upward from the script directory (a repo-root `.env` only when no nearer one exists); process variables win and files are not merged.
3. Run `cd "X-Bookmarks Import" && python3 fetch_bookmarks.py`. The first run opens a browser; the token is stored in **`.x_token.json`** (gitignored).

## Layout

- `fetch_bookmarks.py`: entrypoint; `DAYS_BACK`, `OUTPUT_DIR`, and `TOKEN_FILE` own lookback and output locations.
- `x_bookmarks_auth.py`, `x_bookmarks_bookmarks.py`, `x_runtime.py`: auth, API, and shared IO, HTTP, and logging helpers.
- `skills/x-research/`, `skills/governance-autoresearch/`: workspace research interfaces; governance stays with root `AGENTS.md` and `Orchestration.md`.
- `data/`: outputs only; never commit.
