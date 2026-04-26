import re
from urllib.parse import urlparse

import requests

try:
    from .profile_media import extract_public_profile_data, is_substantive_profile_data
    from .request_utils import rate_limited_get
    from .result_utils import build_result
    from .username_expansion import generate_username_variants
except ImportError:
    from profile_media import extract_public_profile_data, is_substantive_profile_data
    from request_utils import rate_limited_get
    from result_utils import build_result
    from username_expansion import generate_username_variants


PLATFORMS = {
    "Facebook": "https://www.facebook.com/{username}",
    "GitHub": "https://github.com/{username}",
    "Instagram": "https://www.instagram.com/{username}/",
    "Reddit": "https://www.reddit.com/user/{username}/",
    "Telegram": "https://t.me/{username}",
    "TikTok": "https://www.tiktok.com/@{username}",
}

GENERIC_NOT_FOUND_MARKERS = [
    "not found",
    "page not found",
    "page isn't available",
    "page is not available",
    "doesn't exist",
    "does not exist",
    "couldn't find",
    "could not be found",
    "sorry, this page isn't available",
    "the specified profile could not be found",
]

PLATFORM_NOT_FOUND_MARKERS = {
    "Facebook": ["this content isn't available", "this page isn't available"],
    "Instagram": ["profile picture"],
    "Reddit": ["nobody on reddit goes by that name"],
    "Telegram": ["if you have telegram, you can contact"],
    "TikTok": ["couldn't find this account", "couldnt find this account"],
}


def extract_page_title(response_text):
    match = re.search(r"<title[^>]*>(.*?)</title>", response_text, re.IGNORECASE | re.DOTALL)
    if not match:
        return ""
    return re.sub(r"\s+", " ", match.group(1)).strip().lower()


def looks_like_missing_page(platform_name, response_text):
    normalized_text = response_text.lower()
    page_title = extract_page_title(response_text)

    for marker in GENERIC_NOT_FOUND_MARKERS:
        if marker in normalized_text or marker in page_title:
            return True

    for marker in PLATFORM_NOT_FOUND_MARKERS.get(platform_name, []):
        if marker in normalized_text or marker in page_title:
            return True

    return False


def final_url_matches_username(final_url, username):
    parsed_url = urlparse(final_url)
    final_path = parsed_url.path.lower()
    normalized_username = username.lower()

    expected_tokens = [
        f"/{normalized_username}",
        f"/{normalized_username}/",
        f"/@{normalized_username}",
        f"/@{normalized_username}/",
        f"/user/{normalized_username}",
        f"/user/{normalized_username}/",
    ]

    return any(token in final_path for token in expected_tokens)


def page_mentions_username(response_text, username):
    normalized_text = response_text.lower()
    normalized_username = username.lower()
    return normalized_username in normalized_text or f"@{normalized_username}" in normalized_text


def score_profile(platform_name, response, query_username, searched_username):
    evidence = []
    score = 0
    reasons = []

    if searched_username.lower() == query_username.lower():
        score += 35
        reasons.append("exact username match")
        evidence.append(f"exact username match: {searched_username}")
    else:
        score += 15
        reasons.append("variant username match")
        evidence.append(f"variant username match: {searched_username}")

    if response.status_code == 200:
        score += 15
        reasons.append("public page returned HTTP 200")
        evidence.append("public page returned HTTP 200")

    if final_url_matches_username(response.url, searched_username):
        score += 20
        reasons.append("final profile URL matches searched username")
        evidence.append(f"final URL matched searched username: {response.url}")

    if page_mentions_username(response.text, searched_username):
        score += 15
        reasons.append("page content mentions the username")
        evidence.append("page content mentioned the username")

    page_title = extract_page_title(response.text)
    if searched_username.lower() in page_title:
        score += 10
        reasons.append("page title mentions the username")
        evidence.append(f"page title mentioned username: {page_title}")

    if looks_like_missing_page(platform_name, response.text):
        score -= 30
        reasons.append("page content looks like a not-found page")
        evidence.append("conflicting public page markers were detected")

    return score, evidence, reasons


def lookup_username(username):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; BlackRecon/1.0)"
    }
    variants = generate_username_variants(username)
    seen_urls = set()
    results = []
    fingerprints = []
    media = {
        "profile_images": [],
        "public_profiles": [],
        "media_previews": [],
        "avatar_comparisons": [],
    }

    for variant in variants:
        for platform_name, profile_url in PLATFORMS.items():
            url = profile_url.format(username=variant)

            try:
                response = rate_limited_get(url, timeout=5, headers=request_headers, allow_redirects=True)
            except requests.RequestException:
                continue

            score, evidence, reasons = score_profile(platform_name, response, username, variant)
            if score < 30:
                continue

            if response.url in seen_urls:
                continue

            seen_urls.add(response.url)
            profile_data = extract_public_profile_data(
                platform_name,
                response.url,
                response.text,
                variant,
            )
            is_exact_match = variant.lower() == username.lower()
            if not is_exact_match and score < 80 and not is_substantive_profile_data(profile_data):
                continue

            if profile_data["display_name"]:
                evidence.append(f"public display name extracted: {profile_data['display_name']}")
            if profile_data["bio"]:
                evidence.append("public bio metadata extracted")
            if profile_data["profile_image_url"]:
                evidence.append("public profile image URL extracted")
            if profile_data["public_post_links"]:
                evidence.append(
                    f"public post links extracted: {len(profile_data['public_post_links'])}"
                )

            explanation = "Evidence found: " + ", ".join(reasons)
            if (
                profile_data["display_name"]
                or profile_data["bio"]
                or profile_data["profile_image_url"]
                or profile_data["public_post_links"]
            ):
                explanation += ". Public profile metadata was added as supporting evidence only."

            result = build_result(
                source=platform_name,
                url=response.url,
                evidence=evidence,
                confidence_score=score,
                explanation=explanation,
                limitations=[
                    "Only publicly visible profile pages were checked.",
                    "No private profile data, follower data, hidden media, or account ownership claims were used.",
                ],
                linked_entities=[username, variant],
                profile={
                    "platform": platform_name,
                    "username": variant,
                    "display_name": profile_data["display_name"],
                    "bio": profile_data["bio"],
                    "profile_url": response.url,
                },
                media={
                    "profile_image": {
                        "source": platform_name,
                        "url": profile_data["profile_image_url"],
                        "platform": platform_name,
                    }
                    if profile_data["profile_image_url"]
                    else None,
                    "public_post_links": profile_data["public_post_links"],
                },
            )
            results.append(result)

            public_profile = {
                "platform": platform_name,
                "username": variant,
                "profile_url": response.url,
                "display_name": profile_data["display_name"],
                "bio": profile_data["bio"],
                "public_post_links": profile_data["public_post_links"],
                "confidence_score": result["confidence_score"],
                "confidence_level": result["confidence_level"],
            }
            if is_exact_match:
                media["public_profiles"].append(public_profile)

                if profile_data["profile_image_url"]:
                    media["profile_images"].append(
                        {
                            "source": platform_name,
                            "url": profile_data["profile_image_url"],
                            "platform": platform_name,
                        }
                    )
                    media["media_previews"].append(
                        {
                            "image_url": profile_data["profile_image_url"],
                            "platform": platform_name,
                            "status": "public",
                        }
                    )

            fingerprints.append(
                {
                    "username": variant,
                    "display_name": profile_data["display_name"],
                    "bio": profile_data["bio"],
                    "public_links": [response.url] + profile_data["public_post_links"],
                    "platform_source": platform_name,
                    "timestamps": [],
                }
            )

    results.sort(key=lambda item: item["confidence_score"], reverse=True)
    graph = {
        "nodes": [username] + [result["url"] for result in results if result["url"]],
        "edges": [
            {
                "from": username,
                "to": result["url"],
                "relationship": "public username match",
                "evidence": result["evidence"][0] if result["evidence"] else "",
            }
            for result in results
        ],
    }
    return {
        "variants_checked": variants,
        "results": results,
        "graph": graph,
        "media": media,
        "fingerprints": fingerprints,
    }
