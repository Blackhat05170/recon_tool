import asyncio

from plugins.base import BasePlugin

from core.headers import fetch_http_headers
from core.ip_resolver import resolve_domain_to_ip
from core.result_utils import build_result
from core.url_utils import extract_hostname


class URLPlugin(BasePlugin):
    name = "url_enrichment"

    async def run(self, url, context=None):
        hostname = await asyncio.to_thread(extract_hostname, url)
        headers = await asyncio.to_thread(fetch_http_headers, url)
        resolved_ip = await asyncio.to_thread(resolve_domain_to_ip, hostname) if hostname else None

        results = []
        enrichment = {}
        links = []

        if hostname:
            results.append(
                build_result(
                    source="url_parser",
                    url=url,
                    evidence={"hostname": hostname},
                    confidence_score=95,
                    explanation="The hostname was extracted directly from the provided URL.",
                    limitations=["Only the literal URL was parsed."],
                    linked_entities=[url, hostname],
                )
            )
            enrichment["hostname"] = hostname
            links.append((hostname, "shared mention"))

        if headers:
            results.append(
                build_result(
                    source="http_request",
                    url=url,
                    evidence=headers,
                    confidence_score=95,
                    explanation="Headers were retrieved directly from a public HTTP response.",
                    limitations=["Only the reachable public HTTP response was analyzed."],
                    linked_entities=[url],
                )
            )

        if resolved_ip:
            results.append(
                build_result(
                    source="dns_resolution",
                    url="",
                    evidence={"ip_address": resolved_ip},
                    confidence_score=95,
                    explanation="The URL hostname resolved directly to this IP address.",
                    limitations=["DNS results can change over time."],
                    linked_entities=[url, hostname, resolved_ip],
                )
            )
            enrichment["resolved_ip"] = resolved_ip
            links.append((resolved_ip, "resolved to"))

        return {
            "results": results,
            "enrichment": enrichment,
            "links": links,
            "resolved_ip": resolved_ip,
        }
