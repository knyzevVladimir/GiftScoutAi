"""External API client for Gift Asset API."""

import httpx

from app.core.logging import get_logger
from app.core.settings import get_settings

logger = get_logger(__name__)


class GiftAssetAPIClient:
    """Client for Gift Asset API."""
    
    def __init__(self) -> None:
        """Initialize Gift Asset API client."""
        settings = get_settings()
        self.base_url = settings.giftasset_base_url
        self.api_key = settings.giftasset_api_key
        self.timeout = 30.0
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        json_data: dict | None = None,
    ) -> dict:
        """Make HTTP request to API.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            json_data: Request body
            
        Returns:
            Response data as dictionary
            
        Raises:
            httpx.HTTPError: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=json_data,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(
                    "API request failed",
                    method=method,
                    endpoint=endpoint,
                    error=str(e),
                )
                raise
    
    async def get_gifts(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        """Get list of gifts from API.
        
        Args:
            offset: Pagination offset
            limit: Pagination limit
            
        Returns:
            List of gift data
        """
        params = {"offset": offset, "limit": limit}
        data = await self._request("GET", "/gifts", params=params)
        return data.get("gifts", [])
    
    async def get_gift(self, gift_id: str) -> dict | None:
        """Get single gift by ID.
        
        Args:
            gift_id: Gift ID
            
        Returns:
            Gift data or None
        """
        try:
            data = await self._request("GET", f"/gifts/{gift_id}")
            return data.get("gift")
        except httpx.HTTPError:
            return None
    
    async def get_gift_prices(
        self,
        gift_id: str,
        hours: int = 24,
    ) -> list[dict]:
        """Get price history for a gift.
        
        Args:
            gift_id: Gift ID
            hours: Time period in hours
            
        Returns:
            List of price data
        """
        params = {"hours": hours}
        data = await self._request("GET", f"/gifts/{gift_id}/prices", params=params)
        return data.get("prices", [])
    
    async def get_market_data(self) -> dict:
        """Get overall market data.
        
        Returns:
            Market data dictionary
        """
        data = await self._request("GET", "/market")
        return data
    
    async def get_collections(self) -> list[dict]:
        """Get all collections.
        
        Returns:
            List of collection data
        """
        data = await self._request("GET", "/collections")
        return data.get("collections", [])
    
    async def get_collection_gifts(
        self,
        collection: str,
        offset: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        """Get gifts in a collection.
        
        Args:
            collection: Collection name
            offset: Pagination offset
            limit: Pagination limit
            
        Returns:
            List of gift data
        """
        params = {"offset": offset, "limit": limit}
        data = await self._request("GET", f"/collections/{collection}/gifts", params=params)
        return data.get("gifts", [])
