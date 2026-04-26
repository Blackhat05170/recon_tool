import asyncio
import socket

from plugins.base import BasePlugin

from core.ip_lookup import get_ip_geolocation
from core.port_scanner import scan_ports
from core.result_utils import build_result


COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 3306, 3389]


class IPPlugin(BasePlugin):
    name = "ip_enrichment"

    async def run(self, ip_address, context=None):
        ip_data = await asyncio.to_thread(get_ip_geolocation, ip_address)
        open_ports = await asyncio.to_thread(scan_ports, ip_address, COMMON_PORTS)

        try:
            reverse_hostname = await asyncio.to_thread(lambda: socket.gethostbyaddr(ip_address)[0])
        except OSError:
            reverse_hostname = None

        results = []
        enrichment = {"ip": ip_address}
        links = []

        if ip_data:
            results.append(
                build_result(
                    source="ipwhois",
                    url=f"https://ipwho.is/{ip_address}",
                    evidence=ip_data,
                    confidence_score=85,
                    explanation="IP geolocation and ASN details were retrieved from a public IP intelligence source.",
                    limitations=["Geolocation is approximate and can differ from physical operator location."],
                    linked_entities=[ip_address],
                )
            )
            enrichment["ip_intelligence"] = ip_data

        if reverse_hostname:
            results.append(
                build_result(
                    source="reverse_dns",
                    url="",
                    evidence={"hostname": reverse_hostname},
                    confidence_score=90,
                    explanation="Reverse DNS returned a public hostname for this IP.",
                    limitations=["Reverse DNS may be missing, stale, or generic."],
                    linked_entities=[ip_address, reverse_hostname],
                )
            )
            enrichment["reverse_dns"] = reverse_hostname
            links.append((reverse_hostname, "shared DNS record"))

        if open_ports:
            results.append(
                build_result(
                    source="port_scanner",
                    url="",
                    evidence={"open_ports": open_ports},
                    confidence_score=95,
                    explanation="Direct TCP connections succeeded on the listed public ports.",
                    limitations=["Only a small common-port set was checked."],
                    linked_entities=[ip_address],
                )
            )
            enrichment["open_ports"] = open_ports

        return {
            "results": results,
            "enrichment": enrichment,
            "links": links,
        }
