import socket


def query_whois_server(server, query):
    response_chunks = []

    with socket.create_connection((server, 43), timeout=8) as connection:
        connection.sendall((query + "\r\n").encode("utf-8"))

        while True:
            data = connection.recv(4096)
            if not data:
                break
            response_chunks.append(data.decode("utf-8", errors="ignore"))

    return "".join(response_chunks)


def extract_referral_server(whois_text):
    for line in whois_text.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        normalized_key = key.strip().lower()

        if normalized_key in ("refer", "whois server", "referralserver"):
            return value.strip().replace("whois://", "")

    return None


def parse_whois_text(whois_text):
    interesting_fields = {
        "domain name": "domain_name",
        "registrar": "registrar",
        "creation date": "creation_date",
        "updated date": "updated_date",
        "registry expiry date": "expiry_date",
        "expiration date": "expiry_date",
        "name server": "name_servers",
        "registrant country": "registrant_country",
        "org": "organization",
        "organisation": "organization",
    }

    parsed_data = {
        "raw": whois_text,
        "name_servers": [],
    }

    for line in whois_text.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        normalized_key = key.strip().lower()
        cleaned_value = value.strip()

        if not cleaned_value:
            continue

        mapped_key = interesting_fields.get(normalized_key)
        if not mapped_key:
            continue

        if mapped_key == "name_servers":
            parsed_data["name_servers"].append(cleaned_value)
        else:
            parsed_data[mapped_key] = cleaned_value

    if not parsed_data["name_servers"]:
        parsed_data.pop("name_servers")
    else:
        parsed_data["name_servers"] = sorted(set(parsed_data["name_servers"]))

    return parsed_data


def lookup_whois(domain):
    try:
        iana_response = query_whois_server("whois.iana.org", domain)
        referral_server = extract_referral_server(iana_response)

        if referral_server:
            final_response = query_whois_server(referral_server, domain)
        else:
            final_response = iana_response

        return parse_whois_text(final_response)
    except OSError:
        return None
