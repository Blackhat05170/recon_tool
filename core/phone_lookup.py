import re


COUNTRY_CODES = {
    "1": "United States / Canada",
    "20": "Egypt",
    "27": "South Africa",
    "30": "Greece",
    "31": "Netherlands",
    "32": "Belgium",
    "33": "France",
    "34": "Spain",
    "39": "Italy",
    "44": "United Kingdom",
    "49": "Germany",
    "52": "Mexico",
    "55": "Brazil",
    "61": "Australia",
    "62": "Indonesia",
    "63": "Philippines",
    "64": "New Zealand",
    "65": "Singapore",
    "66": "Thailand",
    "81": "Japan",
    "82": "South Korea",
    "86": "China",
    "90": "Turkey",
    "91": "India",
    "92": "Pakistan",
    "93": "Afghanistan",
    "94": "Sri Lanka",
    "95": "Myanmar",
    "98": "Iran",
    "212": "Morocco",
    "213": "Algeria",
    "216": "Tunisia",
    "218": "Libya",
    "220": "Gambia",
    "221": "Senegal",
    "222": "Mauritania",
    "223": "Mali",
    "224": "Guinea",
    "225": "Ivory Coast",
    "226": "Burkina Faso",
    "227": "Niger",
    "228": "Togo",
    "229": "Benin",
    "230": "Mauritius",
    "231": "Liberia",
    "232": "Sierra Leone",
    "233": "Ghana",
    "234": "Nigeria",
    "249": "Sudan",
    "250": "Rwanda",
    "251": "Ethiopia",
    "252": "Somalia",
    "254": "Kenya",
    "255": "Tanzania",
    "256": "Uganda",
    "260": "Zambia",
    "263": "Zimbabwe",
    "264": "Namibia",
    "966": "Saudi Arabia",
    "971": "United Arab Emirates",
    "972": "Israel",
    "973": "Bahrain",
    "974": "Qatar",
    "975": "Bhutan",
    "976": "Mongolia",
    "977": "Nepal",
}


def normalize_phone_number(phone_number):
    cleaned_number = phone_number.strip()
    cleaned_number = re.sub(r"[^\d+]", "", cleaned_number)

    if cleaned_number.startswith("00"):
        cleaned_number = "+" + cleaned_number[2:]

    if cleaned_number.startswith("+"):
        return cleaned_number

    digits_only = re.sub(r"\D", "", cleaned_number)
    return "+" + digits_only


def detect_country_from_phone(phone_number):
    digits_only = re.sub(r"\D", "", phone_number)

    for prefix_length in (3, 2, 1):
        prefix = digits_only[:prefix_length]
        country_name = COUNTRY_CODES.get(prefix)

        if country_name:
            return prefix, country_name

    return None, "Unknown"


def classify_line_type(phone_number):
    digits_only = re.sub(r"\D", "", phone_number)

    if len(digits_only) < 8:
        return "Unknown"

    if len(digits_only) >= 10:
        return "Possible mobile or standard line"

    return "Possible short or special service number"


def analyze_phone_number(phone_number):
    normalized_number = normalize_phone_number(phone_number)
    country_code, country_name = detect_country_from_phone(normalized_number)
    digits_only = re.sub(r"\D", "", normalized_number)

    return {
        "input": phone_number,
        "normalized": normalized_number,
        "country_code": country_code or "Unknown",
        "country": country_name,
        "line_type": classify_line_type(normalized_number),
        "digit_count": len(digits_only),
    }
