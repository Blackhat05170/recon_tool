import requests

try:
    from .request_utils import rate_limited_get
except ImportError:
    from request_utils import rate_limited_get


def get_ip_geolocation(ip_address):
    request_headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ReconTool/1.0)"
    }

    try:
        response = rate_limited_get(f"https://ipwho.is/{ip_address}", timeout=8, headers=request_headers)
        data = response.json()

        if not data.get("success", False):
            return None

        connection = data.get("connection", {})

        return {
            "ip": data.get("ip"),
            "type": data.get("type"),
            "country": data.get("country"),
            "region": data.get("region"),
            "city": data.get("city"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "asn": connection.get("asn"),
            "org": connection.get("org"),
            "isp": connection.get("isp"),
            "domain": connection.get("domain"),
        }
    except (requests.RequestException, ValueError):
        return None
