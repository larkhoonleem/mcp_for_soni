"""Web search client implementation."""

import httpx
from typing import List, Dict, Any, Optional
import json
import re


class SearchClient:
    """Client for performing web searches."""

    def __init__(self, api_key: str = "", api_url: str = ""):
        """
        Initialize search client.

        Args:
            api_key: API key for search service
            api_url: Base URL for search API
        """
        self.api_key = api_key
        self.api_url = api_url
        self.client = httpx.AsyncClient(timeout=30.0)

    async def search(
        self,
        query: str,
        max_results: int = 10,
        safe_search: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform web search.

        Args:
            query: Search query
            max_results: Maximum number of results
            safe_search: Enable safe search filtering

        Returns:
            List of search results
        """
        # If API is configured, use it
        if self.api_key and self.api_url:
            return await self._search_api(query, max_results, safe_search)

        # Otherwise, use DuckDuckGo HTML scraping (no API key needed)
        return await self._search_duckduckgo(query, max_results)

    async def _search_api(
        self,
        query: str,
        max_results: int,
        safe_search: bool
    ) -> List[Dict[str, Any]]:
        """
        Search using configured API.

        Args:
            query: Search query
            max_results: Maximum results
            safe_search: Safe search enabled

        Returns:
            List of search results
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        params = {
            "q": query,
            "count": max_results,
            "safeSearch": "strict" if safe_search else "moderate"
        }

        try:
            response = await self.client.get(
                self.api_url,
                headers=headers,
                params=params
            )
            response.raise_for_status()

            data = response.json()

            # Normalize results to common format
            results = []
            for item in data.get("results", data.get("webPages", {}).get("value", [])):
                results.append({
                    "title": item.get("name", item.get("title", "")),
                    "url": item.get("url", ""),
                    "snippet": item.get("snippet", item.get("description", "")),
                })

            return results[:max_results]

        except Exception as e:
            raise Exception(f"Search API error: {str(e)}")

    async def _search_duckduckgo(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """
        Search using DuckDuckGo HTML (no API key required).

        This is a fallback method for testing/demo purposes.

        Args:
            query: Search query
            max_results: Maximum results

        Returns:
            List of search results
        """
        try:
            # DuckDuckGo HTML search
            url = "https://html.duckduckgo.com/html/"
            data = {"q": query}

            response = await self.client.post(url, data=data)
            response.raise_for_status()

            html = response.text

            # Parse results from HTML (basic parsing)
            results = []

            # Find result blocks
            result_pattern = re.compile(
                r'<div class="result[^"]*">.*?'
                r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?'
                r'<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
                re.DOTALL
            )

            matches = result_pattern.findall(html)

            for url, title, snippet in matches[:max_results]:
                # Clean HTML tags
                title = re.sub(r'<[^>]+>', '', title).strip()
                snippet = re.sub(r'<[^>]+>', '', snippet).strip()

                # Decode URL
                url = url.replace("//duckduckgo.com/l/?uddg=", "")
                url = url.split("&")[0] if "&" in url else url

                if url and title:
                    results.append({
                        "title": title,
                        "url": url,
                        "snippet": snippet
                    })

            return results

        except Exception as e:
            raise Exception(f"DuckDuckGo search error: {str(e)}")

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
