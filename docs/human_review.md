# Human review labels

The accuracy screen can summarize anonymized reviewer labels supplied as a UTF-8 JSONL file, one record per line. These labels must come from actual reviews. Do not upload personal legal details. The app processes the uploaded file in the current session and does not write it to its own database.

Each record needs a unique combination of `id` and `reviewer`, a `language`, and two labels: `claim_supported` and `meaning_preserved`. Use `true` or `false` after a reviewer evaluates that item, and `null` for a dimension that was not assessed. For example, this illustrates the format only; it is not a review result:

```json
{"id":"case-001","reviewer":"reviewer-01","language":"kn","claim_supported":null,"meaning_preserved":null}
```

The app reports proportions only among non-null assessments. These are summaries of the supplied labels, not proof of independent review or a certified accuracy score. Keep the underlying sources, model version, review instructions and reviewer qualifications with the study records outside the app.
