try:
    from .input_detector import detect_target_type
except ImportError:
    from input_detector import detect_target_type


def build_recon_plan(target, autonomous=True):
    target_type = detect_target_type(target)
    steps = []

    if target_type == "domain":
        steps = [
            {"step": 1, "action": "Identify input as a domain", "module": "input_detector", "target": target, "reason": "The target shape matches a domain pattern."},
            {"step": 2, "action": "Collect passive domain records", "module": "domain_passive", "target": target, "reason": "WHOIS, headers, resolution, and passive subdomain signals are high-value first steps."},
            {"step": 3, "action": "Query public DNS records", "module": "dns_lookup", "target": target, "reason": "A, MX, NS, and TXT data add public infrastructure context."},
            {"step": 4, "action": "Enrich the resolved IP", "module": "ip_enrichment", "target": "{resolved_ip}", "reason": "ASN, reverse DNS, and common-port visibility help correlate the hosting footprint."},
        ]
    elif target_type == "url":
        steps = [
            {"step": 1, "action": "Identify input as a URL", "module": "input_detector", "target": target, "reason": "The target includes a URL scheme."},
            {"step": 2, "action": "Extract hostname and public headers", "module": "url_enrichment", "target": target, "reason": "The hostname and headers provide the fastest public signals from the URL."},
            {"step": 3, "action": "Enrich the linked IP if it resolves", "module": "ip_enrichment", "target": "{resolved_ip}", "reason": "IP intelligence adds passive infrastructure context."},
        ]
    elif target_type == "ip":
        steps = [
            {"step": 1, "action": "Identify input as an IP address", "module": "input_detector", "target": target, "reason": "The target matches an IPv4 pattern."},
            {"step": 2, "action": "Enrich public IP metadata", "module": "ip_enrichment", "target": target, "reason": "ASN, geolocation, reverse DNS, and common-port visibility are the highest-signal passive IP checks."},
        ]
    elif target_type == "username":
        steps = [
            {"step": 1, "action": "Identify input as a username", "module": "input_detector", "target": target, "reason": "The target matches a username pattern rather than a domain or IP."},
            {"step": 2, "action": "Generate safe username variants", "module": "username_expansion", "target": target, "reason": "Small public variations can surface additional visible profiles."},
            {"step": 3, "action": "Check public profile pages on supported platforms", "module": "username_lookup", "target": target, "reason": "Public profile pages provide the strongest allowed OSINT signal for usernames."},
            {"step": 4, "action": "Build a relationship graph from public matches", "module": "graph_engine", "target": target, "reason": "Graph structure makes the visible cross-platform signals easier to inspect."},
        ]
    elif target_type == "phone":
        steps = [
            {"step": 1, "action": "Identify input as phone metadata", "module": "input_detector", "target": target, "reason": "The target matches a phone-number shape."},
            {"step": 2, "action": "Normalize and classify the phone metadata", "module": "phone_metadata", "target": target, "reason": "Only safe public numbering hints are allowed for phone inputs."},
        ]
    else:
        steps = [
            {"step": 1, "action": "Reject unsupported input", "module": "input_detector", "target": target, "reason": "The target does not match a supported public OSINT workflow."},
        ]

    plan = {
        "mode": "autonomous" if autonomous else "manual",
        "target_type": target_type,
        "steps": steps,
        "task_plan": steps,
    }
    return plan
