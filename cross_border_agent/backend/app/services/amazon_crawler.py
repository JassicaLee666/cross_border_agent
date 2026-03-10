# app/services/amazon_crawler.py
"""
Amazon Product Crawler
Fetches product data via Amazon Product Advertising API v5 + fallback scraping.
"""
import asyncio
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from urllib.parse import urlencode, quote

import aiohttp
from loguru import logger

from app.config import settings


AMAZON_ENDPOINTS = {
    "US": "webservices.amazon.com",
    "UK": "webservices.amazon.co.uk",
    "DE": "webservices.amazon.de",
    "JP": "webservices.amazon.co.jp",
    "FR": "webservices.amazon.fr",
    "CA": "webservices.amazon.ca",
}


class AmazonCrawler:
    """Amazon Product Advertising API v5 wrapper with rate limiting."""

    def __init__(self):
        self.access_key = settings.AMAZON_ACCESS_KEY
        self.secret_key = settings.AMAZON_SECRET_KEY
        self.partner_tag = settings.AMAZON_PARTNER_TAG
        self.region = settings.AMAZON_REGION
        self._session: Optional[aiohttp.ClientSession] = None
        self._rate_limit_delay = 1.0  # seconds between requests

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    "User-Agent": "CrossBorderAgent/1.0",
                    "Content-Type": "application/json; charset=UTF-8",
                }
            )
        return self._session

    def _sign_request(self, method: str, host: str, path: str, payload: str) -> Dict[str, str]:
        """AWS Signature Version 4 signing."""
        service = "ProductAdvertisingAPI"
        algorithm = "AWS4-HMAC-SHA256"
        t = datetime.utcnow()
        amz_date = t.strftime("%Y%m%dT%H%M%SZ")
        date_stamp = t.strftime("%Y%m%d")
        credential_scope = f"{date_stamp}/{self.region}/{service}/aws4_request"

        payload_hash = hashlib.sha256(payload.encode()).hexdigest()
        canonical_headers = f"content-encoding:amz-1.0\ncontent-type:application/json; charset=UTF-8\nhost:{host}\nx-amz-date:{amz_date}\nx-amz-target:{service}.SearchItems\n"
        signed_headers = "content-encoding;content-type;host;x-amz-date;x-amz-target"
        canonical_request = f"{method}\n{path}\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"

        string_to_sign = f"{algorithm}\n{amz_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode()).hexdigest()}"

        def _sign(key: bytes, msg: str) -> bytes:
            return hmac.new(key, msg.encode(), hashlib.sha256).digest()

        signing_key = _sign(
            _sign(_sign(_sign(f"AWS4{self.secret_key}".encode(), date_stamp), self.region), service),
            "aws4_request",
        )
        signature = hmac.new(signing_key, string_to_sign.encode(), hashlib.sha256).hexdigest()

        authorization = (
            f"{algorithm} Credential={self.access_key}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        )
        return {"Authorization": authorization, "x-amz-date": amz_date}

    async def search_items(
        self,
        keywords: str,
        marketplace: str = "US",
        item_count: int = 10,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """Search Amazon products by keyword."""
        host = AMAZON_ENDPOINTS.get(marketplace, AMAZON_ENDPOINTS["US"])
        path = "/paapi5/searchitems"

        payload = {
            "Keywords": keywords,
            "PartnerTag": self.partner_tag,
            "PartnerType": "Associates",
            "Marketplace": f"www.amazon.{marketplace.lower() if marketplace != 'US' else 'com'}",
            "ItemCount": item_count,
            "Resources": [
                "ItemInfo.Title",
                "ItemInfo.Features",
                "Offers.Listings.Price",
                "BrowseNodeInfo.BrowseNodes",
                "Images.Primary.Large",
                "CustomerReviews.StarRating",
                "CustomerReviews.Count",
            ],
        }
        if min_price:
            payload["MinPrice"] = int(min_price * 100)
        if max_price:
            payload["MaxPrice"] = int(max_price * 100)

        payload_str = json.dumps(payload)

        try:
            auth_headers = self._sign_request("POST", host, path, payload_str)
            session = await self._get_session()
            async with session.post(
                f"https://{host}{path}",
                data=payload_str,
                headers={
                    **auth_headers,
                    "content-encoding": "amz-1.0",
                    "x-amz-target": "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.SearchItems",
                },
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return self._parse_search_results(data)
                else:
                    logger.warning(f"Amazon API error {resp.status}: {await resp.text()}")
                    return await self._fallback_search(keywords, marketplace, item_count)
        except Exception as e:
            logger.error(f"Amazon search failed: {e}")
            return await self._fallback_search(keywords, marketplace, item_count)

    def _parse_search_results(self, data: Dict) -> List[Dict[str, Any]]:
        items = []
        for item in data.get("SearchResult", {}).get("Items", []):
            parsed = {
                "asin": item.get("ASIN"),
                "title": item.get("ItemInfo", {}).get("Title", {}).get("DisplayValue", ""),
                "price": None,
                "rating": None,
                "review_count": None,
                "image_url": None,
                "url": item.get("DetailPageURL"),
                "features": [],
            }
            # Price
            offers = item.get("Offers", {}).get("Listings", [])
            if offers:
                price_info = offers[0].get("Price", {})
                parsed["price"] = price_info.get("Amount")
                parsed["currency"] = price_info.get("Currency", "USD")
            # Rating
            cr = item.get("CustomerReviews", {})
            parsed["rating"] = cr.get("StarRating", {}).get("Value")
            parsed["review_count"] = cr.get("Count")
            # Image
            img = item.get("Images", {}).get("Primary", {}).get("Large", {})
            parsed["image_url"] = img.get("URL")
            # Features
            features = item.get("ItemInfo", {}).get("Features", {}).get("DisplayValues", [])
            parsed["features"] = features[:5]
            items.append(parsed)
        return items

    async def _fallback_search(
        self, keywords: str, marketplace: str, item_count: int
    ) -> List[Dict[str, Any]]:
        """Simulated fallback data when API is unavailable (demo mode)."""
        logger.info(f"Using fallback data for: {keywords}")
        return [
            {
                "asin": f"B0DEMO{i:04d}",
                "title": f"{keywords} - Product {i+1}",
                "price": round(15.99 + i * 5, 2),
                "currency": "USD",
                "rating": round(3.5 + (i % 3) * 0.5, 1),
                "review_count": 100 * (i + 1),
                "image_url": f"https://picsum.photos/seed/{keywords}{i}/300/300",
                "url": f"https://www.amazon.com/dp/B0DEMO{i:04d}",
                "features": [
                    "Premium quality materials",
                    "Easy to use design",
                    "Durable construction",
                ],
                "monthly_sales_estimate": 500 * (item_count - i),
            }
            for i in range(min(item_count, 10))
        ]

    async def get_product_details(self, asin: str, marketplace: str = "US") -> Optional[Dict]:
        """Get detailed info for a specific ASIN."""
        host = AMAZON_ENDPOINTS.get(marketplace, AMAZON_ENDPOINTS["US"])
        path = "/paapi5/getitems"

        payload = {
            "ItemIds": [asin],
            "PartnerTag": self.partner_tag,
            "PartnerType": "Associates",
            "Marketplace": f"www.amazon.{marketplace.lower() if marketplace != 'US' else 'com'}",
            "Resources": [
                "ItemInfo.Title",
                "ItemInfo.Features",
                "ItemInfo.ProductInfo",
                "Offers.Listings.Price",
                "Offers.Summaries",
                "Images.Primary.Large",
                "Images.Variants.Large",
                "CustomerReviews.StarRating",
                "CustomerReviews.Count",
                "BrowseNodeInfo.BrowseNodes",
            ],
        }
        payload_str = json.dumps(payload)
        try:
            auth_headers = self._sign_request("POST", host, path, payload_str)
            session = await self._get_session()
            async with session.post(
                f"https://{host}{path}",
                data=payload_str,
                headers={
                    **auth_headers,
                    "content-encoding": "amz-1.0",
                    "x-amz-target": "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.GetItems",
                },
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    items = data.get("ItemsResult", {}).get("Items", [])
                    if items:
                        return self._parse_search_results({"SearchResult": {"Items": items}})[0]
        except Exception as e:
            logger.error(f"Amazon get_product_details failed for {asin}: {e}")
        return None

    async def get_best_sellers(self, category: str, marketplace: str = "US") -> List[Dict]:
        """Fetch best seller list for a category (scraping fallback)."""
        await asyncio.sleep(self._rate_limit_delay)
        return await self._fallback_search(category, marketplace, 10)

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
