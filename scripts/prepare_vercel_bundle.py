"""Create a minimal deployment copy without local secrets, uploads, or account data."""

from __future__ import annotations

from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    temp_root = ROOT / "tmp"
    temp_root.mkdir(exist_ok=True)
    target = Path(tempfile.mkdtemp(prefix="vercel-deploy-", dir=temp_root))
    for name in ("backend", "frontend", "scripts"):
        shutil.copytree(
            ROOT / name,
            target / name,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.log", "node_modules", ".env", ".env.*",
                "secrets.toml", "*.sqlite*", "*.db", "*.pdf", "*.key", "*.pem",
            ),
        )
    for name in ("seed", "evaluation"):
        source = ROOT / "data" / name
        if source.exists():
            shutil.copytree(source, target / "data" / name)
    (target / ".streamlit").mkdir()
    shutil.copy2(ROOT / ".streamlit" / "config.toml", target / ".streamlit" / "config.toml")
    for name in ("requirements.txt", "Dockerfile.vercel", "vercel.json", ".dockerignore", ".vercelignore"):
        shutil.copy2(ROOT / name, target / name)
    print(target)


if __name__ == "__main__":
    main()
