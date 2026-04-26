import asyncio

from plugins.base import BasePlugin

from core.headers import fetch_http_headers
from core.ip_resolver import resolve_domain_to_ip
from core.result_utils import build_result
from core.subdomain_lookup import find_subdomains
from core.whois_lookup import lookup_whois


class DomainPlugin(BasePlugin):
    name = "domain_passive"

    async def run(self, domain, context=None):
        ip_address = await asyncio.to_thread(resolve_domain_to_ip, domain)
        headers = await asyncio.to_thread(fetch_http_headers, domain)
        whois_data = await asyncio.to_thread(lookup_whois, domain)
        subdomains = await asyncio.to_thread(find_subdomains, domain)

        results = []
        enrichment = {}
        links = []

        if ip_address:
            results.append(
                build_result(
                    source="dns_resolution",
                    url="",
                    evidence={"ip_address": ip_address},
                    confidence_score=95,
                    explanation="The domain resolved directly to this IP address.",
                    limitations=["DNS results can change over time."],
                    linked_entities=[domain, ip_address],
                )
            )
            enrichment["resolved_ip"] = ip_address
            links.append((ip_address, "resolved to"))

        if headers:
            results.append(
                build_result(
                    source="http_request",
                    url=domain,
                    evidence=headers,
                    confidence_score=95,
                    explanation="Headers were retrieved directly from a public HTTP response.",
                    limitations=["Only the reachable public HTTP response was analyzed."],
                    linked_entities=[domain],
                )
            )

        if whois_data:
            evidence = {key: value for key, value in whois_data.items() if key != "raw"}
            results.append(
                build_result(
                    source="whois",
                    url="",
                    evidence=evidence,
                    confidence_score=90,
                    explanation="WHOIS data was retrieved from the public registry path for this domain.",
                    limitations=["WHOIS availability depends on public registry output."],
                    linked_entities=[domain],
                )
            )
            enrichment["whois"] = evidence

        if subdomains:
            results.append(
                build_result(
                    source="certificate_transparency",
                    url="https://crt.sh/",
                    evidence={"subdomains": subdomains[:30], "count": len(subdomains)},
                    confidence_score=85,
                    explanation="These subdomains were observed in public certificate transparency data.",
                    limitations=["Only passive CT-derived names were included."],
                    linked_entities=[domain],
                )
            )
            enrichment["subdomain_count"] = len(subdomains)
            for subdomain in subdomains[:10]:
                links.append((subdomain, "shared mention"))

        return {
            "results": results,
            "enrichment": enrichment,
            "links": links,
            "resolved_ip": ip_address,
        }
