import argparse
import socket

try:
    from .ip_resolver import resolve_domain_to_ip
    from .headers import fetch_http_headers
    from .port_scanner import scan_ports
    from .input_detector import detect_target_type
    from .username_lookup import lookup_username
    from .ip_lookup import get_ip_geolocation
    from .subdomain_lookup import find_subdomains
    from .url_utils import extract_hostname
    from .whois_lookup import lookup_whois
    from .phone_lookup import analyze_phone_number
except ImportError:
    from ip_resolver import resolve_domain_to_ip
    from headers import fetch_http_headers
    from port_scanner import scan_ports
    from input_detector import detect_target_type
    from username_lookup import lookup_username
    from ip_lookup import get_ip_geolocation
    from subdomain_lookup import find_subdomains
    from url_utils import extract_hostname
    from whois_lookup import lookup_whois
    from phone_lookup import analyze_phone_number


COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 3306, 3389]


def print_open_ports(target_ip):
    open_ports = scan_ports(target_ip, COMMON_PORTS)

    print("\n[+] Open Ports:")
    if open_ports:
        for port in open_ports:
            print(f"Port {port} is open")
    else:
        print("No open ports found")


def print_headers(target):
    headers = fetch_http_headers(target)

    if headers:
        print("\n[+] HTTP Headers:")
        for key, value in headers.items():
            print(f"{key}: {value}")
    else:
        print("[-] Could not fetch HTTP headers")


def print_whois(domain):
    whois_data = lookup_whois(domain)

    print("\n[+] WHOIS:")
    if not whois_data:
        print("No WHOIS data found")
        return

    for field in (
        "domain_name",
        "registrar",
        "creation_date",
        "updated_date",
        "expiry_date",
        "registrant_country",
        "organization",
    ):
        value = whois_data.get(field)
        if value:
            label = field.replace("_", " ").title()
            print(f"{label}: {value}")

    name_servers = whois_data.get("name_servers")
    if name_servers:
        print("Name Servers:")
        for name_server in name_servers:
            print(name_server)


def print_subdomains(domain):
    subdomains = find_subdomains(domain)

    print("\n[+] Subdomains:")
    if subdomains:
        for subdomain in subdomains[:20]:
            print(subdomain)

        if len(subdomains) > 20:
            print(f"... and {len(subdomains) - 20} more")
    else:
        print("No subdomains found")


def print_ip_details(ip_address):
    ip_data = get_ip_geolocation(ip_address)

    print("\n[+] IP Intelligence:")
    if not ip_data:
        print("No IP geolocation or ASN data found")
        return

    for label, value in (
        ("IP", ip_data.get("ip")),
        ("Type", ip_data.get("type")),
        ("Country", ip_data.get("country")),
        ("Region", ip_data.get("region")),
        ("City", ip_data.get("city")),
        ("Latitude", ip_data.get("latitude")),
        ("Longitude", ip_data.get("longitude")),
        ("ASN", ip_data.get("asn")),
        ("Organization", ip_data.get("org")),
        ("ISP", ip_data.get("isp")),
        ("ASN Domain", ip_data.get("domain")),
    ):
        if value not in (None, ""):
            print(f"{label}: {value}")


def run_domain_recon(domain):
    ip = resolve_domain_to_ip(domain)

    if ip:
        print(f"[+] IP Address: {ip}")
    else:
        print("[-] Could not resolve domain")
        return

    print_headers(domain)
    print_whois(domain)
    print_subdomains(domain)
    print_ip_details(ip)
    print_open_ports(ip)


def run_url_recon(url):
    hostname = extract_hostname(url)

    if not hostname:
        print("[-] Could not extract hostname from URL")
        return

    print(f"[+] Hostname: {hostname}")
    print_headers(url)

    ip = resolve_domain_to_ip(hostname)
    if ip:
        print(f"\n[+] Resolved IP: {ip}")
        print_ip_details(ip)
    else:
        print("\n[-] Could not resolve hostname to IP")


def run_ip_recon(ip_address):
    print(f"[+] Target IP: {ip_address}")
    print_ip_details(ip_address)

    try:
        reverse_hostname = socket.gethostbyaddr(ip_address)[0]
        print(f"\n[+] Reverse DNS: {reverse_hostname}")
    except OSError:
        print("\n[-] Reverse DNS lookup failed")

    print_open_ports(ip_address)


def run_username_recon(username):
    profiles = lookup_username(username)

    print("\n[+] Public Profile Results:")
    if profiles:
        for platform, url in profiles.items():
            print(f"{platform}: {url}")
    else:
        print("No public profiles found")


def run_phone_recon(phone_number):
    phone_data = analyze_phone_number(phone_number)

    print("\n[+] Phone Number Analysis:")
    print(f"Original Input: {phone_data['input']}")
    print(f"Normalized: {phone_data['normalized']}")
    print(f"Country Code: {phone_data['country_code']}")
    print(f"Country: {phone_data['country']}")
    print(f"Line Type: {phone_data['line_type']}")
    print(f"Digit Count: {phone_data['digit_count']}")
    print("Note: This module only provides basic formatting and country-level hints.")


def run_target(target):
    target_type = detect_target_type(target)

    if target_type == "domain":
        run_domain_recon(target)
    elif target_type == "url":
        run_url_recon(target)
    elif target_type == "ip":
        run_ip_recon(target)
    elif target_type == "username":
        run_username_recon(target)
    elif target_type == "phone":
        run_phone_recon(target)
    else:
        print("[-] Unsupported target type")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Black Recon CLI for domain, URL, IP, username, and phone analysis."
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="Target to analyze: domain, URL, IP, username, or phone number",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.target:
        parser.print_help()
        return

    run_target(args.target.strip())


if __name__ == "__main__":
    main()
