#!/usr/bin/env python3
"""Render X digest HTML from JSON.

Usage:
  python render.py --input data.json --output index.html

JSON schema (minimal):
{
  "title": "X Feed Digest",
  "date": "Friday, February 6th, 2026",
  "summary_title": "High Signal Summary",
  "summary": [
    {"html": "<strong>Claude momentum:</strong> ..."},
    "Plain text line"
  ],
  "sections": [
    {
      "emoji": "🤖",
      "title": "AI & Tech",
      "items": [
        {
          "tag": "update",
          "title": "Vasuman (@vasuman)",
          "body": "Claude refactored an entire codebase...",
          "url": "https://x.com/...",
          "images": [
            {"url": "https://pbs.twimg.com/media/....jpg?name=medium", "alt": "...", "caption": "可选中文说明"}
          ],
          "metrics": {"likes": 1234, "reposts": 56, "replies": 7, "bookmarks": 8},
          "chart": {
            "type": "bar",
            "title": "...",
            "source": "https://x.com/...",
            "unit": "%",
            "series": [{"label": "9月底", "value": 27.6}, {"label": "当前", "value": 29.5}]
          }
        }
      ]
    }
  ]
}

Fields:
- summary items can be strings or objects with {"text": "..."} or {"html": "..."}.
- item body can be plain text ("body") or raw HTML ("body_html").
- item links can be a single "url" (uses label "View Tweet") or "links": [{"label": "...", "url": "..."}].
- images, metrics and chart are optional. Older payloads without them render as before.
  HN items may use metrics {score, comments} instead of likes/reposts/replies.
  chart.type is "bar" or "line". series[].display is an optional preformatted label.
  Numbers in chart.series must be taken verbatim from the source post; never invent data.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from string import Template
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_LINK_LABEL = "View Tweet"

_HTML_TAG_RE = re.compile(r"<[a-zA-Z][^>]*>")


def _looks_like_html(value: str) -> bool:
    return bool(_HTML_TAG_RE.search(value or ""))


def _safe_class(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "", value or "")


def _safe_lang(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9-]", "", value or "") or "en"


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _ensure_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _as_number(value: Any) -> Optional[float]:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(",", "").replace("%", "").strip())
    except (TypeError, ValueError):
        return None


def _format_count(value: Any) -> str:
    n = _as_number(value)
    if n is None:
        return _esc(value)
    n_int = int(round(n))
    sign = "-" if n_int < 0 else ""
    abs_n = abs(n_int)
    if abs_n >= 10000:
        v = abs_n / 10000
        body = f"{v:.1f}".rstrip("0").rstrip(".")
        return f"{sign}{body}万"
    return f"{sign}{abs_n}"


def _format_chart_value(value: float, unit: str = "", display: Any = None) -> str:
    if display not in (None, ""):
        return str(display)
    if float(value).is_integer():
        text = str(int(value))
    else:
        text = f"{value:.2f}".rstrip("0").rstrip(".")
    if unit:
        if unit in {"%", "％"}:
            return f"{text}{unit}"
        return f"{text} {unit}"
    return text


def _shorten(text: str, limit: int = 22) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if "：" in text:
        head = text.split("：", 1)[0].strip()
        # Keep a bare @handle plus the clause; don't stop at a 1-word handle.
        bare_handle = head.startswith("@") and " " not in head
        if 8 <= len(head) <= limit and not bare_handle:
            text = head
    if len(text) <= limit:
        return text
    return text[: max(1, limit - 1)] + "…"


def _item_engagement(item: Dict[str, Any]) -> Tuple[float, str, str]:
    """Return (score, bar_label, kind) from optional metrics. (0, "", "") if none."""
    metrics = item.get("metrics")
    if not isinstance(metrics, dict):
        return (0.0, "", "")
    likes = _as_number(metrics.get("likes")) or 0.0
    reposts = _as_number(metrics.get("reposts")) or 0.0
    replies = _as_number(metrics.get("replies")) or 0.0
    score = _as_number(metrics.get("score"))
    if score is not None:
        return (score, f"{_format_count(score)} 分", "hn")
    total = likes + reposts + replies
    if total <= 0 and likes == 0 and not any(
        _as_number(metrics.get(k)) for k in ("likes", "reposts", "replies", "bookmarks")
    ):
        return (0.0, "", "")
    return (total, f"{_format_count(likes)} 赞", "x")


def _render_summary(data: Dict[str, Any]) -> str:
    summary = _ensure_list(data.get("summary"))
    if not summary:
        return ""

    items_html = []
    for item in summary:
        if isinstance(item, dict):
            if "html" in item:
                content = item.get("html", "")
            else:
                content = _esc(item.get("text", ""))
        else:
            if isinstance(item, str) and _looks_like_html(item):
                content = item
            else:
                content = _esc(item)
        items_html.append(f"      <li>{content}</li>")

    summary_title = _esc(data.get("summary_title", "High Signal Summary"))
    return "\n".join(
        [
            "  <div class=\"summary-box\">",
            f"    <h3>{summary_title}</h3>",
            "    <ul>",
            "\n".join(items_html),
            "    </ul>",
            "  </div>",
        ]
    )


def _render_images(item: Dict[str, Any]) -> str:
    images = [
        img
        for img in _ensure_list(item.get("images"))
        if isinstance(img, dict) and img.get("url")
    ]
    if not images:
        return ""
    figures = []
    for img in images:
        url = _esc(img.get("url", ""))
        alt = _esc(img.get("alt") or "")
        caption = img.get("caption")
        caption_html = ""
        if caption:
            caption_html = f"      <figcaption>{_esc(caption)}</figcaption>"
        figures.append(
            "\n".join(
                [
                    "    <figure class=\"item-figure\">",
                    f"      <img src=\"{url}\" alt=\"{alt}\" loading=\"lazy\" referrerpolicy=\"no-referrer\" onerror=\"this.closest('figure').style.display='none'\">",
                    caption_html,
                    "    </figure>",
                ]
            )
        )
    return "    <div class=\"item-images\">\n" + "\n".join(figures) + "\n    </div>"


def _render_metrics(item: Dict[str, Any]) -> str:
    metrics = item.get("metrics")
    if not isinstance(metrics, dict):
        return ""

    parts: List[Tuple[str, str, float]] = []
    if "score" in metrics or "comments" in metrics:
        score = _as_number(metrics.get("score"))
        comments = _as_number(metrics.get("comments"))
        if score is not None:
            parts.append(("分", _format_count(score), score))
        if comments is not None:
            parts.append(("评论", _format_count(comments), comments))
    else:
        mapping = [
            ("likes", "赞"),
            ("reposts", "转发"),
            ("replies", "回复"),
            ("bookmarks", "收藏"),
        ]
        for key, label in mapping:
            if key not in metrics:
                continue
            n = _as_number(metrics.get(key))
            if n is None:
                continue
            parts.append((label, _format_count(n), n))

    if not parts:
        return ""
    if all(value == 0 for _label, _text, value in parts):
        return ""

    max_v = max((abs(v) for _l, _t, v in parts), default=0) or 1
    chips = []
    for label, text, value in parts:
        pct = max(0, min(100, round(100 * abs(value) / max_v)))
        chips.append(
            "      <span class=\"metric\">"
            f"<span class=\"metric-num\">{_esc(text)}</span>"
            f"<span class=\"metric-label\">{_esc(label)}</span>"
            f"<span class=\"metric-bar\" aria-hidden=\"true\"><i style=\"width:{pct}%\"></i></span>"
            "</span>"
        )
    return "    <div class=\"item-metrics\">\n" + "\n".join(chips) + "\n    </div>"


def _render_chart(item: Dict[str, Any]) -> str:
    chart = item.get("chart")
    if not isinstance(chart, dict):
        return ""
    raw_series = [
        s
        for s in _ensure_list(chart.get("series"))
        if isinstance(s, dict) and _as_number(s.get("value")) is not None
    ]
    if not raw_series:
        return ""

    chart_type = str(chart.get("type") or "bar").lower()
    if chart_type not in {"bar", "line"}:
        chart_type = "bar"
    title = str(chart.get("title") or "")
    unit = str(chart.get("unit") or "")
    source = chart.get("source")
    values = [_as_number(s.get("value")) or 0.0 for s in raw_series]
    labels = [str(s.get("label") or "") for s in raw_series]
    displays = [
        _format_chart_value(v, unit, s.get("display"))
        for s, v in zip(raw_series, values)
    ]

    width = 640
    left = 8
    right = 56
    top = 16
    n = len(raw_series)
    vmin = min(0.0, min(values))
    vmax = max(0.0, max(values))
    if vmin == vmax:
        vmax = vmin + 1.0
    span = vmax - vmin

    def x_for(val: float, plot_left: float, plot_w: float) -> float:
        return plot_left + (val - vmin) / span * plot_w

    def y_for(val: float, plot_top: float, plot_h: float) -> float:
        return plot_top + (vmax - val) / span * plot_h

    if chart_type == "line":
        bottom = 36
        height = 160
        plot_left = 44
        plot_w = width - plot_left - right
        plot_h = height - top - bottom
        points = []
        dots = []
        value_labels = []
        x_labels = []
        for i, (val, lab, disp) in enumerate(zip(values, labels, displays)):
            x = plot_left + (i / max(1, n - 1)) * plot_w if n > 1 else plot_left + plot_w / 2
            y = y_for(val, top, plot_h)
            points.append(f"{x:.1f},{y:.1f}")
            dots.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="var(--accent, #1d9bf0)"></circle>'
            )
            value_labels.append(
                f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" class="chart-val">{_esc(disp)}</text>'
            )
            x_labels.append(
                f'<text x="{x:.1f}" y="{height - 10}" text-anchor="middle" class="chart-label">{_esc(lab)}</text>'
            )
        zero_y = y_for(0, top, plot_h)
        body = (
            f'<line class="chart-axis" x1="{plot_left}" y1="{zero_y:.1f}" x2="{plot_left + plot_w}" y2="{zero_y:.1f}"></line>'
            f'<polyline class="chart-line" fill="none" points="{" ".join(points)}"></polyline>'
            + "".join(dots)
            + "".join(value_labels)
            + "".join(x_labels)
        )
        svg_h = height
    else:
        row_h = 36
        height = top + n * row_h + 8
        # Leave room on the left for labels; wrap long ones with a smaller font via CSS.
        label_w = 118
        plot_left = left + label_w
        plot_w = width - plot_left - right
        zero_x = x_for(0, plot_left, plot_w)
        rows = []
        for i, (val, lab, disp) in enumerate(zip(values, labels, displays)):
            cy = top + i * row_h + row_h / 2
            x = x_for(val, plot_left, plot_w)
            bar_x = min(zero_x, x)
            bar_w = abs(x - zero_x)
            text_x = x + 8 if val >= 0 else x - 8
            anchor = "start" if val >= 0 else "end"
            rows.append(
                "".join(
                    [
                        f'<text x="{plot_left - 10}" y="{cy + 4:.1f}" text-anchor="end" class="chart-label">{_esc(lab)}</text>',
                        f'<rect class="chart-track" x="{plot_left}" y="{cy - 7:.1f}" width="{plot_w}" height="14" rx="3"></rect>',
                        f'<rect class="chart-bar" x="{bar_x:.1f}" y="{cy - 7:.1f}" width="{max(bar_w, 0):.1f}" height="14" rx="3"></rect>',
                        f'<text x="{text_x:.1f}" y="{cy + 4:.1f}" text-anchor="{anchor}" class="chart-val">{_esc(disp)}</text>',
                    ]
                )
            )
        body = "".join(rows)
        svg_h = height

    aria = _esc(title or "数据图")
    title_html = f"      <div class=\"item-chart-title\">{_esc(title)}</div>" if title else ""
    source_html = ""
    if source:
        source_html = (
            f"      <div class=\"item-chart-source\">来源：<a href=\"{_esc(source)}\" target=\"_blank\" rel=\"noopener\">{_esc(source)}</a></div>"
        )
    svg = (
        f'      <svg class="item-chart-svg" viewBox="0 0 {width} {svg_h}" width="100%" '
        f'height="{svg_h}" role="img" aria-label="{aria}" preserveAspectRatio="xMidYMid meet">'
        f"<title>{aria}</title>{body}</svg>"
    )
    return "\n".join(
        [
            "    <figure class=\"item-chart\">",
            title_html,
            svg,
            source_html,
            "    </figure>",
        ]
    )


def _iter_section_items(data: Dict[str, Any]) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    out: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []
    for section in _ensure_list(data.get("sections")):
        if not isinstance(section, dict):
            continue
        for item in _ensure_list(section.get("items")):
            if isinstance(item, dict):
                out.append((section, item))
    return out


def _render_overview(data: Dict[str, Any], kind: str = "x") -> str:
    """Compact edition strip: section counts, plus top items when metrics exist."""
    section_rows = []
    max_count = 0
    for section in _ensure_list(data.get("sections")):
        if not isinstance(section, dict):
            continue
        items = [it for it in _ensure_list(section.get("items")) if isinstance(it, dict)]
        if not items:
            continue
        max_count = max(max_count, len(items))
        section_rows.append((str(section.get("title") or ""), len(items)))
    ranked = []
    for _section, item in _iter_section_items(data):
        score, label, item_kind = _item_engagement(item)
        if not label:
            continue
        ranked.append((score, label, str(item.get("title") or "")))
    ranked.sort(key=lambda row: row[0], reverse=True)
    ranked = ranked[:5]

    if not section_rows and not ranked:
        return ""
    # Keep older payloads (no metrics) looking as they did: no overview strip.
    if not ranked:
        return ""

    max_count = max_count or 1
    max_score = max((row[0] for row in ranked), default=1) or 1
    sec_items = []
    for title, count in section_rows:
        pct = max(6, min(100, round(100 * count / max_count)))
        sec_items.append(
            "        <li>"
            f"<span class=\"ov-label\">{_esc(_shorten(title, 16))}</span>"
            f"<span class=\"ov-bar\" aria-hidden=\"true\"><i style=\"width:{pct}%\"></i></span>"
            f"<span class=\"ov-count\">{count}</span>"
            "</li>"
        )
    rank_items = []
    for score, label, title in ranked:
        pct = max(6, min(100, round(100 * score / max_score)))
        rank_items.append(
            "        <li>"
            f"<span class=\"ov-label\">{_esc(_shorten(title, 20))}</span>"
            f"<span class=\"ov-bar\" aria-hidden=\"true\"><i style=\"width:{pct}%\"></i></span>"
            f"<span class=\"ov-count\">{_esc(label)}</span>"
            "</li>"
        )

    rank_title = "分数最高" if kind == "hn" or (ranked and "分" in ranked[0][1]) else "互动最高"
    blocks = [
        "  <div class=\"overview\">",
        "    <div class=\"overview-col\">",
        "      <h3>本辑概览</h3>",
        "      <ul class=\"overview-list\">",
        "\n".join(sec_items),
        "      </ul>",
        "    </div>",
    ]
    if rank_items:
        blocks.extend(
            [
                "    <div class=\"overview-col\">",
                f"      <h3>{rank_title}</h3>",
                "      <ul class=\"overview-list\">",
                "\n".join(rank_items),
                "      </ul>",
                "    </div>",
            ]
        )
    blocks.append("  </div>")
    return "\n".join(blocks)


def _render_item(item: Dict[str, Any]) -> str:
    tag = _safe_class(str(item.get("tag", "")).lower())
    tag_label = item.get("tag_label")
    if tag and not tag_label:
        # The slug is a CSS class; do not show a 50-char slug as the label.
        words = str(item.get("tag", "")).replace("_", " ").replace("-", " ").split()
        label = " ".join(w[:1].upper() + w[1:] for w in words[:4])
        tag_label = label if label else tag.title()

    tag_html = ""
    if tag and tag_label:
        tag_html = f"<span class=\"tag {tag}\">{_esc(tag_label)}</span> "

    title = _esc(item.get("title", ""))
    body_html = item.get("body_html")
    if body_html is None:
        body_html = _esc(item.get("body", ""))

    links = _ensure_list(item.get("links"))
    if not links:
        url = item.get("url")
        if url:
            links = [{"label": item.get("link_label", DEFAULT_LINK_LABEL), "url": url}]

    meta_html = ""
    if links:
        link_tags = []
        for link in links:
            if not isinstance(link, dict):
                continue
            label = _esc(link.get("label", DEFAULT_LINK_LABEL))
            url = _esc(link.get("url", ""))
            if not url:
                continue
            link_tags.append(f"<a href=\"{url}\" target=\"_blank\">{label}</a>")
        if link_tags:
            meta_html = "\n".join(
                [
                    "    <div class=\"item-meta\">",
                    "      " + "\n      ".join(link_tags),
                    "    </div>",
                ]
            )

    chunks = [
        "  <div class=\"item\">",
        f"    <div class=\"item-title\">{tag_html}{title}</div>",
        f"    <div class=\"item-body\">{body_html}</div>",
    ]
    images_html = _render_images(item)
    if images_html:
        chunks.append(images_html)
    chart_html = _render_chart(item)
    if chart_html:
        chunks.append(chart_html)
    metrics_html = _render_metrics(item)
    if metrics_html:
        chunks.append(metrics_html)
    chunks.append(meta_html)
    chunks.append("  </div>")
    return "\n".join(chunks)


def _render_sections(data: Dict[str, Any]) -> str:
    sections = _ensure_list(data.get("sections"))
    if not sections:
        return ""

    sections_html = []
    for section in sections:
        if not isinstance(section, dict):
            continue
        items = _ensure_list(section.get("items"))
        item_blocks = [
            _render_item(item) for item in items if isinstance(item, dict)
        ]
        if not item_blocks:
            continue

        emoji = _esc(section.get("emoji", ""))
        title = _esc(section.get("title", ""))
        sections_html.append(
            "\n".join(
                [
                    "  <div class=\"section\">",
                    "    <div class=\"section-header\">",
                    f"      <span class=\"emoji\">{emoji}</span>",
                    f"      <h2>{title}</h2>",
                    "    </div>",
                    "\n".join(item_blocks),
                    "  </div>",
                ]
            )
        )

    return "\n\n".join(sections_html)


def _render_nav(data: Dict[str, Any]) -> str:
    """Tab bar — only rendered when there is a second source to switch to."""
    hn = data.get("hn") or {}
    if not (hn.get("sections") or hn.get("items")):
        return ""
    return (
        '<nav class="tabs">'
        '<button class="tab is-active" data-view="x">X \u7cbe\u9009</button>'
        '<button class="tab" data-view="hn">HN \u70ed\u5e16</button>'
        '</nav>'
    )


def _render_hn(data: Dict[str, Any]) -> str:
    """Hacker News panel, rendered with the same section markup as the X digest.

    Preferred shape is `hn.sections` (same structure as top-level `sections`) so
    the two tabs read identically. Falls back to the older link-list shape when a
    run only has `hn.items`.
    """
    hn = data.get("hn") or {}
    sections = hn.get("sections") or []
    items = hn.get("items") or []
    if not sections and not items:
        return ""

    if sections:
        body = _render_sections({"sections": sections})
        overview = _render_overview({"sections": sections}, kind="hn")
        if overview:
            body = overview + "\n" + body
    else:
        rows = []
        for it in items:
            title = _esc(it.get("title") or "")
            url = _esc(it.get("url") or it.get("hn_url") or "#")
            hn_url = _esc(it.get("hn_url") or "")
            score = it.get("score") or 0
            comments = it.get("comments") or 0
            meta = f"{score} points &middot; {comments} comments"
            age = it.get("age_hours")
            if isinstance(age, (int, float)):
                meta += f" &middot; {age:.0f}h ago"
            disc = f' &middot; <a href="{hn_url}" target="_blank" rel="noopener">\u8ba8\u8bba</a>' if hn_url else ""
            rows.append(
                '<div class="hn-item">'
                f'<div class="hn-meta">{meta}</div>'
                f'<div class="hn-title"><a href="{url}" target="_blank" rel="noopener">{title}</a></div>'
                f'<div class="hn-src">{_esc(it.get("domain") or "")}{disc}</div>'
                "</div>"
            )
        body = '<h2 class="section-title">HN \u70ed\u5e16</h2>' + "".join(rows)

    return '<div id="view-hn" hidden>' + body + "</div>"

def render(data: Dict[str, Any], template_path: Path) -> str:
    title = data.get("title", "X Feed Digest")
    date = data.get("date", "")
    page_title = data.get("page_title") or (f"{title} — {date}" if date else title)
    header_title = data.get("header_title", title)
    date_html = f"<div class=\"date\">{_esc(date)}</div>" if date else ""
    lang = _safe_lang(data.get("lang", "en"))

    summary_html = _render_summary(data)
    sections_html = _render_sections(data)
    overview_html = _render_overview(data, kind="x")
    if overview_html:
        sections_html = overview_html + ("\n\n" + sections_html if sections_html else "")

    template = Template(template_path.read_text())
    return template.substitute(
        page_title=_esc(page_title),
        header_title=_esc(header_title),
        date_html=date_html,
        summary_html=summary_html,
        sections_html=sections_html,
        nav_html=_render_nav(data),
        hn_html=_render_hn(data),
        lang=lang,
    )


def _read_json(path: Path) -> Dict[str, Any]:
    if str(path) == "-":
        return json.load(sys.stdin)
    return json.loads(path.read_text())


def main() -> int:
    parser = argparse.ArgumentParser(description="Render X digest HTML from JSON")
    parser.add_argument("--input", "-i", required=True, help="Path to JSON file (or - for stdin)")
    parser.add_argument("--output", "-o", help="Output HTML path (default: index.html in cwd)")
    parser.add_argument("--template", "-t", help="Template path (default: template.html next to render.py)")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else Path("index.html")
    template_path = Path(args.template) if args.template else Path(__file__).parent / "template.html"

    data = _read_json(input_path)
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")

    html_output = render(data, template_path)
    output_path.write_text(html_output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
