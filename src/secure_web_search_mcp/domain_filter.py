"""Domain filtering and validation."""

import re
from typing import Set, Optional
from urllib.parse import urlparse


class DomainFilter:
    """Validates domains against approved whitelist."""

    def __init__(self, approved_domains: Set[str]):
        """
        Initialize domain filter.

        Args:
            approved_domains: Set of approved domain names
        """
        self.approved_domains = {domain.lower() for domain in approved_domains}

    def is_approved(self, domain: str) -> bool:
        """
        Check if domain is approved.

        Args:
            domain: Domain name to check

        Returns:
            True if domain is approved, False otherwise
        """
        domain = domain.lower().strip()

        # Remove www. prefix if present
        if domain.startswith("www."):
            domain = domain[4:]

        # Check exact match
        if domain in self.approved_domains:
            return True

        # Check if any approved domain is a parent domain
        # e.g., if "github.com" is approved, "api.github.com" is also approved
        for approved in self.approved_domains:
            if domain.endswith(f".{approved}") or domain == approved:
                return True

        return False

    def extract_domain(self, url: str) -> Optional[str]:
        """
        Extract domain from URL.

        Args:
            url: URL string

        Returns:
            Domain name or None if invalid
        """
        try:
            # Handle URLs without scheme
            if not url.startswith(("http://", "https://")):
                url = f"https://{url}"

            parsed = urlparse(url)
            domain = parsed.netloc.lower()

            # Remove port if present
            if ":" in domain:
                domain = domain.split(":")[0]

            # Remove www. prefix
            if domain.startswith("www."):
                domain = domain[4:]

            return domain if domain else None

        except Exception:
            return None

    def validate_query_domains(self, query: str) -> tuple[bool, Optional[str]]:
        """
        Validate that query doesn't target unapproved domains.

        Args:
            query: Search query string

        Returns:
            Tuple of (is_valid, blocked_domain)
            - is_valid: True if all domains in query are approved
            - blocked_domain: First unapproved domain found, or None
        """
        # Look for domain-like patterns or URLs in the query
        # Match patterns like: site:domain.com, domain.com, https://domain.com

        # Pattern for site: operator
        site_pattern = r'site:([^\s]+)'
        site_matches = re.findall(site_pattern, query, re.IGNORECASE)

        for match in site_matches:
            domain = self.extract_domain(match)
            if domain and not self.is_approved(domain):
                return False, domain

        # Pattern for URLs
        url_pattern = r'https?://[^\s]+'
        url_matches = re.findall(url_pattern, query, re.IGNORECASE)

        for url in url_matches:
            domain = self.extract_domain(url)
            if domain and not self.is_approved(domain):
                return False, domain

        # Pattern for standalone domains (rough heuristic)
        domain_pattern = r'\b([a-z0-9-]+\.)+[a-z]{2,}\b'
        domain_matches = re.findall(domain_pattern, query, re.IGNORECASE)

        for match in domain_matches:
            # Skip common words that look like domains
            if match.lower() in {"example.com", "test.com", "localhost"}:
                continue

            domain = self.extract_domain(match)
            if domain and not self.is_approved(domain):
                # Only flag if it looks like an actual domain (has valid TLD)
                if "." in domain and len(domain.split(".")[-1]) >= 2:
                    return False, domain

        return True, None

    def filter_results(self, results: list, url_key: str = "url") -> list:
        """
        Filter search results to only include approved domains.

        Args:
            results: List of result dictionaries
            url_key: Key in result dict that contains the URL

        Returns:
            Filtered list of results
        """
        filtered = []

        for result in results:
            if url_key not in result:
                continue

            domain = self.extract_domain(result[url_key])
            if domain and self.is_approved(domain):
                filtered.append(result)

        return filtered
