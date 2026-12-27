# X Digest Renderer

Render a full HTML digest page from a JSON payload.

The [former job instructions](./JOB.md) are historical. Follow the [archive rules](../AGENTS.md). Do not run the generators or publish a digest during maintenance.

## Historical quick start
```bash
cd /Users/jwang/clawd-pages/x-digest
python3 render.py --input example.json --output example.html
```

## JSON format (high level)
```json
{
  "title": "X Feed Digest",
  "date": "Friday, February 6th, 2026",
  "summary": ["line 1", {"html": "<strong>line 2</strong>"}],
  "sections": [
    {
      "emoji": "🤖",
      "title": "AI & Tech",
      "items": [
        {
          "tag": "hot|new|update",
          "title": "Author (@handle)",
          "body": "Plain text body",
          "body_html": "<em>optional raw HTML</em>",
          "url": "https://x.com/...",
          "links": [{"label": "View Tweet", "url": "https://x.com/..."}],
          "images": [{"url": "https://pbs.twimg.com/media/....png?name=medium", "alt": "...", "caption": "可选中文说明"}],
          "metrics": {"likes": 1234, "reposts": 56, "replies": 7},
          "chart": {"type": "bar", "title": "...", "source": "https://x.com/...", "series": [{"label": "A", "value": 1}]}
        }
      ]
    }
  ]
}
```

Notes:
- `summary` items can be strings or `{ "text": "..." }` / `{ "html": "..." }`.
- Use `body_html` when you need inline markup; otherwise use `body`.
- If `links` is omitted, `url` will be used with label **View Tweet**.
- Optional `images`: `[{ "url": "...", "alt": "...", "caption": "可选中文说明" }]`. See `JOB.md` for when to include a picture.
- Optional `metrics`: X `{ "likes", "reposts", "replies", "bookmarks?" }` or HN `{ "score", "comments" }`.
- Optional `chart`: `{ "type": "bar"|"line", "title", "source", "unit", "series": [{ "label", "value", "display?" }] }`. Numbers must come verbatim from the source post.
