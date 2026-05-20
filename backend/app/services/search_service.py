"""
eBay Browse API integration + retail pricing stubs.

eBay OAuth tokens are cached in Redis for ~1h 55m to avoid re-fetching before expiry.
"""

from __future__ import annotations

import base64
import uuid

import httpx
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.comp import CompResult, CompSearch, CompSearchStatus, SearchSource


class SearchService:
    EBAY_AUTH_URL = "https://api.ebay.com/identity/v1/oauth2/token"
    EBAY_BROWSE_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"
    EBAY_SANDBOX_AUTH = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
    EBAY_SANDBOX_BROWSE = "https://api.sandbox.ebay.com/buy/browse/v1/item_summary/search"
    TOKEN_CACHE_KEY = "ebay_oauth_token"
    TOKEN_TTL = 6900  # 115 minutes (tokens last 2h, refresh early)

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.settings = get_settings()

    @property
    def _auth_url(self) -> str:
        return (
            self.EBAY_AUTH_URL
            if self.settings.ebay_environment == "production"
            else self.EBAY_SANDBOX_AUTH
        )

    @property
    def _browse_url(self) -> str:
        return (
            self.EBAY_BROWSE_URL
            if self.settings.ebay_environment == "production"
            else self.EBAY_SANDBOX_BROWSE
        )

    async def _get_token(self) -> str:
        import redis.asyncio as aioredis

        r = aioredis.from_url(self.settings.redis_url)
        try:
            cached = await r.get(self.TOKEN_CACHE_KEY)
            if cached:
                return cached.decode()
        finally:
            await r.aclose()

        if not self.settings.ebay_app_id or not self.settings.ebay_client_secret:
            raise HTTPException(503, "eBay API credentials not configured")

        credentials = base64.b64encode(
            f"{self.settings.ebay_app_id}:{self.settings.ebay_client_secret}".encode()
        ).decode()

        async with httpx.AsyncClient(timeout=10) as client:
            r_resp = await client.post(
                self._auth_url,
                headers={
                    "Authorization": f"Basic {credentials}",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                data={
                    "grant_type": "client_credentials",
                    "scope": "https://api.ebay.com/oauth/api_scope",
                },
            )
            r_resp.raise_for_status()
            token = r_resp.json()["access_token"]

        r2 = aioredis.from_url(self.settings.redis_url)
        try:
            await r2.setex(self.TOKEN_CACHE_KEY, self.TOKEN_TTL, token)
        finally:
            await r2.aclose()

        return token

    async def search_ebay_active(
        self, comp_search_id: uuid.UUID, query: str, limit: int = 50
    ) -> list[CompResult]:
        try:
            token = await self._get_token()
        except Exception:
            return []

        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                self._browse_url,
                headers={"Authorization": f"Bearer {token}"},
                params={"q": query, "limit": str(limit)},
            )
            resp.raise_for_status()
            data = resp.json()

        results: list[CompResult] = []
        for item in data.get("itemSummaries", []):
            price_info = item.get("price", {})
            try:
                price = float(price_info.get("value", 0))
            except (TypeError, ValueError):
                continue
            result = CompResult(
                comp_search_id=comp_search_id,
                title=item.get("title", "")[:500],
                price=price,
                sold_status=False,
                source_url=item.get("itemWebUrl"),
                source_name="eBay",
            )
            results.append(result)

        return results

    async def get_retail_price(self, query: str) -> dict | None:
        # Stub — integrate a retail pricing API here
        return None

    async def run_comp_search(self, comp_search: CompSearch) -> None:
        comp_search.status = CompSearchStatus.running
        await self.db.flush()

        results: list[CompResult] = []
        try:
            if comp_search.source == SearchSource.ebay_active:
                results = await self.search_ebay_active(comp_search.id, comp_search.search_query)
            elif comp_search.source == SearchSource.retail:
                pass  # stub
        except Exception:
            comp_search.status = CompSearchStatus.failed
            await self.db.flush()
            return

        for r in results:
            self.db.add(r)

        comp_search.status = CompSearchStatus.completed
        await self.db.flush()
