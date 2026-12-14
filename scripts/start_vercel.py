"""Start the container on Vercel with a shared account database and temporary index."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys
import tempfile

if __package__:
    from .start_space import PROJECT_ROOT, main as start_space
else:
    from start_space import PROJECT_ROOT, main as start_space


def main() -> int:
    database_url = os.getenv("NYAYASETU_ACCOUNTS_DATABASE_URL") or os.getenv("DATABASE_URL")
    if not database_url:
        print("A PostgreSQL DATABASE_URL is required for persistent accounts.", file=sys.stderr)
        return 1

    bundled_index = PROJECT_ROOT / "data" / "processed" / "chroma"
    if not (bundled_index / "chroma.sqlite3").is_file():
        print("The bundled legal source index is missing.", file=sys.stderr)
        return 1

    scratch = Path(tempfile.mkdtemp(prefix="nyayasetu-"))
    index = scratch / "chroma"
    shutil.copytree(bundled_index, index)
    os.environ["NYAYASETU_ACCOUNTS_DATABASE_URL"] = database_url
    os.environ["VECTOR_DB_PATH"] = str(index)
    os.environ["FACT_LEDGER_DB_PATH"] = str(scratch / "fact_ledger.sqlite3")
    os.environ["HOME"] = str(scratch)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["NYAYASETU_HOSTED"] = "1"
    # Vercel's request-body limit is 4.5 MB. Keep Streamlit's uploads below it.
    return start_space(frontend_options=["--server.maxUploadSize=4"])


if __name__ == "__main__":
    raise SystemExit(main())
