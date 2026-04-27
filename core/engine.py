import asyncio
import json

from plugins.dns import DNSPlugin
from plugins.domain import DomainPlugin
from plugins.ip import IPPlugin
from plugins.manager import PluginManager
from plugins.phone import PhonePlugin
from plugins.url import URLPlugin
from plugins.username import UsernamePlugin

try:
    from .avatar_similarity import compare_public_image_set
    from .input_detector import detect_target_type
    from .planner import build_recon_plan
    from .result_utils import build_report, to_dot_graph
except ImportError:
    from avatar_similarity import compare_public_image_set
    from input_detector import detect_target_type
    from planner import build_recon_plan
    from result_utils import build_report, to_dot_graph


def build_plugin_manager():
    manager = PluginManager()
    manager.register(DNSPlugin())
    manager.register(DomainPlugin())
    manager.register(IPPlugin())
    manager.register(URLPlugin())
    manager.register(UsernamePlugin())
    manager.register(PhonePlugin())
    return manager


def merge_graph(entity, graphs, links):
    nodes = [entity]
    edges = []

    for graph in graphs:
        for node in graph.get("nodes", []):
            if node not in nodes:
                nodes.append(node)
        for edge in graph.get("edges", []):
            edges.append(edge)

    for target, relationship in links:
        if target not in nodes:
            nodes.append(target)
        edges.append({"from": entity, "to": target, "relationship": relationship})

    deduped_edges = []
    seen = set()
    for edge in edges:
        key = (edge["from"], edge["to"], edge["relationship"])
        if key in seen:
            continue
        seen.add(key)
        deduped_edges.append(edge)

    graph = {"nodes": nodes, "edges": deduped_edges}
    graph["dot"] = to_dot_graph(graph)
    return graph


def merge_media(existing_media, incoming_media):
    merged = {
        "profile_images": list(existing_media.get("profile_images", [])),
        "public_profiles": list(existing_media.get("public_profiles", [])),
        "media_previews": list(existing_media.get("media_previews", [])),
        "avatar_comparisons": list(existing_media.get("avatar_comparisons", [])),
    }
    seen = {
        "profile_images": {json.dumps(item, sort_keys=True) for item in merged["profile_images"]},
        "public_profiles": {json.dumps(item, sort_keys=True) for item in merged["public_profiles"]},
        "media_previews": {json.dumps(item, sort_keys=True) for item in merged["media_previews"]},
        "avatar_comparisons": {json.dumps(item, sort_keys=True) for item in merged["avatar_comparisons"]},
    }

    for key in ("profile_images", "public_profiles", "media_previews", "avatar_comparisons"):
        for item in incoming_media.get(key, []):
            marker = json.dumps(item, sort_keys=True)
            if marker in seen[key]:
                continue
            seen[key].add(marker)
            merged[key].append(item)

    return merged


def build_fingerprints(entity, entity_type, results, enrichment):
    fingerprints = []

    if entity_type == "username":
        return enrichment.get("fingerprints", [])

    public_links = [result["url"] for result in results if result.get("url")]

    fingerprints.append(
        {
            "username": entity if entity_type == "username" else None,
            "domain_or_ip": entity if entity_type in ("domain", "ip") else enrichment.get("resolved_ip") or enrichment.get("hostname"),
            "public_bio": None,
            "public_links": public_links,
            "platform_source": entity_type,
            "timestamps": [],
        }
    )
    return fingerprints


async def run_recon_async(target, autonomous=False):
    manager = build_plugin_manager()
    target_type = detect_target_type(target)
    results = []
    enrichment = {}
    graphs = []
    links = []
    media = {
        "profile_images": [],
        "public_profiles": [],
        "media_previews": [],
        "avatar_comparisons": [],
    }
    limitations = [
        "Only public passive sources are used.",
        "The framework does not access private accounts or perform intrusive actions.",
    ]
    execution_logs = []
    plan = build_recon_plan(target, autonomous=autonomous)

    def log_step(message):
        execution_logs.append(message)

    def resolve_step_target(raw_target):
        if raw_target == "{resolved_ip}":
            return enrichment.get("resolved_ip") or enrichment.get("ip")
        return raw_target

    plugin_modules = {
        "domain_passive": "domain_passive",
        "dns_lookup": "dns_lookup",
        "ip_enrichment": "ip_enrichment",
        "url_enrichment": "url_enrichment",
        "username_lookup": "username_lookup",
        "phone_metadata": "phone_metadata",
    }

    for step in plan["steps"]:
        module_name = step["module"]
        if module_name not in plugin_modules:
            log_step(f"Skipped non-execution step: {module_name}")
            continue

        step_target = resolve_step_target(step["target"])
        if not step_target:
            log_step(f"Skipped {module_name}: no target available after prior enrichment")
            continue

        mode_label = "autonomous" if autonomous else "manual"
        log_step(f"Running {module_name} on {step_target} [{mode_label}]")
        payload = await manager.run(plugin_modules[module_name], step_target)
        results.extend(payload.get("results", []))
        enrichment.update(payload.get("enrichment", {}))
        media = merge_media(media, payload.get("media", {}))
        links.extend(payload.get("links", []))
        if payload.get("graph"):
            graphs.append(payload["graph"])
        if payload.get("resolved_ip"):
            enrichment["resolved_ip"] = payload["resolved_ip"]

    if target_type == "domain":
        summary = "Passive domain enrichment using public DNS, WHOIS, HTTP, certificate transparency, and IP intelligence."
    elif target_type == "url":
        summary = "Public URL analysis with hostname extraction, public headers, and linked IP enrichment."
    elif target_type == "ip":
        summary = "Public IP enrichment with ASN, ISP, reverse DNS, geolocation, and common-port visibility."
    elif target_type == "username":
        summary = "Public username expansion, profile discovery, and graph correlation across supported platforms."
        limitations.append("No identity claim is made across platforms without stronger public proof.")
    elif target_type == "phone":
        summary = "Basic phone metadata parsing using public numbering patterns only."
        limitations.append("No identity correlation, carrier lookup, or social-account linking is performed.")
    else:
        summary = "Unsupported target type."
        limitations.append("The input could not be classified into a supported public OSINT workflow.")

    graph = merge_graph(target, graphs, links)
    enrichment["fingerprints"] = build_fingerprints(target, target_type, results, enrichment)
    if target_type == "username" and len(media["profile_images"]) >= 2:
        media["avatar_comparisons"] = compare_public_image_set(media["profile_images"])
    enrichment["execution"] = {
        "mode": "autonomous" if autonomous else "manual",
        "plan": plan,
        "logs": execution_logs,
    }
    return build_report(
        entity=target,
        entity_type=target_type,
        results=results,
        graph=graph,
        enrichment=enrichment,
        media=media,
        summary=summary,
        limitations=limitations,
    )


def run_recon(target, autonomous=False):
    return asyncio.run(run_recon_async(target, autonomous=autonomous))
