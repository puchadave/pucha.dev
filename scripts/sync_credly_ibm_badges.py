#!/usr/bin/env python3
"""Sync public IBM-issued Credly badges to the static PUCHA|DEV portfolio.

Source endpoint: https://www.credly.com/users/puchadev/badges.json
This is a public Credly earner endpoint, not an authenticated issuer API.
Only public badge records whose issuer identifies as IBM are published.
"""
from __future__ import annotations

import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
USERNAME = "puchadev"
PROFILE_URL = f"https://www.credly.com/users/{USERNAME}"
WALLET_URL = f"{PROFILE_URL}/badges/credly"
START_MARKER = "<!-- IBM-CREDLY-BADGES:START -->"
END_MARKER = "<!-- IBM-CREDLY-BADGES:END -->"
JSON_PATH = ROOT / "assets/nachweise/credly/ibm-badges.json"
PAGE_PATH = ROOT / "nachweise/ibm-skillsbuild/index.html"
MANIFEST_PATH = ROOT / "assets/nachweise/manifest.json"
API_URL = f"{PROFILE_URL}/badges.json"
USER_AGENT = "PUCHA-DEV-CredlyPortfolioSync/1.0"
MAX_PAGES = 20


def fetch_json(url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {"www.credly.com", "credly.com"}:
        raise ValueError(f"Refusing unexpected Credly pagination URL: {url}")
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    with urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"Credly returned HTTP {response.status}")
        payload = response.read()
    return json.loads(payload.decode("utf-8"))


def nested_name(value) -> str:
    if isinstance(value, dict):
        return str(value.get("name") or value.get("display_name") or "")
    if isinstance(value, str):
        return value
    return ""


def extract_issuer(badge: dict, template: dict) -> str:
    return (
        nested_name(template.get("issuer"))
        or nested_name(badge.get("issuer"))
        or str(template.get("issuer_name") or badge.get("issuer_name") or "")
    ).strip()


def extract_badges() -> list[dict]:
    url = API_URL
    visited: set[str] = set()
    results: dict[str, dict] = {}

    for _ in range(MAX_PAGES):
        if not url or url in visited:
            break
        visited.add(url)
        payload = fetch_json(url)
        entries = payload.get("data") or []
        if not isinstance(entries, list):
            raise ValueError("Credly response has no valid data array")

        for badge in entries:
            if not isinstance(badge, dict):
                continue
            template = badge.get("badge_template") or {}
            if not isinstance(template, dict):
                template = {}

            issuer = extract_issuer(badge, template)
            if "ibm" not in issuer.casefold():
                continue

            badge_id = str(badge.get("id") or badge.get("badge_id") or "").strip()
            name = str(template.get("name") or badge.get("name") or "").strip()
            if not badge_id or not name:
                continue

            raw_skills = template.get("skills") or badge.get("skills") or []
            skills = []
            if isinstance(raw_skills, list):
                for skill in raw_skills:
                    skill_name = nested_name(skill) or (str(skill) if skill else "")
                    if skill_name and skill_name not in skills:
                        skills.append(skill_name)

            image_url = str(template.get("image_url") or badge.get("image_url") or "")
            if image_url:
                image_host = urlparse(image_url).hostname
                if image_host != "images.credly.com":
                    image_url = ""

            results[badge_id] = {
                "id": badge_id,
                "name": name,
                "issuer": issuer,
                "issued_on": badge.get("issued_at") or badge.get("issued_on"),
                "expires_on": badge.get("expires_at") or badge.get("expires_on"),
                "state": badge.get("state") or "public",
                "description": str(template.get("description") or badge.get("description") or ""),
                "skills": skills,
                "image_url": image_url,
                "credential_url": f"https://www.credly.com/badges/{badge_id}/public_url",
                "badge_template_url": str(template.get("url") or ""),
            }

        metadata = payload.get("metadata") or {}
        next_url = metadata.get("next_page_url") if isinstance(metadata, dict) else None
        if not next_url:
            links = payload.get("links") or {}
            if isinstance(links, dict):
                next_value = links.get("next")
                next_url = next_value.get("href") if isinstance(next_value, dict) else next_value
        url = str(next_url) if next_url else ""

    if not results:
        raise RuntimeError(
            "No public IBM-issued Credly badges were returned. "
            "Existing portfolio files were left unchanged."
        )

    return sorted(
        results.values(),
        key=lambda item: (str(item.get("issued_on") or ""), item["name"].casefold()),
        reverse=True,
    )


def format_date(value) -> str:
    if not value:
        return "Ausstellungsdatum laut Credly-Profil"
    text = str(value)
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc).strftime("%d.%m.%Y")
    except ValueError:
        return html.escape(text[:30])


def render_cards(badges: list[dict]) -> str:
    cards = []
    for badge in badges:
        name = html.escape(badge["name"])
        issuer = html.escape(badge["issuer"])
        description = html.escape(badge["description"])
        credential_url = html.escape(badge["credential_url"], quote=True)
        date_text = html.escape(format_date(badge.get("issued_on")))
        skills = [html.escape(x) for x in badge.get("skills", [])[:18]]
        skill_line = (
            '<p class="skills">Kompetenzen: ' + " · ".join(skills) + "</p>"
            if skills else ""
        )
        image = ""
        if badge.get("image_url"):
            image = (
                f'<img src="{html.escape(badge["image_url"], quote=True)}" '
                f'alt="{name} Badge-Grafik" loading="lazy" '
                'style="width:112px;height:auto;display:block;margin:0 0 14px">'
            )
        expiry = ""
        if badge.get("expires_on"):
            expiry = f'<p class="meta">Gültig bis: {html.escape(format_date(badge["expires_on"]))}</p>'

        cards.append(
            '<article class="card">'
            f'<div class="tag">{issuer.upper()} · DIGITAL BADGE</div>'
            f'{image}<h3>{name}</h3>'
            f'<p class="meta">Ausgestellt: {date_text}</p>'
            f'<p>{description}</p>'
            f'{skill_line}{expiry}'
            f'<p><a href="{credential_url}" target="_blank" rel="noopener noreferrer">'
            'Persönlichen Credly-Nachweis verifizieren</a></p>'
            '</article>'
        )
    return '<div class="grid">\n' + "\n".join(cards) + '\n</div>'


def update_page(badges: list[dict]) -> None:
    page = PAGE_PATH.read_text(encoding="utf-8")
    if page.count(START_MARKER) != 1 or page.count(END_MARKER) != 1:
        raise RuntimeError("IBM Credly markers missing or duplicated in IBM portfolio page")
    start = page.index(START_MARKER) + len(START_MARKER)
    end = page.index(END_MARKER)
    if end <= start:
        raise RuntimeError("IBM Credly markers are in the wrong order")
    page = page[:start] + "\n" + render_cards(badges) + "\n" + page[end:]
    PAGE_PATH.write_text(page, encoding="utf-8")


def update_manifest(badges: list[dict], today: str) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    categories = manifest.setdefault("categories", [])
    if not any(item.get("id") == "ibm-skillsbuild" for item in categories):
        categories.append({
            "id": "ibm-skillsbuild",
            "label": "IBM SkillsBuild · Credly Digital Badges",
            "path": "assets/nachweise/credly/",
        })

    records = manifest.setdefault("records", [])
    records = [r for r in records if r.get("category") != "ibm-skillsbuild"]
    for badge in badges:
        records.append({
            "id": "ibm-credly-" + badge["id"],
            "category": "ibm-skillsbuild",
            "record_type": "digital_badge",
            "title": badge["name"],
            "issuer": badge["issuer"],
            "date": badge.get("issued_on"),
            "credential_id": badge["id"],
            "verification_url": badge["credential_url"],
            "badge_template_url": badge.get("badge_template_url"),
            "uploaded": False,
            "sync_source": "Credly public earner profile",
            "last_checked": today,
        })
    manifest["records"] = records
    manifest["credly_ibm_sync"] = {
        "username": USERNAME,
        "profile_url": PROFILE_URL,
        "wallet_url": WALLET_URL,
        "source_endpoint": API_URL,
        "last_checked": today,
        "badge_count": len(badges),
        "issuer_filter": "IBM",
    }
    manifest["updated_at"] = today
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    today = datetime.now(timezone.utc).date().isoformat()
    badges = extract_badges()

    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "source": "Credly public earner profile",
        "profile_url": PROFILE_URL,
        "wallet_url": WALLET_URL,
        "source_endpoint": API_URL,
        "updated_at": today,
        "badge_count": len(badges),
        "badges": badges,
    }
    JSON_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    update_page(badges)
    update_manifest(badges, today)
    print(f"Synced {len(badges)} public IBM Credly badge(s) for {USERNAME}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Credly sync failed: {exc}", file=sys.stderr)
        raise
