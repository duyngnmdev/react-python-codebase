"""URL validation utilities to prevent SSRF attacks"""

import ipaddress
import re
from urllib.parse import urlparse


class SSRFBlockedError(ValueError):
    """Raised when a URL is blocked for SSRF protection"""

    pass


def is_private_ip(ip_str: str) -> bool:
    """
    Check if an IP address is in a private range.
    Handles standard dotted notation, decimal format, and IPv6 formats.
    Args:
        ip_str: IP address as string
    Returns:
        True if IP is private, False otherwise
    """
    try:
        ip = ipaddress.ip_address(ip_str)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        # Try to parse as decimal IP notation (e.g., 2130706433 for 127.0.0.1)
        try:
            decimal_ip = int(ip_str)
            if 0 <= decimal_ip <= 4294967295:  # Valid 32-bit unsigned integer
                ip = ipaddress.ip_address(decimal_ip)
                return ip.is_private or ip.is_loopback or ip.is_link_local
        except (ValueError, OverflowError):
            pass

        # Try to handle IPv4-mapped IPv6 addresses explicitly
        # (e.g., ::ffff:127.0.0.1 or [::ffff:127.0.0.1])
        try:
            # Strip brackets if present
            clean_ip = ip_str.strip("[]")
            ip = ipaddress.ip_address(clean_ip)

            # Check if it's an IPv4-mapped IPv6 address
            if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
                mapped_ipv4 = ip.ipv4_mapped
                return (
                    mapped_ipv4.is_private or mapped_ipv4.is_loopback or mapped_ipv4.is_link_local
                )

            return ip.is_private or ip.is_loopback or ip.is_link_local
        except ValueError:
            pass

        return False


def validate_url(url: str) -> str:
    """
    Validate URL to prevent SSRF attacks.
    Blocks:
    - Private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
    - Localhost (127.0.0.1, ::1, localhost)
    - Link-local addresses (169.254.0.0/16)
    - Cloud metadata endpoints (169.254.169.254)
    - Loopback addresses
    Args:
        url: URL to validate
    Returns:
        The same URL if valid
    Raises:
        SSRFBlockedError: If URL is blocked for SSRF protection
    """
    try:
        parsed = urlparse(url)
    except Exception as e:
        raise SSRFBlockedError(f"Invalid URL format: {url}") from e

    # Extract hostname
    hostname = parsed.hostname
    if not hostname:
        raise SSRFBlockedError("URL must contain a hostname")

    # Block localhost variations
    localhost_patterns = [
        "localhost",
        "127.0.0.1",
        "::1",
        "0.0.0.0",
        "[::1]",
    ]

    if hostname.lower() in localhost_patterns:
        raise SSRFBlockedError(f"Localhost access is blocked: {hostname}")

    # Block cloud metadata endpoints
    metadata_endpoints = [
        "169.254.169.254",
        "metadata.google.internal",
        "169.254.169.254/latest/meta-data/",
        "instance-data.ec2.internal",
        "169.254.169.255",
    ]

    if hostname in metadata_endpoints or any(hostname.startswith(ep) for ep in metadata_endpoints):
        raise SSRFBlockedError(f"Cloud metadata endpoint blocked: {hostname}")

    # Check for private IP ranges
    if is_private_ip(hostname):
        raise SSRFBlockedError(f"Private IP address blocked: {hostname}")

    # Block internal hostnames
    internal_patterns = [
        r"^localhost.*",
        r"^127\..*",
        r"^192\.168\..*",
        r"^10\..*",
        r"^172\.(1[6-9]|2[0-9]|3[01])\..*",
        r".*\.internal$",
        r".*\.local$",
    ]

    for pattern in internal_patterns:
        if re.match(pattern, hostname, re.IGNORECASE):
            raise SSRFBlockedError(f"Internal hostname blocked: {hostname}")

    # Validate URL scheme
    scheme = parsed.scheme.lower()
    allowed_schemes = ["http", "https"]
    if scheme not in allowed_schemes:
        raise SSRFBlockedError(f"Unsupported URL scheme: {scheme}")

    return url
