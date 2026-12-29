#!/usr/bin/env python3
"""Prepare the static PUCHA|DEV site with a shared header and SEO metadata."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(".")
BASE = "https://pucha.dev"

NAV_ITEMS = [
    ("/", "Startseite"),
    ("/it-beratung/", "Systemarchitektur"),
    ("/cyber-protection/", "Informationssicherheit"),
    ("/business/", "BCM"),
    ("/osint/", "OSINT"),
    ("/hack-journal/", "HACK JOURNAL"),
    ("/wissen/", "Wissen"),
    ("/nachweise/", "Nachweise"),
    ("/profil.html", "Profil"),
    ("/termin/", "Termin buchen"),
    ("/#kontakt", "Kontakt"),
]

HEADER_TEMPLATE = """<header class="pucha-site-header">
  <div class="pucha-site-header__inner">
    <a class="pucha-site-brand" href="/" aria-label="PUCHA|DEV – Startseite"><img src="/assets/brand/pucha-logo-schrift.webp" width="720" height="720" alt="PUCHA|DEV"></a>
    <nav class="pucha-site-nav" aria-label="Hauptnavigation">
      {links}
    </nav>
  </div>
</header>"""

STYLE = """
.pucha-site-header{position:sticky;top:0;z-index:1000;width:100%;background:rgba(10,10,13,.97);border-bottom:1px solid rgba(255,27,45,.35);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.pucha-site-header__inner{box-sizing:border-box;max-width:1240px;min-height:68px;margin:0 auto;padding:10px 22px;display:flex;align-items:center;gap:26px}
.pucha-site-brand{flex:0 0 auto;display:flex;align-items:center;text-decoration:none;min-width:0}
.pucha-site-brand img{display:block;width:auto;height:58px;max-width:170px;max-height:58px;object-fit:contain;object-position:left center}

.pucha-site-nav{display:flex;align-items:center;justify-content:flex-end;gap:clamp(10px,1.35vw,20px);min-width:0;flex:1}
.pucha-site-nav a{color:#e8e8eb;text-decoration:none;font-size:.82rem;font-weight:650;line-height:1.35;white-space:nowrap;padding:9px 0;border-bottom:2px solid transparent;transition:color .15s ease,border-color .15s ease}
.pucha-site-nav a:hover,.pucha-site-nav a[aria-current=page]{color:#fff;border-bottom-color:#ff1b2d}
.pucha-site-nav a:focus-visible,.pucha-site-brand:focus-visible{outline:2px solid #ff1b2d;outline-offset:4px;border-radius:2px}
@media(max-width:1100px){.pucha-site-header__inner{display:block;padding:12px 16px 8px}.pucha-site-brand{display:inline-flex;margin-bottom:8px}.pucha-site-brand img{height:50px;max-width:150px;max-height:50px}.pucha-site-nav{justify-content:flex-start;overflow-x:auto;overflow-y:hidden;gap:18px;padding:0 0 5px;scrollbar-width:thin;scrollbar-color:#ff1b2d #202027}.pucha-site-nav a{font-size:.78rem}}
@media(prefers-reduced-motion:reduce){.pucha-site-nav a{transition:none}}
"""

def page_url(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return BASE + "/"
    if rel.endswith("/index.html"):
        return BASE + "/" + rel[:-10]
    return BASE + "/" + quote(rel, safe="/.-_")

def get_meta(content: str, attr: str, value: str) -> str | None:
    pattern = re.compile(r"<meta\b(?=[^>]*\b" + re.escape(attr) + r"\s*=\s*['\"]" + re.escape(value) + r"['\"])[^>]*>", re.I)
    match = pattern.search(content)
    return match.group(0) if match else None

def meta_content(tag: str | None) -> str:
    if not tag:
        return ""
    match = re.search(r"\bcontent\s*=\s*['\"]([^'\"]*)['\"]", tag, re.I)
    return html.unescape(match.group(1)) if match else ""

def ensure_meta(content: str, attr: str, key: str, value: str) -> str:
    if get_meta(content, attr, key):
        return content
    tag = f'<meta {attr}="{key}" content="{html.escape(value, quote=True)}">'
    return re.sub(r"</head\s*>", "  " + tag + "\n</head>", content, count=1, flags=re.I)

def normalize_page(path: Path) -> tuple[str, bool]:
    content = path.read_text(encoding="utf-8")
    # Keep public contact details consistent across all generated HTML pages.
    canonical = page_url(path)
    title_match = re.search(r"<title[^>]*>(.*?)</title>", content, re.I | re.S)
    title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", title_match.group(1)))).strip() if title_match else "PUCHA|DEV"
    desc_tag = get_meta(content, "name", "description")
    description = meta_content(desc_tag) or "PUCHA|DEV: Systemarchitektur, Informationssicherheit, Business Continuity Management und OSINT für Unternehmen in Iserlohn und im Märkischen Kreis."
    robots = (meta_content(get_meta(content, "name", "robots")) or "").lower()
    indexable = "noindex" not in robots and path.name != "404.html"

    # One canonical URL per indexable page.
    if indexable:
        canonical_tag = re.compile(r"<link\b(?=[^>]*\brel=['\"]canonical['\"])[^>]*>", re.I)
        tag = f'<link rel="canonical" href="{canonical}">'
        if canonical_tag.search(content):
            content = canonical_tag.sub(tag, content, count=1)
        else:
            content = re.sub(r"</head\s*>", "  " + tag + "\n</head>", content, count=1, flags=re.I)

    # Complete social metadata without overwriting existing page-specific values.
    for attr, key, value in [
        ("property", "og:site_name", "PUCHA|DEV"),
        ("property", "og:locale", "de_DE"),
        ("property", "og:title", title),
        ("property", "og:description", description),
        ("property", "og:type", "website"),
        ("property", "og:url", canonical),
        ("property", "og:image", BASE + "/assets/banner_link_puchadev_v3.jpeg"),
        ("property", "og:image:alt", "PUCHA|DEV Markenbanner mit Systemarchitektur, Informationssicherheit, OSINT und Unternehmensberatung"),
        ("name", "twitter:image", BASE + "/assets/banner_link_puchadev_v3.jpeg"),
        ("name", "twitter:image:alt", "PUCHA|DEV Markenbanner"),
        ("name", "twitter:card", "summary_large_image"),
        ("name", "twitter:title", title),
        ("name", "twitter:description", description),
    ]:
        content = ensure_meta(content, attr, key, value)

    # Use the official PUCHA|DEV symbol as the site favicon.
    if not re.search(r'<link\b[^>]*\brel=["\'](?:shortcut )?icon["\']', content, re.I):
        content = re.sub(r'</head\s*>', '  <link rel="icon" href="/assets/brand/pucha-dev-mark.svg" type="image/svg+xml">\n</head>', content, count=1, flags=re.I)

    # Structured WebPage data helps search engines identify each document.
    if not re.search(r'<script\b[^>]*type=["\']application/ld\+json["\']', content, re.I):
        schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": title,
            "description": description,
            "url": canonical,
            "inLanguage": "de-DE",
            "isPartOf": {"@type": "WebSite", "name": "PUCHA|DEV", "url": BASE + "/"},
        }
        if path.name == "index.html" and path.parent == ROOT:
            schema["@type"] = "ProfilePage"
            schema["mainEntity"] = {
                "@type": "Person",
                "name": "David Puchalla",
                "url": BASE + "/profil.html",
                "jobTitle": "Systemarchitekt",
                "knowsAbout": [
                    "Systemarchitektur", "Informationssicherheit",
                    "Business Continuity Management", "Open Source Intelligence",
                    "IT-Service-Management"
                ],
            }
        block = '<script type="application/ld+json">\n' + json.dumps(schema, ensure_ascii=False, separators=(",", ":")) + '\n</script>\n'
        content = re.sub(r"</head\s*>", block + "</head>", content, count=1, flags=re.I)

    # Replace every existing header with the same crawlable, accessible navigation.
    links = []
    current_path = "/" + path.relative_to(ROOT).as_posix()
    if current_path.endswith("/index.html"):
        current_path = current_path[:-10]
    if current_path == "/index.html":
        current_path = "/"
    for href, label in NAV_ITEMS:
        active = (href == current_path) or (href.endswith("/") and href != "/" and current_path.startswith(href))
        aria = ' aria-current="page"' if active else ""
        links.append(f'<a href="{href}"{aria}>{label}</a>')
    header = HEADER_TEMPLATE.format(links="\n      ".join(links))
    if re.search(r"<header\b[^>]*>[\s\S]*?</header\s*>", content, re.I):
        content = re.sub(r"<header\b[^>]*>[\s\S]*?</header\s*>", header, content, count=1, flags=re.I)
    else:
        content = re.sub(r"<body\b[^>]*>", lambda m: m.group(0) + "\n" + header, content, count=1, flags=re.I)

    if "pucha-site-header" not in content:
        content = re.sub(r"</head\s*>", "<style id=\"pucha-global-navigation\">\n" + STYLE + "\n</style>\n</head>", content, count=1, flags=re.I)
    elif not re.search(r'<style id=["\']pucha-global-navigation["\']', content, re.I):
        content = re.sub(r"</head\s*>", "<style id=\"pucha-global-navigation\">\n" + STYLE + "\n</style>\n</head>", content, count=1, flags=re.I)

    return content, indexable

def main() -> None:
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "node_modules" not in p.parts)
    sitemap_urls = []
    for path in pages:
        content, indexable = normalize_page(path)
        path.write_text(content, encoding="utf-8")
        if indexable:
            sitemap_urls.append(page_url(path))
    urls = "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in sitemap_urls)
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /assets/nachweise/\nSitemap: " + BASE + "/sitemap.xml\n", encoding="utf-8")
    print(f"Prepared {len(pages)} HTML pages; {len(sitemap_urls)} indexable URLs in sitemap.")

if __name__ == "__main__":
    main()
