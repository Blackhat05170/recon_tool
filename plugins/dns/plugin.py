import asyncio

from plugins.base import BasePlugin

from core.dns_lookup import lookup_dns_records
from core.result_utils import build_result


class DNSPlugin(BasePlugin):
    name = "dns_lookup"

    async def run(self, domain, context=None):
        dns_records = await asyncio.to_thread(lookup_dns_records, domain)
        results = []
        enrichment = {}
        links = []

        if dns_records:
            results.append(
                build_result(
                    source="public_dns",
                    url="https://dns.google/",
                    evidence=dns_records,
                    confidence_score=90,
                    explanation="DNS records were resolved from a public DNS-over-HTTPS endpoint.",
                    limitations=["Results reflect public DNS answers at query time."],
                    linked_entities=[domain],
                )
            )
            enrichment["dns_records"] = dns_records
            for record_type, values in dns_records.items():
                for value in values[:3]:
                    links.append((f"{record_type}:{value}", "shared DNS record"))

        return {
            "results": results,
            "enrichment": enrichment,
            "links": links,
        }
