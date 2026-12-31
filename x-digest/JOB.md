# X Digest Job Instructions

This is the runbook for the recurring X digest publish job in `clawd-pages/x-digest/`.

## Purpose

Twice a day, pull a fresh slice of the X home timeline, turn it into a high-signal digest, render it to HTML, and publish it to GitHub Pages.

Live page: <https://wxyz-claw.github.io/clawd-pages/x-digest/>

## Public output contract

This is an intentionally public publication. Reusable source belongs in
separate reviewed code changes. Public posts, handles, attribution links and
aggregate public engagement counts are allowed. Never disclose the reader,
local usernames or paths, account or session data, private messages, reading
or bookmark history, internal rankings, personalized commentary or credentials.
Review every output, including rendered markup, links and nested JSON fields.
If unsure, withhold the edition for review. See [project instructions](../AGENTS.md).

## Current cadence

Based on the current workflow, the digest is published at:
- **12:00 PM Eastern Time (America/New_York)**
- **9:00 PM Eastern Time (America/New_York)**

## Output language

The digest is published in **Simplified Chinese (简体中文)**.

- Write `title`, `date`, `summary_title`, `summary`, every section `title`, and every item `title`/`body` in Simplified Chinese.
- Keep proper nouns, product/model names, handles, commands and URLs in their original form (e.g. `Claude Code`, `@OpenAI`, `RackNerd`, `bird ...`). First mention of a technical term may carry the English in parentheses.
- Keep the header format, with the date written in Chinese: `2026年11月9日（周一）12:00 ET`.
- Do not mix full English sentences into the prose; the page should read as a Chinese-language digest.
- Filenames, `_latest_filename.txt`, commit messages and the `verify_slot.sh` contract stay unchanged (`digest-YYYY-MM-DD-HHMM.html`, commit subject contains `YYYY-MM-DD HHMM`).

## Directory

```bash
cd "$(git rev-parse --show-toplevel)/x-digest"
```

## Inputs

Primary timeline pull:
```bash
bird --chrome-profile Default home -n 300 --json-full
```

Typical saved raw input filename:
```text
home-300-YYYY-MM-DD-HHMM.json
```

Fallback if the main home timeline is thin or broken:
- use the smaller fresh batch anyway and curate from it
- optionally supplement with nearby prior feed context
- if needed, use a `home-following-300-...json` fallback snapshot

## Main outputs

The job refreshes these files:
- `digest.json` — structured payload for rendering
- `digest-YYYY-MM-DD-HHMM.html` — timestamped published digest
- `index.html` — latest digest
- `archive.html` — archive index
- `_latest_filename.txt` — latest timestamped digest filename

## Standard job flow

### 1) Pull and save the raw feed
Save the timestamped raw input in a private working directory outside the public checkout. Keep logs, caches and uncurated responses there too.

Example pattern:
```text
home-300-2026-05-26-1800.json
```

### 1b) Learn from new bookmarks (private interest profile)

The profile lives **outside this public repo**:

- `~/clawd/state/x-digest-interests.md` — interests, identification rules, negative signals, learning log
- `~/clawd/state/x-digest-bookmarks-seen.json` — bookmark ids already folded into the profile

Never commit either file here. Read the profile first: it decides what counts as signal.

```bash
bird --chrome-profile Default bookmarks -n 100 --json > /tmp/xbm.json
```

Then, for ids not already in the seen file:

1. Read each new bookmark and decide what it teaches: a reinforced pattern, a new subtopic, or a contradiction.
2. Append **one dated line** to the `Learning log` section of the profile. Fold durable changes into the rules above it; leave occasional one-offs in the log rather than inflating the rules.
3. Do not rewrite the whole profile. Append, and edit a rule only when the new evidence actually changes it.
4. Add the new ids to the seen file, keeping it sorted.

If there are no new bookmarks, skip quietly — do not append an empty entry.

### 1c) Interest-directed sweep

Using the rotating `Search seeds` in the profile, pick **3–5 queries** and run:

```bash
bird --chrome-profile Default search "<query>" -n 20 --json
```

Select **2–4 posts** that (a) match the identification rules, (b) are recent, and (c) are **not already present** in the timeline pull. These furnish the `🎯 Worth Your Time` section.

Rules for this section:
- Real URLs only, from the search results — never constructed.
- Same bar as the rest of the digest: numbers, first-hand detail, or an artefact. No hype.
- If nothing clears the bar, omit the section rather than padding it.

### 2) Build `digest.json`
Create a structured digest payload with:
- `title`
- `date`
- `summary`
- `sections`

Renderer schema reference:
- see `README.md`
- see `render.py`

Important note:
- `process_digest.py` exists, but the real published workflow has been using a curated `digest.json` payload, not just the simple automatic scoring script.
- Include the `🎯 Worth Your Time` section from step 1c when it has qualifying posts (typically 2–4 items).

### 2b) Hacker News source (separate tab, same look as the X digest)

```bash
python3 hn_fetch.py --with-text --max-items 4 > /tmp/hn.json
```

Then curate it the same way you curate the X side: write `hn.sections` in Simplified
Chinese, with the same item shape as the X sections — `emoji`, `title`,
`items[{tag, tag_label, title, body, url}]`.

- `tag` must be a slug (`hn-415`) because it becomes a CSS class.
- `tag_label` carries the human string (`HN · 415 分 · 178 评论`).
- `body` is 2-4 sentences of real summary grounded in each item's `text`; 3-4 items total.
- Merge as `d["hn"] = {"source":"hacker-news","fetched_at":...,"sections":[...]}`.
- Leave `hn` out entirely when nothing qualifies; `render.py` then omits the tab bar.

### 2c) Images, metrics and charts (optional, backward compatible)

Each X or HN item may include the optional fields below. Omit a field when it
does not apply. Older `digest.json` files without them must keep rendering
exactly as they did.

**`images`** — a list of objects:

```json
{"url": "https://pbs.twimg.com/media/....png?name=medium", "alt": "...", "caption": "可选的简短中文说明"}
```

`caption` is optional and should be a short line of Simplified Chinese.
The renderer places images below the item text, lazily loaded, and hides a
figure if the image fails to load.

Rules:
- Use images only when they add information: charts, graphs, benchmark tables,
  product screenshots, diagrams, or code screenshots from the post itself.
  Skip memes, selfies, avatars and decorative pictures.
- At most 1–2 images per item, and about 8–10 per edition.
- For X posts, hotlink the photo's `pbs.twimg.com` url with `?name=medium`.
  For videos, use `preview_image_url` only if that still frame is itself
  informative (a readable chart or diagram), not a title card or the first
  frame of an animation.
- For HN, use the article's `og:image` only if it is a real figure, not a
  logo, wordmark, or default site banner.
- Write descriptive `alt` text, plus an optional short Chinese `caption`.
- Fetch X media with `get_posts_by_ids`, expansions `attachments.media_keys`,
  and `media.fields` `type,url,preview_image_url,alt_text`.

**`metrics`** — public engagement for a compact bar under the item.

- X, from the primary post's `public_metrics` (the first X status link):
  `{"likes": 22635, "reposts": 4107, "replies": 2104, "bookmarks": 7101}`
  `bookmarks` is optional.
- HN: `{"score": 915, "comments": 662}`
- Use only counts returned by the API or already present on the HN item.
  Do not invent or estimate. Omit the field if metrics are unavailable.
  The renderer hides a bar whose values are all zero.

**`chart`** — a small bar or line chart, rendered as inline SVG, when the
post itself states concrete comparable numbers (benchmarks, prices, growth):

```json
{
  "type": "bar",
  "title": "本周加密市场爆仓",
  "source": "https://x.com/WatcherGuru/status/...",
  "unit": "十亿美元",
  "series": [
    {"label": "多头", "value": 6.9},
    {"label": "空头", "value": 2.2, "display": "2.2"}
  ]
}
```

`type` is `bar` or `line`. `unit`, `title`, `source` and `series[].display`
are optional. `source` should be the post or article the numbers came from.

Rules:
- Use only numbers taken verbatim from the post (or from a chart/table it
  attached). Never invent, interpolate, or estimate data.
- Cite the source post in `source`.
- Leave `chart` out if there are no comparable numbers, only a single
  isolated figure, or the item already includes the original chart image
  and a redraw would add nothing.

**Edition overview** — `render.py` builds this automatically from `sections`
and `metrics` when at least one item has metrics: item counts per section,
plus a small bar chart of the top items by engagement (X: likes + reposts +
replies; HN: score). Do not add interest scores or any other private
signals to the payload or the page. The HTML is self-contained (inline
SVG/CSS, at most a tiny bit of vanilla JS, no chart libraries or CDNs).


### 3) Render the timestamped HTML digest
```bash
python3 render.py --input digest.json --output digest-YYYY-MM-DD-HHMM.html
```

### 4) Promote it to the latest page
```bash
cp digest-YYYY-MM-DD-HHMM.html index.html
printf '%s\n' 'digest-YYYY-MM-DD-HHMM.html' > _latest_filename.txt
```

### 5) Rebuild the archive
```bash
python3 update_archive.py
```

### 6) Publish to GitHub Pages
Only the existing authorized publisher should run these steps. Before staging,
check the five outputs below against the public output contract. Confirm the
index matches the dated page, the pointer names it and the archive links to it.
Stage only those paths and review the complete staged diff before committing.
Stop if unrelated changes are already staged. Never include raw input, logs,
caches or generator source in an edition commit. A public branch is public
even before a Pages deployment.

The read-only `check_edition.py` helper checks the five files before staging
and again from the Git index. Run each command separately. Investigate any
warning before continuing. Public credits may trigger contact checks. Inspect
images, links and prose manually for personal details the patterns cannot
detect. These local commands do not install a hook or change a schedule.

From the repo root:
```bash
cd "$(git rev-parse --show-toplevel)"
python3 x-digest/check_edition.py digest-YYYY-MM-DD-HHMM.html
git add x-digest/digest.json \
        x-digest/digest-YYYY-MM-DD-HHMM.html \
        x-digest/index.html \
        x-digest/archive.html \
        x-digest/_latest_filename.txt
python3 x-digest/check_edition.py --staged digest-YYYY-MM-DD-HHMM.html
git diff --cached --check
git diff --cached --stat
git commit -m "Update X digest for YYYY-MM-DD HHMM ET"
git push
```

## Quick manual checklist

- fresh X feed pulled
- raw snapshot saved with timestamp
- `digest.json` updated (images / metrics / chart only when they qualify)
- timestamped digest rendered
- `index.html` replaced
- `_latest_filename.txt` updated
- `archive.html` rebuilt
- git commit + push completed
- live page loads correctly

## Useful commands

Render with the current payload:
```bash
python3 render.py --input digest.json --output index.html
```

Rebuild archive only:
```bash
python3 update_archive.py
```

## File roles

- `README.md` — renderer/schema notes
- `render.py` — HTML renderer
- `update_archive.py` — rebuilds `archive.html`
- `process_digest.py` — simple auto-digest helper / legacy-style script
- `run_digest.sh` — local helper that runs `process_digest.py`, renders, and archives

## Practical notes

- The recent production pattern is **curated digest first, render second**.
- Recent runs have used `bird --chrome-profile Default home -n 300 --json-full`.
- If X returns fewer than 300 posts, still publish from the fresh batch; supplement only when needed.
- Keep the timestamp in filenames aligned with the intended Eastern Time publish slot.
