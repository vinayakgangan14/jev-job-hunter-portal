# JEV Job Hunter Portal

Install the Python dependencies with `python -m pip install -r requirements.txt`.

## Local development

Run `python -m uvicorn backend.app:app --port 3000` from the repository root.
By default the local app uses `data/jobs.db`. Set `JEV_DATA_DIR` to a stable,
writable directory to keep your working data outside the checkout. A new
directory starts with a copy of the bundled database.

For local development without an automatic live harvest at startup, run
`VERCEL=1 python -m uvicorn backend.app:app --port 3000`. This uses
`.jev-data/` for local SQLite storage unless you set `JEV_DATA_DIR`.

To configure local environment variables, copy `.env.example` to `.env` and
run `python -m uvicorn backend.app:app --port 3000 --env-file .env`.
An empty `DATABASE_URL` keeps local SQLite enabled. Keep the real `.env` file private.

## Vercel deployment

Set `DATABASE_URL` (or `POSTGRES_URL`) in the Vercel project's environment
variables to a persistent PostgreSQL connection string from your database
provider. For Supabase on Vercel, copy the Session pooler connection string
from the Supabase Connect dialog, then redeploy after saving. `DATABASE_URL`
takes precedence over all fallback variables. Check `/api/stats` on the
deployed domain to verify the database connection. Use a database dedicated to this portal or an isolated schema, with
permission to create and update tables. Use the same database across
production redeployments and a separate database for preview deployments.

On first startup, an empty PostgreSQL job table is seeded from the bundled
SQLite database. Later starts retain synced jobs, application dates, statuses,
and new outbox entries. Previous Vercel instances used temporary storage. To
preserve any additional records still in an old instance, export its SQLite
database before it is recycled. Records from a discarded instance can only be
recovered from an existing backup.

For Gmail on Vercel, configure `GMAIL_APP_PASSWORD` and `GMAIL_SENDER` in
the project's environment variables so they are available to every instance.
Generated documents can be regenerated from the saved job record.
