import json


def clamp_confidence(score):
    return max(0, min(100, int(score)))


def confidence_level(score):
    if score <= 30:
        return "LOW"
    if score <= 70:
        return "MEDIUM"
    return "HIGH"


def normalize_evidence(evidence):
    if evidence is None:
        return []

    if isinstance(evidence, list):
        return evidence

    if isinstance(evidence, dict):
        normalized = []
        for key, value in evidence.items():
            normalized.append(f"{key}: {value}")
        return normalized

    return [str(evidence)]


def normalize_media(media):
    base_media = {
        "profile_images": [],
        "public_profiles": [],
        "media_previews": [],
        "avatar_comparisons": [],
    }
    if not media:
        return base_media

    for key in base_media:
        if isinstance(media.get(key), list):
            seen = set()
            for item in media[key]:
                marker = json.dumps(item, sort_keys=True)
                if marker in seen:
                    continue
                seen.add(marker)
                base_media[key].append(item)
    return base_media


def build_cards(results):
    cards = []
    for result in results:
        profile = result.get("profile", {})
        media = result.get("media", {})
        profile_image = media.get("profile_image") or {}
        cards.append(
            {
                "username": profile.get("username", ""),
                "platform": result.get("source", ""),
                "profile_url": result.get("url", ""),
                "confidence_score": result.get("confidence_score", 0),
                "confidence_level": result.get("confidence_level", "LOW"),
                "image_url": profile_image.get("url", ""),
                "bio": profile.get("bio", ""),
                "display_name": profile.get("display_name", ""),
                "media_preview": {
                    "image_url": profile_image.get("url", ""),
                    "platform": profile_image.get("platform", ""),
                    "status": "public" if profile_image.get("url") else "unavailable",
                },
            }
        )
    return cards


def build_result(
    source,
    url,
    evidence,
    confidence_score,
    explanation,
    limitations=None,
    linked_entities=None,
    profile=None,
    media=None,
):
    score = clamp_confidence(confidence_score)
    return {
        "source": source,
        "url": url or "",
        "evidence": normalize_evidence(evidence),
        "confidence_score": score,
        "confidence_level": confidence_level(score),
        "explanation": explanation,
        "limitations": limitations or [],
        "linked_entities": linked_entities or [],
        "profile": profile or {},
        "media": media or {},
    }


def build_report(entity, entity_type, results, summary, graph=None, enrichment=None, limitations=None, media=None):
    filtered_results = []
    seen = set()

    for result in results:
        if result["confidence_score"] < 30:
            continue

        key = (
            result.get("source", ""),
            result.get("url", ""),
            tuple(result.get("evidence", [])),
        )
        if key in seen:
            continue
        seen.add(key)
        filtered_results.append(result)

    high_confidence_findings = [result for result in filtered_results if result["confidence_level"] == "HIGH"]
    medium_confidence_findings = [result for result in filtered_results if result["confidence_level"] == "MEDIUM"]
    normalized_media = normalize_media(media)

    return {
        "entity": entity,
        "type": entity_type,
        "results": filtered_results,
        "high_confidence_findings": high_confidence_findings,
        "medium_confidence_findings": medium_confidence_findings,
        "cards": build_cards(filtered_results),
        "graph": graph or {"nodes": [], "edges": [], "dot": ""},
        "enrichment": enrichment or {},
        "media": normalized_media,
        "avatar_comparisons": normalized_media["avatar_comparisons"],
        "summary": summary,
        "limitations": limitations or [],
    }


def to_dot_graph(graph):
    lines = ["digraph black_recon {"]

    for node in graph.get("nodes", []):
        lines.append(f'  "{node}";')

    for edge in graph.get("edges", []):
        label = edge.get("relationship", "")
        lines.append(f'  "{edge["from"]}" -> "{edge["to"]}" [label="{label}"];')

    lines.append("}")
    return "\n".join(lines)


def print_structured_report(report):
    print(f"[+] Entity: {report['entity']}")
    print(f"[+] Type: {report['type']}")
    print(f"[+] Summary: {report['summary']}")

    limitations = report.get("limitations", [])
    if limitations:
        print("[+] Limitations:")
        for item in limitations:
            print(f"- {item}")

    results = report.get("results", [])
    if not results:
        print("[-] No results found")
    else:
        for index, result in enumerate(results, start=1):
            print(f"\n[{index}] Source: {result['source']}")
            if result["url"]:
                print(f"URL: {result['url']}")
            print(f"Confidence: {result['confidence_score']}% ({result['confidence_level']})")
            print(f"Explanation: {result['explanation']}")
            profile = result.get("profile", {})
            if profile.get("display_name"):
                print(f"Display Name: {profile['display_name']}")
            if profile.get("bio"):
                print(f"Bio: {profile['bio']}")
            result_media = result.get("media", {})
            profile_image = result_media.get("profile_image")
            if profile_image and profile_image.get("url"):
                print(f"Profile Image: {profile_image['url']}")
            public_post_links = result_media.get("public_post_links", [])
            if public_post_links:
                print("Public Post Links:")
                for item in public_post_links:
                    print(f"- {item}")
            print("Evidence:")
            for evidence_line in result["evidence"]:
                print(f"- {evidence_line}")
            for limitation in result.get("limitations", []):
                print(f"Limitation: {limitation}")

    enrichment = report.get("enrichment", {})
    if enrichment:
        print("\n[+] Enrichment:")
        for key, value in enrichment.items():
            print(f"- {key}: {value}")

    graph = report.get("graph", {})
    edges = graph.get("edges", [])
    if edges:
        print("\n[+] Graph Relationships:")
        for edge in edges:
            print(f"- {edge['from']} -> {edge['to']} ({edge['relationship']})")

    media = report.get("media", {})
    profile_images = media.get("profile_images", [])
    public_profiles = media.get("public_profiles", [])
    if profile_images or public_profiles:
        print("\n[+] Media:")
        if profile_images:
            print("Profile Images:")
            for image in profile_images:
                print(f"- {image['platform']}: {image['url']}")
        if public_profiles:
            print("Public Profiles:")
            for profile in public_profiles:
                print(f"- {profile['platform']}: {profile['profile_url']}")

    avatar_comparisons = report.get("avatar_comparisons", [])
    if avatar_comparisons:
        print("\n[+] Avatar Similarity:")
        for item in avatar_comparisons:
            print(
                f"- {item['platform_a']} vs {item['platform_b']}: "
                f"{item['similarity_score']}% ({item['note']})"
            )


def print_json_report(report):
    print(json.dumps(report, indent=2))
