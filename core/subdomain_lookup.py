import json

import requests

try:
    from .request_utils import rate_limited_get
except ImportError:
    from request_utils import rate_limited_get


def find_subdomains(domain):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ReconTool/1.0)"
    }

    try:
        response = rate_limited_get(f"https://crt.sh/?q=%.{domain}&output=json", timeout=10, headers=request_headers)

        if response.status_code != 200:
            return []

        try:
            entries = response.json()
        except ValueError:
            entries = json.loads(response.text)

        subdomains = set()

        for entry in entries:
            name_value = entry.get("name_value", "")

            for item in name_value.splitlines():
                cleaned_item = item.strip().lower()

                if cleaned_item.endswith(f".{domain.lower()}"):
                    subdomains.add(cleaned_item)

        return sorted(subdomains)
    except (requests.RequestException, ValueError, TypeError):
        return []
