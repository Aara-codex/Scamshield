
import re
import ipaddress
from urllib.parse import urlsplit
import tldextract

FEATURE_NAMES = [
    "url_length",
    "dot_count",
    "hyphen_count",
    "has_at",
    "has_https",
    "has_ip",
    "suspicious_words",
    "subdomain_count"
]
EXTRACT_DOMAIN = tldextract.TLDExtract(suffix_list_urls=())

SUSPICIOUS_WORDS = {
    "login",
    "verify",
    "update",
    "secure",
    "banking",
    "account",
    "password",
    "signin",
    "confirm",
    "wallet"
}


def get_parsed_url(url):
    """Safely parse a URL without visiting it."""

    if not isinstance(url, str):
        return None, ""

    cleaned = url.strip()

    if not cleaned:
        return None, ""

    try:
        candidate = cleaned

        if "://" not in candidate and not candidate.startswith("//"):
            candidate = "//" + candidate

        parsed = urlsplit(candidate)
        return parsed, cleaned

    except (ValueError, TypeError):
        return None, cleaned


def get_hostname(url):
    """Return a normalized hostname."""

    parsed, _ = get_parsed_url(url)

    if parsed is None:
        return ""

    try:
        return (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def extract_features(url):
    """Extract exactly eight URL-only features."""

    parsed, cleaned = get_parsed_url(url)

    lower_url = cleaned.lower()

    hostname = ""
    scheme = ""
    has_at = 0

    if parsed is not None:
        try:
            hostname = (parsed.hostname or "").lower().rstrip(".")
            scheme = parsed.scheme.lower()
            has_at = int("@" in parsed.netloc)
        except ValueError:
            pass

    # 1. URL length
    url_length = len(cleaned)

    # 2. Number of dots
    dot_count = cleaned.count(".")

    # 3. Number of hyphens
    hyphen_count = cleaned.count("-")

    # 4. Presence of @ in the URL authority
    if parsed is None:
        has_at = int("@" in cleaned)

    # 5. HTTPS usage
    has_https = int(
        scheme == "https" and bool(hostname)
    )

    # 6. Valid IPv4 or IPv6 detection
    has_ip = 0

    if hostname:
        try:
            ipaddress.ip_address(hostname)
            has_ip = 1
        except ValueError:
            has_ip = 0

    # 7. Suspicious words as complete tokens
    tokens = set(re.findall(r"[a-z0-9]+", lower_url))

    suspicious_words = len(
        tokens.intersection(SUSPICIOUS_WORDS)
    )

    # 8. Subdomain count
    subdomain_count = 0

    if hostname and not has_ip:
        try:
            extracted = EXTRACT_DOMAIN(hostname)

            if extracted.domain and extracted.suffix:
                subdomain_count = len(
                    [
                        part
                        for part in extracted.subdomain.split(".")
                        if part
                    ]
                )
        except Exception:
            subdomain_count = 0

    features = {
        "url_length": url_length,
        "dot_count": dot_count,
        "hyphen_count": hyphen_count,
        "has_at": has_at,
        "has_https": has_https,
        "has_ip": has_ip,
        "suspicious_words": suspicious_words,
        "subdomain_count": subdomain_count
    }

    return {
        name: features[name]
        for name in FEATURE_NAMES
    }
