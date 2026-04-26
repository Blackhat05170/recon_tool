import re
from html import unescape
from urllib.parse import urljoin, urlparse


META_TAG_PATTERN = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
LINK_TAG_PATTERN = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
TITLE_PATTERN = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
HREF_PATTERN = re.compile(
    r"<a\b[^>]*href\s*=\s*(['\"])(.*?)\1",
    re.IGNORECASE | re.DOTALL,
)
ATTR_PATTERN = re.compile(
    r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)",
    re.DOTALL,
)

TITLE_SUFFIXES = {
    "GitHub": ["github", "overview", "github · build and ship software on a single, collaborative platform"],
    "Instagram": ["instagram photos and videos", "instagram"],
    "Reddit": ["reddit", "reddit - dive into anything"],
    "Telegram": ["telegram", "telegram: contact"],
    "TikTok": ["tiktok", "tiktok - make your day"],
    "Facebook": ["facebook", "facebook log in or sign up"],
}

BIO_BLOCKLIST = [
    "log into facebook",
    "join facebook",
    "create an account or log in",
    "tiktok - make your day",
    "reddit - dive into anything",
    "sign up for facebook",
]

GENERIC_DISPLAY_MARKERS = {
    "Facebook": ["facebook"],
    "Instagram": ["instagram"],
    "Reddit": ["reddit - please wait for verification", "reddit"],
    "Telegram": ["telegram: contact @"],
    "TikTok": ["tiktok"],
}

DEFAULT_IMAGE_MARKERS = [
    "telegram.org/img/t_logo",
    "static.xx.fbcdn.net",
]

POST_LINK_PATTERNS = {
    "Instagram": [r"/p/", r"/reel/", r"/tv/"],
    "Facebook": [r"/posts/", r"/videos/", r"/photo/"],
    "TikTok": [r"/video/"],
    "Reddit": [r"/comments/"],
    "GitHub": [r"/status/", r"/pull/", r"/issues/"],
}


def normalize_text(value):
    if not value:
        return ""
    normalized = re.sub(r"\s+", " ", unescape(value))
    return normalized.strip()


def parse_attributes(tag_text):
    attributes = {}
    for match in ATTR_PATTERN.finditer(tag_text):
        key = match.group(1).lower()
        value = match.group(2).strip("\"'")
        attributes[key] = unescape(value)
    return attributes


def extract_meta_content(html_text, names):
    wanted = {name.lower() for name in names}
    for match in META_TAG_PATTERN.finditer(html_text):
        attributes = parse_attributes(match.group(0))
        for field in ("property", "name", "itemprop"):
            meta_name = attributes.get(field, "").lower()
            if meta_name in wanted and attributes.get("content"):
                return normalize_text(attributes["content"])
    return ""


def extract_link_href(html_text, rel_values):
    wanted = {value.lower() for value in rel_values}
    for match in LINK_TAG_PATTERN.finditer(html_text):
        attributes = parse_attributes(match.group(0))
        rel = attributes.get("rel", "").lower()
        rel_parts = {item.strip() for item in rel.split()}
        if rel_parts.intersection(wanted) and attributes.get("href"):
            return normalize_text(attributes["href"])
    return ""


def extract_title(html_text):
    match = TITLE_PATTERN.search(html_text)
    if not match:
        return ""
    return normalize_text(match.group(1))


def clean_display_name(platform_name, title, username):
    if not title:
        return ""

    cleaned = title
    suffixes = TITLE_SUFFIXES.get(platform_name, [])
    for suffix in suffixes:
        pattern = re.compile(rf"\s*(?:-|·|•|:)\s*{re.escape(suffix)}\s*$", re.IGNORECASE)
        cleaned = pattern.sub("", cleaned)

    cleaned = cleaned.strip(" -|:")
    if cleaned.lower() == username.lower():
        return cleaned
    return cleaned


def display_name_is_generic(platform_name, display_name):
    normalized = display_name.lower().strip()
    if not normalized:
        return True
    for marker in GENERIC_DISPLAY_MARKERS.get(platform_name, []):
        if marker in normalized:
            return True
    return False


def extract_display_name(platform_name, html_text, username):
    title_candidates = [
        extract_meta_content(html_text, ["og:title", "twitter:title"]),
        extract_title(html_text),
    ]
    for candidate in title_candidates:
        cleaned = clean_display_name(platform_name, candidate, username)
        if cleaned and not display_name_is_generic(platform_name, cleaned):
            return cleaned
    return ""


def extract_bio(html_text):
    bio = extract_meta_content(
        html_text,
        ["description", "og:description", "twitter:description"],
    )
    if not bio:
        return ""

    normalized = bio.lower()
    for marker in BIO_BLOCKLIST:
        if marker in normalized:
            return ""
    return bio


def extract_profile_image_url(profile_url, html_text):
    image_url = extract_meta_content(
        html_text,
        ["og:image", "twitter:image", "twitter:image:src"],
    )
    if not image_url:
        image_url = extract_link_href(html_text, ["image_src"])
    if not image_url:
        return ""
    absolute_url = urljoin(profile_url, image_url)
    normalized = absolute_url.lower()
    for marker in DEFAULT_IMAGE_MARKERS:
        if marker in normalized:
            return ""
    return absolute_url


def extract_public_post_links(platform_name, profile_url, html_text):
    patterns = POST_LINK_PATTERNS.get(platform_name, [])
    if not patterns:
        return []

    links = []
    seen = set()

    for match in HREF_PATTERN.finditer(html_text):
        href = normalize_text(match.group(2))
        if not href or href.startswith("#") or href.startswith("javascript:"):
            continue

        absolute_url = urljoin(profile_url, href)
        parsed = urlparse(absolute_url)
        if not parsed.scheme.startswith("http"):
            continue

        path = parsed.path.lower()
        if not any(pattern in path for pattern in patterns):
            continue

        if absolute_url in seen:
            continue

        seen.add(absolute_url)
        links.append(absolute_url)
        if len(links) >= 6:
            break

    return links


def extract_public_profile_data(platform_name, profile_url, html_text, username):
    display_name = extract_display_name(platform_name, html_text, username)
    bio = extract_bio(html_text)
    profile_image_url = extract_profile_image_url(profile_url, html_text)
    public_post_links = extract_public_post_links(platform_name, profile_url, html_text)

    return {
        "platform": platform_name,
        "username": username,
        "profile_url": profile_url,
        "display_name": display_name,
        "bio": bio,
        "profile_image_url": profile_image_url,
        "public_post_links": public_post_links,
    }


def is_substantive_profile_data(profile_data):
    return any(
        [
            bool(profile_data.get("display_name")),
            bool(profile_data.get("bio")),
            bool(profile_data.get("profile_image_url")),
            bool(profile_data.get("public_post_links")),
        ]
    )
