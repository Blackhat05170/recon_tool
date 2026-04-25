import re


def detect_target_type(target):
    cleaned_target = target.strip()

    if not cleaned_target:
        return "unknown"

    if cleaned_target.startswith(("http://", "https://")):
        return "url"

    ip_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
    if re.match(ip_pattern, cleaned_target):
        return "ip"

    phone_pattern = r"^\+?[\d\s\-\(\)]{7,20}$"
    if re.match(phone_pattern, cleaned_target):
        return "phone"

    username_pattern = r"^[A-Za-z0-9._]{3,30}$"
    common_domain_endings = (
        ".com",
        ".net",
        ".org",
        ".io",
        ".co",
        ".ai",
        ".app",
        ".dev",
        ".info",
        ".me",
        ".gov",
        ".edu",
    )

    if re.match(username_pattern, cleaned_target) and not cleaned_target.lower().endswith(common_domain_endings):
        return "username"

    if "." in cleaned_target and " " not in cleaned_target:
        return "domain"

    return "unknown"
