"""Download official Tesseract fast language data into the local project cache."""
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "data/ocr/tessdata"
BASE = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main"


def main() -> None:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for language in ("eng", "hin", "kan"):
        target = DESTINATION / f"{language}.traineddata"
        if target.is_file() and target.stat().st_size > 100_000:
            print(f"Already present: {target.name}")
            continue
        request = Request(f"{BASE}/{language}.traineddata", headers={"User-Agent": "NyayaSetu OCR setup"})
        with urlopen(request, timeout=60) as response:
            payload = response.read()
        if len(payload) < 100_000:
            raise RuntimeError(f"Unexpectedly small download for {language}; no file was written.")
        target.write_bytes(payload)
        print(f"Downloaded: {target.name}")


if __name__ == "__main__":
    main()
