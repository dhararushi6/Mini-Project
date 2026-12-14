# Consumer Law Corpus

The default build copies source-linked demo summaries; these are not exact statutory quotations. The optional official refresh extracts candidate text from government PDFs. Extraction and a government URL alone do not establish legal accuracy, currency, applicability, or human verification.

## Build

```bash
python scripts/build_consumer_corpus.py --target 250
```

To extract candidates from the configured PDFs instead, use `python scripts/build_consumer_corpus.py --refresh-official --target 250`. A failed refresh leaves any existing output unchanged. A cached PDF is reused; the option does not force a fresh download. Review extracted passages against the original page, amendments, and applicable jurisdiction before indexing them for use.

For extracted candidates, records include the source URL, PDF page number, document checksum, Act/rule name, Karnataka/consumer metadata, and an automatically inferred section hint where one can be detected. PDF page numbers and section hints must be checked manually. The normal demo build has different metadata and does not provide these guarantees.

## Quality gate

- Keep the target between 200 and 300 chunks.
- Index only these official source URLs or new approved government URLs.
- Preserve the original text; never translate or rewrite the stored legal passage.
- Keep Kannada explanations separate from the retrieved source passage.
