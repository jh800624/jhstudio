#!/usr/bin/env python3
"""Generate crawler-readable static content from the site's JSON data.

index.html renders everything with JavaScript, which most AI crawlers do not run.
This script writes the same content as plain HTML so crawlers can read it:

- index.html: fills the regions between <!--SEO:name--> and <!--/SEO:name--> markers
  (head tags, about, works, craft, partners, contact). JavaScript still replaces
  these containers on load, so what visitors see is unchanged.
- works/<id>.html: one static page per visible work.
- sitemap.xml and llms.txt.

Run from anywhere: python3 scripts/build_seo.py
Standard library only, so it runs unchanged in GitHub Actions.
"""

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://jh800624.github.io/jhstudio/"
SITE_NAME = "JH Studio"
PERSON_NAME = "uLi"
WORKS_DIR = "works"


def esc(value):
    return html.escape(str(value or ""), quote=True)


def esc_lines(value):
    """Escape text and keep the JSON's line breaks as <br>."""
    return esc(value).replace("\n", "<br>")


def one_line(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(value or ""))).strip()


def asset_url(src, prefix=""):
    """Site-relative asset path, URL-encoded (file names contain spaces and CJK)."""
    path = str(src or "").lstrip("/")
    return prefix + quote(path) if path else ""


def load_json(relative):
    try:
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        sys.exit(f"build_seo: cannot read {relative}: {err}")


def load_data():
    works = [w for w in load_json("data/works.json") if w.get("visible") is not False]
    works.sort(key=lambda w: w.get("sort_order") or 0)
    for work in works:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", str(work.get("id", ""))):
            sys.exit(f"build_seo: invalid work id {work.get('id')!r}")
    return {
        "site": load_json("projects.json"),
        "works": works,
        "craft": load_json("data/craft.json"),
        "music": load_json("data/music.json"),
        "partners": load_json("data/partners.json"),
    }


def work_url(work):
    return f"{SITE_URL}{WORKS_DIR}/{work['id']}.html"


def same_as(data):
    contact = data["site"].get("contact", {})
    links = []
    if contact.get("instagram"):
        links.append(f"https://www.instagram.com/{contact['instagram']}/")
    if data["music"].get("soundcloud_url"):
        links.append(data["music"]["soundcloud_url"])
    return links


def description(data):
    roles = "、".join(data["site"]["hero"].get("roles", []))
    return f"{PERSON_NAME}（{SITE_NAME}），台灣音樂人與設計師：{roles}。"


def person_ld(data):
    contact = data["site"].get("contact", {})
    person = {
        "@type": "Person",
        "@id": SITE_URL + "#person",
        "name": PERSON_NAME,
        "alternateName": SITE_NAME,
        "url": SITE_URL,
        "jobTitle": data["site"]["hero"].get("roles", []),
        "description": " ".join(data["site"]["about"].get("paragraphs", [])),
        "address": {"@type": "PostalAddress", "addressCountry": "TW"},
        "knowsAbout": [c["name_en"] for c in data["craft"] if c.get("name_en")],
        "sameAs": same_as(data),
    }
    if contact.get("email"):
        person["email"] = "mailto:" + contact["email"]
    return person


def json_ld(obj):
    # "</" must not appear inside a <script> element.
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")


def head_block(data):
    desc = esc(description(data))
    photos = data["site"]["hero"].get("photos", [])
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL,
             "name": SITE_NAME, "inLanguage": "zh-TW", "author": {"@id": SITE_URL + "#person"}},
            person_ld(data),
        ],
    }
    lines = [
        f'<link rel="canonical" href="{SITE_URL}" />',
        '<meta property="og:type" content="website" />',
        f'<meta property="og:site_name" content="{SITE_NAME}" />',
        f'<meta property="og:title" content="{SITE_NAME} — {PERSON_NAME}" />',
        f'<meta property="og:description" content="{desc}" />',
        f'<meta property="og:url" content="{SITE_URL}" />',
        '<meta property="og:locale" content="zh_TW" />',
        f'<meta property="og:image" content="{asset_url(photos[0], SITE_URL)}" />' if photos else "",
        '<meta name="twitter:card" content="summary_large_image" />',
        f'<script type="application/ld+json">\n{json_ld(graph)}\n</script>',
    ]
    return "\n".join(line for line in lines if line)


def hero_block(data):
    return f"<h1>{PERSON_NAME} · {SITE_NAME}</h1>\n<p>{esc(description(data))}</p>"


def about_block(data):
    about = data["site"]["about"]
    roles = " · ".join(esc(r) for r in data["site"]["hero"].get("roles", []))
    paras = "\n".join(f"<p>{esc(p)}</p>" for p in about.get("paragraphs", []))
    facts = "\n".join(
        f"<li>{esc(f.get('num'))} {esc(f.get('label_zh'))} — {esc(f.get('label_en'))}</li>"
        for f in about.get("facts", [])
    )
    return f"<h2>{esc(about.get('title_zh'))}</h2>\n<p>{roles}</p>\n{paras}\n<ul>\n{facts}\n</ul>"


def works_block(data):
    items = "\n".join(
        f'<li><a href="{WORKS_DIR}/{esc(w["id"])}.html">{esc(one_line(w.get("title")))}</a>'
        f' — {esc(w.get("category"))} · {esc(w.get("year"))} · {esc(one_line(w.get("role") or w.get("summary")))}</li>'
        for w in data["works"]
    )
    return f"<ul>\n{items}\n</ul>"


def craft_block(data):
    return "\n".join(
        f"<article><h3>{esc(c.get('name_zh'))} {esc(c.get('name_en'))}</h3>"
        f"<p>{esc(c.get('desc_zh'))}</p><p>{esc(c.get('desc_en'))}</p></article>"
        for c in data["craft"]
    )


def partners_block(data):
    names = "、".join(
        esc(" ".join(x for x in (p.get("name_zh"), p.get("name_en")) if x)) for p in data["partners"]
    )
    return f"<p>{names}</p>"


def contact_block(data):
    contact = data["site"].get("contact", {})
    parts = []
    if contact.get("email"):
        parts.append(f'<a href="mailto:{esc(contact["email"])}">{esc(contact["email"])}</a>')
    if contact.get("instagram"):
        handle = esc(contact["instagram"])
        parts.append(f'<a href="https://www.instagram.com/{handle}/">Instagram @{handle}</a>')
    return "<p>" + " · ".join(parts) + "</p>"


def replace_marker(text, name, content):
    pattern = re.compile(rf"(<!--SEO:{name}-->).*?(<!--/SEO:{name}-->)", re.S)
    if not pattern.search(text):
        sys.exit(f"build_seo: marker SEO:{name} missing in index.html")
    return pattern.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(2)}", text, count=1)


def build_index(data):
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    blocks = {
        "head": head_block(data),
        "hero": hero_block(data),
        "about": about_block(data),
        "works": works_block(data),
        "craft": craft_block(data),
        "partners": partners_block(data),
        "contact": contact_block(data),
    }
    for name, content in blocks.items():
        text = replace_marker(text, name, content)
    path.write_text(text, encoding="utf-8")


WORK_PAGE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} — {site} · {person}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{url}" />
  <link rel="icon" href="../assets/favicon.ico">
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="{site}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{url}" />
  {og_image}
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
{ld}
  </script>
  <style>
    body {{ font-family: 'Noto Sans TC', 'Inter', system-ui, sans-serif; max-width: 760px; margin: 0 auto; padding: 32px 20px 64px; color: #222; line-height: 1.75; }}
    img {{ max-width: 100%; height: auto; border-radius: 8px; }}
    .meta {{ color: #777; font-size: 14px; }}
    a {{ color: inherit; }}
  </style>
</head>
<body>
  <nav><a href="../">← {site} · {person}</a></nav>
  <article>
    <h1>{title}</h1>
    <p class="meta">{category} · {year} · {role}</p>
    {image}
    <p>{content}</p>
    {link}
  </article>
  <footer><p class="meta">{site} · {person} — <a href="../#work">更多作品</a></p></footer>
</body>
</html>
"""


def work_page(work):
    url = work_url(work)
    image_src = asset_url(work.get("cover_image"))
    title = one_line(work.get("title"))
    text = one_line(work.get("content") or work.get("summary"))
    ld = {
        "@context": "https://schema.org",
        "@type": "CreativeWork",
        "name": title,
        "url": url,
        "genre": work.get("category"),
        "dateCreated": work.get("year"),
        "description": text,
        "creator": {"@type": "Person", "@id": SITE_URL + "#person", "name": PERSON_NAME},
    }
    if image_src:
        ld["image"] = SITE_URL + image_src
    link = work.get("link")
    return WORK_PAGE.format(
        title=esc(title),
        site=SITE_NAME,
        person=PERSON_NAME,
        desc=esc(f"{title} — {text}"[:160]),
        url=esc(url),
        og_image=f'<meta property="og:image" content="{esc(SITE_URL + image_src)}" />' if image_src else "",
        ld=json_ld(ld),
        category=esc(work.get("category")),
        year=esc(work.get("year")),
        role=esc_lines(work.get("role") or work.get("summary")),
        image=f'<img src="../{esc(image_src)}" alt="{esc(title)}">' if image_src else "",
        content=esc_lines(work.get("content") or work.get("summary")),
        link=f'<p><a href="{esc(link)}" rel="noopener">相關連結</a></p>' if link else "",
    )


def build_work_pages(data):
    out = ROOT / WORKS_DIR
    out.mkdir(exist_ok=True)
    wanted = {f"{w['id']}.html" for w in data["works"]}
    for stale in out.glob("*.html"):
        if stale.name not in wanted:  # work hidden or deleted in the CMS; page is regenerable
            stale.unlink()
    for work in data["works"]:
        (out / f"{work['id']}.html").write_text(work_page(work), encoding="utf-8")


def build_sitemap(data):
    urls = [SITE_URL] + [work_url(w) for w in data["works"]]
    body = "\n".join(f"  <url><loc>{esc(u)}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n</urlset>\n",
        encoding="utf-8",
    )


def build_llms(data):
    works = [
        f"- [{one_line(w.get('title'))}]({work_url(w)}): {w.get('category')} · {w.get('year')} · "
        f"{one_line(w.get('role') or w.get('summary'))}"
        for w in data["works"]
    ]
    lines = [
        f"# {SITE_NAME} — {PERSON_NAME}",
        "",
        f"> {description(data)}",
        "",
        *data["site"]["about"].get("paragraphs", []),
        "",
        "## Services",
        *[f"- {c.get('name_zh')} {c.get('name_en')}: {c.get('desc_zh')}" for c in data["craft"]],
        "",
        "## Works",
        *works,
        "",
        "## Links",
        *[f"- {link}" for link in same_as(data)],
    ]
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    data = load_data()
    build_index(data)
    build_work_pages(data)
    build_sitemap(data)
    build_llms(data)
    print(f"build_seo: index + {len(data['works'])} work pages + sitemap.xml + llms.txt")


if __name__ == "__main__":
    main()
