# Vercel deployment

The Vercel deployment runs the Streamlit UI and its loopback-only FastAPI service
in one container. `Dockerfile.vercel` builds a small multilingual E5 retrieval
index from the bundled starter sources. This uses a different embedding model
from the local BGE-M3 setup, so retrieval results can differ. The image builds a
fresh retrieval evaluation for its Accuracy Meter.

Create a deployment bundle with `python scripts/prepare_vercel_bundle.py`. The
printed directory contains application code and starter data, but excludes the
local `.env`, uploaded documents, local account databases, and generated files.
Run the Vercel CLI from that directory or link it to the intended Vercel project.

Connect a PostgreSQL database to the project and set these Vercel environment
variables for each deployment environment:

- `DATABASE_URL`: a PostgreSQL connection URL; the Neon integration supplies it.
- `GROQ_API_KEY`: the Groq key used by the legal assistant; mark it sensitive.
- `PORT`: `7860`, so Vercel routes traffic to the container's Streamlit server.

Deploy with `vercel deploy --prod` after the project and its database are linked.
The container refuses to start without `DATABASE_URL`; it never silently falls
back to temporary accounts. Accounts created in the hosted app are separate from
existing local SQLite accounts. Password recovery is not available.

Vercel's request limit restricts uploads to 4 MB in this configuration. Drafts,
documents, and the browser session remain temporary and can be lost when a
connection or instance ends; download drafts regularly. The optional fact ledger
is disabled unless separately configured and its container-local storage is not
durable. This is a prototype, not a production multi-user security design.
