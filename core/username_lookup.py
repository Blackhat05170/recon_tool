import re
from urllib.parse import urlparse

import requests


PLATFORMS = {
    "Facebook": "https://www.facebook.com/{username}",
    "GitHub": "https://github.com/{username}",
    "GitLab": "https://gitlab.com/{username}",
    "Instagram": "https://www.instagram.com/{username}/",
    "Pinterest": "https://www.pinterest.com/{username}/",
    "Medium": "https://medium.com/@{username}",
    "Threads": "https://www.threads.net/@{username}",
    "Twitch": "https://www.twitch.tv/{username}",
    "X": "https://x.com/{username}",
    "TikTok": "https://www.tiktok.com/@{username}",
    "Reddit": "https://www.reddit.com/user/{username}/",
    "YouTube": "https://www.youtube.com/@{username}",
    "Telegram": "https://t.me/{username}",
    "Snapchat": "https://www.snapchat.com/add/{username}",
    "Tumblr": "https://{username}.tumblr.com",
    "Steam": "https://steamcommunity.com/id/{username}",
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
    "sorry, this page is not available",
    "the specified profile could not be found",
    "error was encountered while processing your request",
    "عذرًا، هذه الصفحة غير متوفرة",
    "الصفحة غير متوفرة",
    "الصفحة غير موجودة",
]

PLATFORM_NOT_FOUND_MARKERS = {
    "Facebook": ["content isn't available right now"],
    "GitLab": ["404 page not found", "the page could not be found"],
    "Instagram": ["profile picture", "عودة إلى instagram"],
    "Pinterest": ["sorry, couldn't find that page"],
    "Threads": ["sorry, this page isn't available"],
    "Twitch": ["unless you've got a time machine"],
    "TikTok": ["couldn't find this account", "couldnt find this account"],
    "Reddit": ["nobody on reddit goes by that name"],
    "Telegram": ["if you have telegram, you can contact"],
    "Tumblr": ["there's nothing here", "whatever you were looking for doesn't currently exist"],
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
        f"/id/{normalized_username}",
        f"/id/{normalized_username}/",
    ]

    if parsed_url.netloc.lower().startswith(f"{normalized_username}.tumblr.com"):
        return True

    return any(token in final_path for token in expected_tokens)


def page_mentions_username(response_text, username):
    normalized_text = response_text.lower()
    normalized_username = username.lower()

    if normalized_username in normalized_text:
        return True

    if f"@{normalized_username}" in normalized_text:
        return True

    return False


def is_valid_profile(platform_name, response, username):
    if response.status_code != 200:
        return False

    if looks_like_missing_page(platform_name, response.text):
        return False

    if not final_url_matches_username(response.url, username):
        return False

    if not page_mentions_username(response.text, username):
        return False

    return True


def lookup_username(username):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ReconTool/1.0)"
    }
    found_profiles = {}

    for platform_name, profile_url in PLATFORMS.items():
        url = profile_url.format(username=username)

        try:
            response = requests.get(
                url,
                timeout=5,
                headers=request_headers,
                allow_redirects=True,
            )

            if is_valid_profile(platform_name, response, username):
                found_profiles[platform_name] = response.url
        except requests.RequestException:
            continue

    return found_profiles
