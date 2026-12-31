# Reading Stack

This public shelf preserves approved articles, source credits and summaries.
Private reading activity, account details and personal notes stay outside
the repository. See the [publication rules](../AGENTS.md).

Live: <https://wxyz-claw.github.io/clawd-pages/reading/>

## Data model

- `reading.json` — entry metadata: title, poster, summary `{text, takeaways}`, tags,
  `contentPath`, `readMin`, source links. Newest first.
- `entries/<slug>.md` — the permanent saved copy (clean markdown). Rendered by the
  in-page reader in `index.html` (lazy-loaded, works offline via `sw.js`).
- Original links live on as a small source footer for attribution.

## Offline preview

The former publishing workflow is retired. Use only a synthetic local fixture
without fetching, summarizing through a provider or publishing.

```sh
python3 ingest.py --dry-run --thread-file /tmp/synthetic-thread.txt --no-summary
```

For a separately approved editorial update, keep the article's attribution
and source link. If an entry changes, bump `VERSION` in `../sw.js` so
offline caches refresh. The legacy importer remains preview-only.
