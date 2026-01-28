"""Search tools wrapper for DuckDuckGo search."""
import asyncio
import time
from typing import Any, Dict, List, Optional

from duckduckgo_search import DDGS

from ..core.config import settings


class SearchTool:
    """Unified search interface supporting DuckDuckGo search."""

    def __init__(self):
        """Initialize search tools."""
        self.ddgs: Optional[DDGS] = None
        self._last_search_time = 0.0
        self._min_delay = 2.0  # Minimum delay between searches to avoid rate limits

        # Initialize DuckDuckGo (no API key required)
        try:
            self.ddgs = DDGS()
        except Exception as e:
            print(f"Warning: Failed to initialize DuckDuckGo: {e}")

    async def search(
        self,
        query: str,
        search_type: str = "market_competitors",
        max_results: int = 5,
        retries: int = 3,
    ) -> List[Dict[str, Any]]:
        """Perform web search using DuckDuckGo with rate limiting and retries.
        
        Args:
            query: The search query string
            search_type: Type of search (market_competitors, technical_best_practices, security_guidelines)
            max_results: Maximum number of results to return
            retries: Number of retry attempts on rate limit
            
        Returns:
            List of search results with 'title', 'url', 'content' keys
        """
        results = []

        # Use DuckDuckGo as primary search tool
        if not self.ddgs:
            return results

        # Enhance query based on search type
        enhanced_query = self._enhance_query(query, search_type)
        
        # Rate limiting: ensure minimum delay between searches
        time_since_last_search = time.time() - self._last_search_time
        if time_since_last_search < self._min_delay:
            await asyncio.sleep(self._min_delay - time_since_last_search)

        # Retry logic for rate limits
        for attempt in range(retries):
            try:
                # Perform DuckDuckGo search (runs in thread to avoid blocking)
                ddg_results = await asyncio.to_thread(
                    lambda: list(self.ddgs.text(enhanced_query, max_results=max_results))
                )
                
                # Update last search time
                self._last_search_time = time.time()
                
                # Normalize DuckDuckGo results
                for result in ddg_results:
                    results.append({
                        "title": result.get("title", ""),
                        "url": result.get("href", ""),
                        "content": result.get("body", ""),
                        "source": "duckduckgo",
                    })
                
                # Success - break out of retry loop
                break
                
            except Exception as e:
                error_str = str(e)
                # Check if it's a rate limit error
                if "202" in error_str or "Ratelimit" in error_str or "rate" in error_str.lower():
                    if attempt < retries - 1:
                        wait_time = (attempt + 1) * 5  # Exponential backoff: 5s, 10s, 15s
                        print(f"Rate limit hit. Waiting {wait_time}s before retry {attempt + 1}/{retries}...")
                        await asyncio.sleep(wait_time)
                        # Recreate DDGS instance
                        try:
                            self.ddgs = DDGS()
                        except:
                            pass
                        continue
                    else:
                        print(f"Error in DuckDuckGo search after {retries} attempts: {e}")
                else:
                    print(f"Error in DuckDuckGo search: {e}")
                    break

        return results

    def _enhance_query(self, base_query: str, search_type: str) -> str:
        """Enhance the search query based on the search type."""
        enhancements = {
            "market_competitors": f"{base_query} competitors alternatives similar products",
            "technical_best_practices": f"{base_query} best practices architecture patterns implementation guide",
            "security_guidelines": f"{base_query} security best practices vulnerabilities OWASP guidelines",
        }
        return enhancements.get(search_type, base_query)

    async def search_market_competitors(self, product_request: str) -> List[Dict[str, Any]]:
        """Search for market competitors related to the product request."""
        return await self.search(product_request, search_type="market_competitors")

    async def search_technical_best_practices(
        self, product_request: str
    ) -> List[Dict[str, Any]]:
        """Search for technical best practices related to the product request."""
        return await self.search(product_request, search_type="technical_best_practices")

    async def search_security_guidelines(
        self, product_request: str
    ) -> List[Dict[str, Any]]:
        """Search for security guidelines related to the product request."""
        return await self.search(product_request, search_type="security_guidelines")


# Global instance
search_tool = SearchTool()

