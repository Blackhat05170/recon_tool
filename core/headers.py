import requests

try:
    from .request_utils import rate_limited_get
except ImportError:
    from request_utils import rate_limited_get


def fetch_http_headers(target):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ReconTool/1.0)"
    }

    candidate_urls = []

    if target.startswith(("https://", "http://")):
        candidate_urls.append(target)
    else:
        candidate_urls.extend([f"https://{target}", f"http://{target}"])

    for url in candidate_urls:
        try:
            response = rate_limited_get(url, timeout=5, headers=request_headers)
            headers = {}

            for key, value in response.headers.items():
                headers[key] = value

            return headers
        except requests.RequestException:
            continue

    return None
