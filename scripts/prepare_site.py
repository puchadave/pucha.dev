#!/usr/bin/env python3
"""Build a consistent PUCHA|DEV header and SEO metadata for every HTML page."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(".")
BASE = "https://pucha.dev"
SOCIAL_IMAGE = BASE + "/assets/brand/pucha-main-banner-og.jpg"

# One global navigation is used for every canonical page and every legacy route.
NAV_ITEMS = [
    ("/", "Startseite", "home"),
    ("/#leistungen", "Leistungen", "services"),
    ("/hack-journal/", "HACK JOURNAL", "journal"),
    ("/wissen/", "Wissen", "knowledge"),
    ("/nachweise/", "Nachweise", "proof"),
    ("/profil.html", "Profil", "profile"),
    ("/termin/", "Termin", "appointment"),
    ("/#kontakt", "Kontakt", "contact"),
]

HEADER_TEMPLATE = """<header class="pucha-site-header">
  <div class="pucha-site-header__inner">
    <a class="pucha-site-brand" href="/" aria-label="PUCHA|DEV – Startseite">
      <img src="/assets/brand/pucha-logo-schrift.webp" alt="PUCHA|DEV" fetchpriority="high" decoding="async">
    </a>
    <nav class="pucha-site-nav" aria-label="Hauptnavigation">
      {links}
    </nav>
  </div>
</header>"""

STYLE = """
.pucha-site-header{position:sticky;top:0;z-index:1000;width:100%;background:rgba(10,10,13,.97);border-bottom:1px solid rgba(255,27,45,.35);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.pucha-site-header__inner{box-sizing:border-box;max-width:1280px;min-height:78px;margin:0 auto;padding:8px 22px;display:flex;align-items:center;gap:clamp(16px,2.2vw,30px)}
.pucha-site-brand{flex:0 1 250px;width:250px;height:64px;min-width:0;max-width:250px;display:flex;align-items:center;justify-content:flex-start;text-decoration:none}
.pucha-site-brand img{display:block;width:250px;height:64px;max-width:250px;max-height:64px;object-fit:contain;object-position:left center;flex:0 1 auto}
.pucha-site-nav{display:flex;align-items:center;justify-content:flex-end;gap:clamp(9px,1.35vw,19px);min-width:0;flex:1}
.pucha-site-nav a{color:#e8e8eb;text-decoration:none;font-size:clamp(.72rem,.82vw,.84rem);font-weight:680;line-height:1.3;white-space:nowrap;padding:10px 0;border-bottom:2px solid transparent;transition:color .15s ease,border-color .15s ease}
.pucha-site-nav a:hover,.pucha-site-nav a[aria-current=page]{color:#fff;border-bottom-color:#ff1b2d}
.pucha-site-nav a.pucha-nav-cta{padding:9px 13px;border:1px solid #ff1b2d;border-radius:4px;background:#ff1b2d;color:#fff}
.pucha-site-nav a.pucha-nav-cta:hover{background:transparent;color:#fff}
.pucha-site-nav a:focus-visible,.pucha-site-brand:focus-visible{outline:2px solid #ff1b2d;outline-offset:4px;border-radius:2px}
@media(max-width:1050px){.pucha-site-header__inner{display:block;padding:9px 16px 7px}.pucha-site-brand{display:flex;width:220px;height:56px;max-width:220px;margin:0 0 5px}.pucha-site-brand img{width:220px;height:56px;max-width:220px;max-height:56px}.pucha-site-nav{justify-content:flex-start;overflow-x:auto;overflow-y:hidden;gap:clamp(14px,2.2vw,22px);padding:0 0 5px;scrollbar-width:thin;scrollbar-color:#ff1b2d #202027}.pucha-site-nav a{font-size:.77rem}.pucha-site-nav a.pucha-nav-cta{padding:7px 11px}}
@media(max-width:520px){.pucha-site-header__inner{padding-left:12px;padding-right:12px}.pucha-site-brand{width:190px;height:50px;max-width:190px}.pucha-site-brand img{width:190px;height:50px;max-width:190px;max-height:50px}.pucha-site-nav{gap:16px}.pucha-site-nav a{font-size:.74rem}}
@media(prefers-reduced-motion:reduce){.pucha-site-nav a{transition:none}}
"""

def plain_text(value: str) -> str:
    value = re.sub(r"<(script|style)\b[^>]*>[\s\S]*?</\1\s*>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()

def page_url(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return BASE + "/"
    if rel.endswith("/index.html"):
        return BASE + "/" + rel[:-10]
    return BASE + "/" + quote(rel, safe="/.-_")

def find_meta(content: str, attr: str, key: str) -> str | None:
    pattern = re.compile(
        r"<meta\b(?=[^>]*\b" + re.escape(attr) + r"\s*=\s*['\"]" +
        re.escape(key) + r"['\"])[^>]*>",
        re.I,
    )
    match = pattern.search(content)
    return match.group(0) if match else None

def meta_content(tag: str | None) -> str:
    if not tag:
        return ""
    match = re.search(r"\bcontent\s*=\s*['\"]([^'\"]*)['\"]", tag, re.I)
    return html.unescape(match.group(1)) if match else ""

def set_meta(content: str, attr: str, key: str, value: str) -> str:
    """Insert or replace a meta value, so stale existing tags are corrected too."""
    escaped = html.escape(value, quote=True)
    pattern = re.compile(
        r"<meta\b(?=[^>]*\b" + re.escape(attr) + r"\s*=\s*['\"]" +
        re.escape(key) + r"['\"])[^>]*>",
        re.I,
    )
    match = pattern.search(content)
    if match:
        tag = match.group(0)
        content_pattern = re.compile(r"(\bcontent\s*=\s*)['\"][^'\"]*['\"]", re.I)
        if content_pattern.search(tag):
            replacement = content_pattern.sub(lambda m: m.group(1) + '"' + escaped + '"', tag, count=1)
        else:
            replacement = tag[:-1] + ' content="' + escaped + '">'
        return content[:match.start()] + replacement + content[match.end():]
    tag = f'<meta {attr}="{key}" content="{escaped}">'
    return re.sub(r"</head\s*>", "  " + tag + "\n</head>", content, count=1, flags=re.I)

def set_title(content: str, value: str) -> str:
    escaped = html.escape(value, quote=False)
    pattern = re.compile(r"<title\b[^>]*>[\s\S]*?</title\s*>", re.I)
    replacement = "<title>" + escaped + "</title>"
    if pattern.search(content):
        return pattern.sub(replacement, content, count=1)
    return re.sub(r"</head\s*>", "  " + replacement + "\n</head>", content, count=1, flags=re.I)

def shorten(value: str, limit: int) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) <= limit:
        return value
    cut = value.rfind(" ", 0, limit - 1)
    if cut < int(limit * 0.60):
        cut = limit - 1
    return value[:cut].rstrip(" ,;:–-") + "…"

def optimized_title(existing: str, heading: str, path: Path) -> str:
    title = plain_text(existing)
    if not title:
        title = heading or "Systemarchitektur und Informationssicherheit"
    if path == ROOT / "profil.html" and "Systemarchitekt" in title:
        return "David Puchalla – Systemarchitekt & BCM | PUCHA|DEV"
    if len(title) <= 65:
        return title
    # Keep the page's main query phrase; replace long generic suffixes with the brand.
    primary = title.split(" | ", 1)[0].strip()
    suffix = " | PUCHA|DEV"
    primary = shorten(primary, 65 - len(suffix))
    return primary + suffix

def read_heading(content: str) -> str:
    match = re.search(r"<h1\b[^>]*>([\s\S]*?)</h1\s*>", content, re.I)
    return plain_text(match.group(1)) if match else ""

def read_intro(content: str) -> str:
    main_match = re.search(r"<main\b[^>]*>([\s\S]*?)</main\s*>", content, re.I)
    fragment = main_match.group(1) if main_match else content
    candidates = re.findall(r"<p\b[^>]*>([\s\S]*?)</p\s*>", fragment, re.I)
    for candidate in candidates:
        text = plain_text(candidate)
        if len(text) >= 70 and not text.lower().startswith(("startseite", "stand:", "©")):
            return text
    return ""

def update_canonical(content: str, canonical: str) -> str:
    pattern = re.compile(r"<link\b(?=[^>]*\brel\s*=\s*['\"]canonical['\"])[^>]*>", re.I)
    tag = f'<link rel="canonical" href="{html.escape(canonical, quote=True)}">'
    if pattern.search(content):
        return pattern.sub(tag, content, count=1)
    return re.sub(r"</head\s*>", "  " + tag + "\n</head>", content, count=1, flags=re.I)

def current_section(path: str, key: str) -> bool:
    if key == "home":
        return path == "/"
    if key == "services":
        return any(path.startswith(prefix) for prefix in (
            "/it-beratung/", "/cyber-protection/", "/business/", "/osint/", "/cyberstalking/"
        ))
    if key == "journal":
        return path.startswith("/hack-journal/") or path.startswith("/regional-intelligence/")
    if key == "knowledge":
        return path.startswith("/wissen/")
    if key == "proof":
        return path.startswith("/nachweise/")
    if key == "profile":
        return path == "/profil.html"
    if key == "appointment":
        return path.startswith("/termin/")
    return False

def navigation_for(path: str) -> str:
    links = []
    for href, label, key in NAV_ITEMS:
        active = current_section(path, key)
        aria = ' aria-current="page"' if active else ""
        css = ' class="pucha-nav-cta"' if key == "appointment" else ""
        links.append(f'<a href="{href}"{css}{aria}>{label}</a>')
    return "\n      ".join(links)

def breadcrumb_items(path: Path, canonical: str) -> list[dict[str, str]]:
    items = [{"name": "Startseite", "url": BASE + "/"}]
    rel_parent = path.parent
    if str(rel_parent) != ".":
        accumulated = Path()
        for part in rel_parent.parts:
            accumulated = accumulated / part
            index_file = ROOT / accumulated / "index.html"
            if index_file.is_file():
                parent_content = index_file.read_text(encoding="utf-8")
                parent_heading = read_heading(parent_content)
                parent_title = re.search(r"<title\b[^>]*>([\s\S]*?)</title>", parent_content, re.I)
                label = parent_heading or (plain_text(parent_title.group(1)) if parent_title else part.replace("-", " ").title())
                items.append({"name": label, "url": page_url(index_file)})
    heading = read_heading(path.read_text(encoding="utf-8"))
    if not heading:
        heading = path.stem.replace("-", " ").replace("_", " ").title()
    if canonical != BASE + "/" and (not items or items[-1]["url"] != canonical):
        items.append({"name": heading, "url": canonical})
    return items

def ensure_jsonld(content: str, data: dict) -> str:
    block = '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + '\n</script>\n'
    return re.sub(r"</head\s*>", block + "</head>", content, count=1, flags=re.I)

def normalize_page(path: Path) -> tuple[str, bool, dict]:
    content = path.read_text(encoding="utf-8")
    canonical = page_url(path)
    robots = (meta_content(find_meta(content, "name", "robots")) or "").lower()
    indexable = "noindex" not in robots and path.name != "404.html"

    # Every page has a viewport declaration and a predictable language attribute.
    content = set_meta(content, "name", "viewport", "width=device-width, initial-scale=1")
    if not re.search(r"<html\b[^>]*\blang\s*=", content, re.I):
        content = re.sub(r"<html\b", '<html lang="de"', content, count=1, flags=re.I)

    heading = read_heading(content)
    title_match = re.search(r"<title\b[^>]*>([\s\S]*?)</title\s*>", content, re.I)
    existing_title = plain_text(title_match.group(1)) if title_match else ""
    desc = meta_content(find_meta(content, "name", "description"))

    if indexable:
        title = optimized_title(existing_title, heading, path)
        if not desc:
            desc = read_intro(content) or heading or "Systemarchitektur, Informationssicherheit, Notfallvorsorge und OSINT für Unternehmen."
        desc = shorten(plain_text(desc), 160)
        content = set_title(content, title)
        content = set_meta(content, "name", "description", desc)
        content = set_meta(content, "name", "robots", "index,follow,max-image-preview:large")
        content = update_canonical(content, canonical)

        # Social metadata follows the canonical page title and description exactly.
        og_type = "article" if (
            path.as_posix().startswith("hack-journal/") or
            path.as_posix().startswith("regional-intelligence/") or
            path.as_posix().startswith("nachweise/qualifikationen/") or
            path.as_posix().startswith("cyberstalking/")
        ) else "website"
        social_values = [
            ("property", "og:locale", "de_DE"),
            ("property", "og:site_name", "PUCHA|DEV"),
            ("property", "og:title", title),
            ("property", "og:description", desc),
            ("property", "og:type", og_type),
            ("property", "og:url", canonical),
            ("property", "og:image", SOCIAL_IMAGE),
            ("property", "og:image:alt", "PUCHA|DEV – Systemarchitektur, Informationssicherheit, BCM und OSINT"),
            ("property", "og:image:type", "image/jpeg"),
            ("property", "og:image:width", "2688"),
            ("property", "og:image:height", "1512"),
            ("name", "twitter:card", "summary_large_image"),
            ("name", "twitter:title", title),
            ("name", "twitter:description", desc),
            ("name", "twitter:image", SOCIAL_IMAGE),
            ("name", "twitter:image:alt", "PUCHA|DEV Markenbanner"),
        ]
        for attr, key, value in social_values:
            content = set_meta(content, attr, key, value)

        # Provide a useful WebPage entity where a page has no structured data yet.
        if not re.search(r'<script\b[^>]*type=["\']application/ld\+json["\']', content, re.I):
            page_schema = {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": title,
                "description": desc,
                "url": canonical,
                "inLanguage": "de-DE",
                "isPartOf": {"@type": "WebSite", "name": "PUCHA|DEV", "url": BASE + "/"},
                "primaryImageOfPage": {"@type": "ImageObject", "url": SOCIAL_IMAGE},
            }
            content = ensure_jsonld(content, page_schema)

        # BreadcrumbList structured data is added to every indexable URL.
        if '"@type":"BreadcrumbList"' not in content and '"@type": "BreadcrumbList"' not in content:
            breadcrumb_schema = {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": position,
                        "name": item["name"],
                        "item": item["url"],
                    }
                    for position, item in enumerate(breadcrumb_items(path, canonical), start=1)
                ],
            }
            content = ensure_jsonld(content, breadcrumb_schema)
    else:
        # Legacy redirect and error pages remain excluded from search indexes and the sitemap.
        if path.name == "404.html":
            content = set_meta(content, "name", "robots", "noindex,follow")

    # Use one identical, crawlable navigation on every HTML page.
    current_path = "/" + path.relative_to(ROOT).as_posix()
    if current_path.endswith("/index.html"):
        current_path = current_path[:-10]
    if current_path == "/index.html":
        current_path = "/"
    header = HEADER_TEMPLATE.format(links=navigation_for(current_path))
    if re.search(r"<header\b[^>]*>[\s\S]*?</header\s*>", content, re.I):
        content = re.sub(r"<header\b[^>]*>[\s\S]*?</header\s*>", header, content, count=1, flags=re.I)
    else:
        content = re.sub(r"<body\b[^>]*>", lambda match: match.group(0) + "\n" + header, content, count=1, flags=re.I)

    style_block = '<style id="pucha-global-navigation">\n' + STYLE + '\n</style>'
    style_pattern = re.compile(r'<style\b[^>]*\bid=["\']pucha-global-navigation["\'][^>]*>[\s\S]*?</style\s*>', re.I)
    if style_pattern.search(content):
        content = style_pattern.sub(style_block, content, count=1)
    else:
        content = re.sub(r"</head\s*>", style_block + "\n</head>", content, count=1, flags=re.I)

    word_count = len(re.findall(r"\b[\wÄÖÜäöüß-]+\b", plain_text(content)))
    audit = {
        "path": path.as_posix(),
        "url": canonical,
        "indexable": indexable,
        "title": plain_text(re.search(r"<title\b[^>]*>([\s\S]*?)</title\s*>", content, re.I).group(1)) if re.search(r"<title\b[^>]*>([\s\S]*?)</title\s*>", content, re.I) else "",
        "title_length": len(plain_text(re.search(r"<title\b[^>]*>([\s\S]*?)</title\s*>", content, re.I).group(1))) if re.search(r"<title\b[^>]*>([\s\S]*?)</title\s*>", content, re.I) else 0,
        "description_length": len(meta_content(find_meta(content, "name", "description"))),
        "h1_count": len(re.findall(r"<h1\b", content, re.I)),
        "word_count": word_count,
    }
    return content, indexable, audit

def main() -> None:
    pages = sorted(
        path for path in ROOT.rglob("*.html")
        if ".git" not in path.parts and "node_modules" not in path.parts and "assets" not in path.parts
    )
    sitemap_urls: list[str] = []
    audits: list[dict] = []
    warnings: list[str] = []

    for path in pages:
        content, indexable, audit = normalize_page(path)
        path.write_text(content, encoding="utf-8")
        audits.append(audit)
        if indexable:
            sitemap_urls.append(page_url(path))
            if audit["h1_count"] != 1:
                warnings.append(f'{path}: expected one H1, found {audit["h1_count"]}')
            if audit["word_count"] < 160:
                warnings.append(f'{path}: short indexable content ({audit["word_count"]} words)')

    urls = "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in sitemap_urls)
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        urls + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /assets/nachweise/\nSitemap: " + BASE + "/sitemap.xml\n",
        encoding="utf-8",
    )

    print(f"Prepared {len(pages)} HTML pages; {len(sitemap_urls)} indexable URLs; {len(pages)-len(sitemap_urls)} noindex/redirect pages.")
    print("Applied one shared header, one official logo, normalized titles/descriptions, Open Graph, Twitter, canonical URLs and BreadcrumbList.")
    for warning in warnings:
        print("SEO REVIEW: " + warning)

if __name__ == "__main__":
    main()
