import html
import re
from datetime import datetime, timezone
from email.utils import format_datetime
import feedparser

RSS_FEEDS = [
    "https://feeds.bbci.co.uk/turkce/rss.xml",
    "https://www.aa.com.tr/tr/rss/default?cat=guncel",
]

MAX_ITEMS = 12


def clean_text(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def main() -> None:
    items = []
    seen_links = set()

    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            title = clean_text(getattr(entry, "title", ""))
            link = (getattr(entry, "link", "") or "").strip()
            summary = clean_text(getattr(entry, "summary", ""))[:260]

            if not title or not link or link in seen_links:
                continue
            seen_links.add(link)

            published_dt = datetime.now(timezone.utc)
            if getattr(entry, "published_parsed", None):
                published_dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

            items.append(
                {
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "dt": published_dt,
                    "pub_date": format_datetime(published_dt),
                    "date_tr": published_dt.strftime("%d.%m.%Y %H:%M UTC"),
                }
            )

    items.sort(key=lambda x: x["dt"], reverse=True)
    items = items[:MAX_ITEMS]

    if not items:
        return

    articles_html = "\n".join(
        f"""    <article>
      <div class="date">{html.escape(it["date_tr"])}</div>
      <h2><a href="{html.escape(it["link"])}" target="_blank" rel="noopener noreferrer">{html.escape(it["title"])}</a></h2>
      <p>{html.escape(it["summary"])}</p>
    </article>"""
        for it in items
    )

    index_html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HaberAtlas - Güncel Haberler</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      max-width: 800px;
      margin: 0 auto;
      padding: 20px;
      background: #0f0f0f;
      color: #ffffff;
      line-height: 1.6;
    }}
    header {{
      text-align: center;
      padding: 30px 0;
      border-bottom: 1px solid #333;
      margin-bottom: 30px;
    }}
    h1 {{
      margin: 0;
      font-size: 2rem;
      color: #1d9bf0;
    }}
    .subtitle {{
      color: #aaa;
      margin-top: 8px;
    }}
    article {{
      background: #1a1a1a;
      padding: 20px;
      border-radius: 12px;
      margin-bottom: 20px;
    }}
    article h2 {{
      margin-top: 0;
      font-size: 1.25rem;
    }}
    .date {{
      color: #888;
      font-size: 0.9rem;
      margin-bottom: 6px;
    }}
    a {{
      color: #1d9bf0;
      text-decoration: none;
    }}
    a:hover {{
      text-decoration: underline;
    }}
  </style>
</head>
<body>
  <header>
    <h1>HaberAtlas</h1>
    <p class="subtitle">Türkiye ve dünyadan son dakika gelişmeleri</p>
  </header>
{articles_html}
</body>
</html>
"""

    feed_items = "\n".join(
        f"""    <item>
      <title>{html.escape(it["title"])}</title>
      <link>{html.escape(it["link"])}</link>
      <guid isPermaLink="false">{html.escape(it["link"])}</guid>
      <pubDate>{html.escape(it["pub_date"])}</pubDate>
      <description>{html.escape(it["summary"])}</description>
    </item>"""
        for it in items
    )

    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>HaberAtlas</title>
    <link>https://haberatlas-site.vercel.app/</link>
    <description>Türkiye ve dünyadan son dakika gelişmeleri</description>
    <language>tr</language>
{feed_items}
  </channel>
</rss>
"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

    with open("feed.xml", "w", encoding="utf-8") as f:
        f.write(feed_xml)


if __name__ == "__main__":
    main()
