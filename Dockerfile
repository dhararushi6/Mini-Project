FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# System dependencies: Tesseract OCR + English, Hindi, and Kannada language data
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-hin \
    tesseract-ocr-kan \
    && rm -rf /var/lib/apt/lists/*

# Non-root user required by Hugging Face Spaces (UID 1000)
RUN useradd -m -u 1000 user

WORKDIR /home/user/app

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY --chown=user:user . .
RUN mkdir -p /home/user/app/data/processed /home/user/app/uploads /home/user/.cache/huggingface \
    && chown -R user:user /home/user

USER user

ENV HOME=/home/user \
    HF_HOME=/home/user/.cache/huggingface \
    PYTHONPATH=/home/user/app \
    PORT=7860

# Pre-build and index starter corpus + cache BGE-M3 embeddings inside the image
RUN python scripts/build_consumer_corpus.py \
    && python scripts/index_consumer_corpus.py \
    && python scripts/index_consumer_corpus.py --input data/seed/official_housing_tenancy_demo.jsonl \
    && python scripts/index_consumer_corpus.py --input data/seed/statutory_excerpts.jsonl

EXPOSE 7860

CMD ["python", "scripts/start_space.py"]
