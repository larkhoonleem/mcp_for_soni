"""Content sanitization to remove potentially harmful content."""

import re
from typing import Dict, Any


class ContentSanitizer:
    """Sanitizes web content to remove potentially harmful elements."""

    # Patterns to remove from content
    SCRIPT_PATTERN = re.compile(r'<script[^>]*>.*?</script>', re.IGNORECASE | re.DOTALL)
    STYLE_PATTERN = re.compile(r'<style[^>]*>.*?</style>', re.IGNORECASE | re.DOTALL)
    IFRAME_PATTERN = re.compile(r'<iframe[^>]*>.*?</iframe>', re.IGNORECASE | re.DOTALL)
    OBJECT_PATTERN = re.compile(r'<object[^>]*>.*?</object>', re.IGNORECASE | re.DOTALL)
    EMBED_PATTERN = re.compile(r'<embed[^>]*>.*?</embed>', re.IGNORECASE | re.DOTALL)

    # Event handlers to remove
    EVENT_HANDLER_PATTERN = re.compile(
        r'\s+on\w+\s*=\s*["\'][^"\']*["\']',
        re.IGNORECASE
    )

    # JavaScript URLs
    JAVASCRIPT_URL_PATTERN = re.compile(
        r'javascript:',
        re.IGNORECASE
    )

    def sanitize_html(self, html: str) -> str:
        """
        Remove potentially harmful HTML elements and attributes.

        Args:
            html: HTML content to sanitize

        Returns:
            Sanitized HTML
        """
        if not html:
            return ""

        # Remove script tags
        html = self.SCRIPT_PATTERN.sub('', html)

        # Remove style tags
        html = self.STYLE_PATTERN.sub('', html)

        # Remove iframes
        html = self.IFRAME_PATTERN.sub('', html)

        # Remove objects
        html = self.OBJECT_PATTERN.sub('', html)

        # Remove embeds
        html = self.EMBED_PATTERN.sub('', html)

        # Remove event handlers
        html = self.EVENT_HANDLER_PATTERN.sub('', html)

        # Remove javascript: URLs
        html = self.JAVASCRIPT_URL_PATTERN.sub('', html)

        return html

    def sanitize_text(self, text: str, max_length: int = 10000) -> str:
        """
        Sanitize plain text content.

        Args:
            text: Text to sanitize
            max_length: Maximum length of text (prevents DoS)

        Returns:
            Sanitized text
        """
        if not text:
            return ""

        # Truncate to max length
        text = text[:max_length]

        # Remove control characters except newlines and tabs
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)

        return text.strip()

    def sanitize_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize a search result dictionary.

        Args:
            result: Search result to sanitize

        Returns:
            Sanitized result
        """
        sanitized = {}

        for key, value in result.items():
            if isinstance(value, str):
                if key in ("html", "content_html", "body_html"):
                    sanitized[key] = self.sanitize_html(value)
                else:
                    sanitized[key] = self.sanitize_text(value)
            elif isinstance(value, (int, float, bool, type(None))):
                sanitized[key] = value
            elif isinstance(value, dict):
                sanitized[key] = self.sanitize_result(value)
            elif isinstance(value, list):
                sanitized[key] = [
                    self.sanitize_result(item) if isinstance(item, dict)
                    else self.sanitize_text(str(item)) if isinstance(item, str)
                    else item
                    for item in value
                ]
            else:
                # Skip unknown types
                continue

        return sanitized

    def sanitize_results(self, results: list) -> list:
        """
        Sanitize a list of search results.

        Args:
            results: List of search results

        Returns:
            List of sanitized results
        """
        return [self.sanitize_result(result) for result in results]
