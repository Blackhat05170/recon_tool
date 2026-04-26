import requests

try:
    from .request_utils import rate_limited_get
except ImportError:
    from request_utils import rate_limited_get


RECORD_TYPES = ("A", "AAAA", "MX", "NS", "TXT")


def query_dns_record(domain, record_type):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; BlackRecon/1.0)"
    }

    try:
        response = rate_limited_get(
            "https://dns.google/resolve",
            params={"name": domain, "type": record_type},
            timeout=8,
            headers=request_headers,
        )
        payload = response.json()
    except (requests.RequestException, ValueError):
        return []

    answers = payload.get("Answer", [])
    return [answer.get("data") for answer in answers if answer.get("data")]


def lookup_dns_records(domain):
    results = {}
    for record_type in RECORD_TYPES:
        values = query_dns_record(domain, record_type)
        if values:
            results[record_type] = values
    return results
