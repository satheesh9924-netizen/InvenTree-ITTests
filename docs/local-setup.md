# Local InvenTree with Docker (for the API and UI suites)

Source: https://docs.inventree.org/en/stable/start/docker_install/ (production Docker install; no InvenTree source needed).

## One command

```bash
scripts/setup-local-inventree.sh
```

It checks your tools (`scripts/preflight.sh`), downloads the three compose files for the pinned release into `~/inventree-local` (outside the repository), generates random passwords, runs `invoke update`, starts the containers, proves `GET /api/` and `GET /api/user/me/token/` work, creates the admin and view-only users, and writes a git-ignored `.env` in the repository root. To pin a specific release: `INVENTREE_TAG=1.7.5 scripts/setup-local-inventree.sh`.

## What it does, step by step (manual equivalent)

1. Download `docker-compose.yml`, `.env` and `Caddyfile` from `contrib/container/` at the release tag.
2. In that `.env`: set `INVENTREE_TAG` to the release (the default `stable` can drift from the docs), `INVENTREE_EXT_VOLUME`, `INVENTREE_DB_USER`, `INVENTREE_DB_PASSWORD`, and the admin variables `INVENTREE_ADMIN_USER`, `INVENTREE_ADMIN_PASSWORD`, `INVENTREE_ADMIN_EMAIL` (remove the admin variables after the first start, as the docs advise).
3. `docker compose run --rm inventree-server invoke update`
4. `docker compose up -d`; check `docker compose ps`.
5. The site URL is the `INVENTREE_SITE_URL` value in that `.env`. The file defaults to `http://localhost`; the install page text mentions `http://inventree.localhost`. The script uses what the file says.
6. Optional sample data (deletes existing data): `docker compose run --rm inventree-server invoke dev.setup-test -i`
7. View-only user: `scripts/create_viewer.py` creates a group with view rights only, a user in that group, and sets its password through the API.

Start clean: `docker compose down`, then delete the data folder.
