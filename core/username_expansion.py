def generate_username_variants(username):
    variants = []
    compact_username = username.replace(".", "").replace("_", "")
    base_variants = [
        username,
        username.lower(),
        username.replace(".", "_"),
        username.replace("_", "."),
        username.replace(".", ""),
        username.replace("_", ""),
        f"{compact_username}_",
        f"{compact_username}.",
    ]

    suffixes = ["01", "1", "123"]
    for variant in base_variants:
        if variant and variant not in variants:
            variants.append(variant)
        for suffix in suffixes:
            candidate = f"{variant}{suffix}"
            if variant and candidate not in variants:
                variants.append(candidate)

    if len(username) > 4:
        shortened = username[:-1]
        if shortened not in variants:
            variants.append(shortened)
        shortened_compact = compact_username[: max(3, len(compact_username) - 2)]
        if shortened_compact not in variants:
            variants.append(shortened_compact)

    reversed_username = username[::-1]
    if reversed_username not in variants:
        variants.append(reversed_username)

    return variants[:12]
