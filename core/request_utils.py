import time

import requests


REQUEST_CACHE = {}
LAST_REQUEST_AT = 0.0
MIN_REQUEST_INTERVAL = 0.25


def rate_limited_get(url, *, params=None, timeout=8, headers=None, allow_redirects=True):
    global LAST_REQUEST_AT

    cache_key = (
        url,
        tuple(sorted((params or {}).items())),
        tuple(sorted((headers or {}).items())),
        allow_redirects,
    )
    if cache_key in REQUEST_CACHE:
        return REQUEST_CACHE[cache_key]

    elapsed = time.time() - LAST_REQUEST_AT
    if elapsed < MIN_REQUEST_INTERVAL:
        time.sleep(MIN_REQUEST_INTERVAL - elapsed)

    response = requests.get(
        url,
        params=params,
        timeout=timeout,
        headers=headers,
        allow_redirects=allow_redirects,
    )
    LAST_REQUEST_AT = time.time()
    REQUEST_CACHE[cache_key] = response
    return response
