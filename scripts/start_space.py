"""Container startup launcher for FastAPI + Streamlit (e.g. Hugging Face Spaces)."""

from __future__ import annotations

import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = os.getenv("NYAYASETU_BACKEND_PORT", "8000")
BACKEND_HEALTH_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}/health"


def _set_default_env() -> dict[str, str]:
    """Build subprocess environment with safe production defaults."""
    env = os.environ.copy()
    existing_pythonpath = env.get("PYTHONPATH", "")
    root_str = str(PROJECT_ROOT)
    env["PYTHONPATH"] = (
        f"{root_str}{os.pathsep}{existing_pythonpath}"
        if existing_pythonpath
        else root_str
    )
    defaults = {
        "APP_ENV": "production",
        "LEGAL_DOMAIN": "consumer",
        "STATE": "Karnataka",
        "VECTOR_DB_PATH": "data/processed/chroma",
        "EMBEDDING_MODEL": "BAAI/bge-m3",
        "RERANKER_ENABLED": "false",
        "RERANKER_MODEL": "BAAI/bge-reranker-v2-m3",
        "GROQ_BASE_URL": "https://api.groq.com/openai/v1",
        "GROQ_MODEL": "openai/gpt-oss-20b",
        "LEGAL_API_URL": f"http://{BACKEND_HOST}:{BACKEND_PORT}",
    }
    for key, value in defaults.items():
        env.setdefault(key, value)
    return env


def _ensure_corpus_indexed(env: dict[str, str]) -> None:
    """Build and index the starter corpus if no Chroma database exists yet."""
    vector_db_dir = Path(env["VECTOR_DB_PATH"])
    if not vector_db_dir.is_absolute():
        vector_db_dir = PROJECT_ROOT / vector_db_dir
    if (vector_db_dir / "chroma.sqlite3").is_file():
        return

    (PROJECT_ROOT / "data/processed").mkdir(parents=True, exist_ok=True)
    commands = [
        [sys.executable, "scripts/build_consumer_corpus.py"],
        [sys.executable, "scripts/index_consumer_corpus.py"],
        [
            sys.executable,
            "scripts/index_consumer_corpus.py",
            "--input",
            "data/seed/official_housing_tenancy_demo.jsonl",
        ],
        [
            sys.executable,
            "scripts/index_consumer_corpus.py",
            "--input",
            "data/seed/statutory_excerpts.jsonl",
        ],
    ]
    for command in commands:
        subprocess.run(command, cwd=PROJECT_ROOT, env=env, check=True)


def _wait_for_backend(backend: subprocess.Popen[bytes], timeout_seconds: float = 60.0) -> None:
    """Wait until FastAPI responds on /health or exits prematurely."""
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if backend.poll() is not None:
            raise RuntimeError(f"FastAPI backend exited early with code {backend.returncode}.")
        try:
            with urlopen(BACKEND_HEALTH_URL, timeout=2) as response:
                if response.status == 200:
                    return
        except (URLError, OSError):
            time.sleep(0.5)
    raise RuntimeError("Timed out waiting for FastAPI backend /health.")


def _terminate_process(proc: subprocess.Popen[bytes] | None) -> None:
    """Gracefully terminate a child process, forcing kill on timeout."""
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


def main(*, frontend_options: list[str] | None = None) -> int:
    """Start the FastAPI backend and Streamlit frontend and supervise both."""
    env = _set_default_env()
    _ensure_corpus_indexed(env)

    backend = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "backend.app.main:app",
            "--host",
            BACKEND_HOST,
            "--port",
            BACKEND_PORT,
        ],
        cwd=PROJECT_ROOT,
        env=env,
    )

    frontend: subprocess.Popen[bytes] | None = None

    def _handle_signal(_signum: int, _frame: object) -> None:
        _terminate_process(frontend)
        _terminate_process(backend)
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    try:
        _wait_for_backend(backend)
        port = env.get("PORT", "7860")
        if frontend_options is None:
            frontend_options = ["--server.enableCORS=false", "--server.enableXsrfProtection=false"]
        frontend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "frontend/app.py",
                "--server.address=0.0.0.0",
                f"--server.port={port}",
                "--server.headless=true",
                *frontend_options,
            ],
            cwd=PROJECT_ROOT,
            env=env,
        )

        while True:
            backend_code = backend.poll()
            frontend_code = frontend.poll()
            if backend_code is not None:
                _terminate_process(frontend)
                return backend_code or 1
            if frontend_code is not None:
                _terminate_process(backend)
                return frontend_code
            time.sleep(1.0)
    except Exception as exc:
        print(f"Startup failed: {exc}", file=sys.stderr)
        _terminate_process(frontend)
        _terminate_process(backend)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
