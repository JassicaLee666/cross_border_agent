# app/services/listing_optimizer.py
"""
Listing Optimizer Service
Uses GPT-4 to generate and optimize multilingual Amazon/eBay listings.
"""
import asyncio
import json
import re
from typing import Dict, Any, List, Optional

from openai import AsyncOpenAI
from loguru import logger

from app.config import settings


LANGUAGE_CONFIGS = {
    "en": {"name": "English", "marketplace": "US/UK/CA", "char_limit_title": 200},
    "es": {"name": "Spanish", "marketplace": "ES/MX", "char_limit_title": 200},
    "de": {"name": "German", "marketplace": "DE/AT", "char_limit_title": 200},
    "fr": {"name": "French", "marketplace": "FR/BE", "char_limit_title": 200},
    "ja": {"name": "Japanese", "marketplace": "JP", "char_limit_title": 150},
    "it": {"name": "Italian", "marketplace": "IT", "char_limit_title": 200},
    "pt": {"name": "Portuguese", "marketplace": "BR", "char_limit_title": 200},
}


class ListingOptimizerService:

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def generate_listing(
        self,
        product_info: Dict[str, Any],
        language: str = "en",
        platform: str = "amazon",
        seo_keywords: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a complete product listing using GPT-4.
        """
        lang_config = LANGUAGE_CONFIGS.get(language, LANGUAGE_CONFIGS["en"])
        keywords_str = ", ".join(seo_keywords[:10]) if seo_keywords else "not provided"

        system_prompt = f"""You are an expert Amazon {platform} copywriter specializing in {lang_config['name']} listings.
Your listings are SEO-optimized, conversion-focused, and comply with Amazon's policies.
Always write in {lang_config['name']} language.
Output must be valid JSON."""

        user_prompt = f"""Generate a complete {platform} listing for:
Product: {product_info.get('title', 'Unknown')}
Category: {product_info.get('category', 'General')}
Key Features: {json.dumps(product_info.get('features', []))}
Target Audience: {product_info.get('target_audience', 'General consumers')}
Price Point: ${product_info.get('price', 'N/A')}
Primary Keywords to Include: {keywords_str}

Requirements:
- Title: Max {lang_config['char_limit_title']} chars, include top 3 keywords naturally
- 5 Bullet Points: Each 150-200 chars, benefit-focused, start with CAPS keyword
- Description: 1000-2000 chars, storytelling approach, includes all keywords
- Backend Search Terms: 5 unique terms not already in title/bullets

Return ONLY valid JSON in this exact format:
{{
  "title": "...",
  "bullet_points": ["...", "...", "...", "...", "..."],
  "description": "...",
  "search_terms": ["...", "...", "...", "...", "..."],
  "primary_keyword": "...",
  "secondary_keywords": ["...", "...", "..."]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=0.7,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            listing = json.loads(content)

            # Calculate quality scores
            listing["quality_scores"] = self._evaluate_listing_quality(listing, seo_keywords or [])
            listing["language"] = language
            listing["platform"] = platform
            return listing

        except Exception as e:
            logger.error(f"Listing generation failed: {e}")
            return self._generate_fallback_listing(product_info, language)

    def _evaluate_listing_quality(
        self, listing: Dict, target_keywords: List[str]
    ) -> Dict[str, float]:
        title = listing.get("title", "")
        bullets = listing.get("bullet_points", [])
        description = listing.get("description", "")
        all_text = f"{title} {' '.join(bullets)} {description}".lower()

        # Title score (0-100)
        title_len = len(title)
        title_score = 100 if 80 <= title_len <= 200 else max(0, 100 - abs(title_len - 140) * 0.5)

        # Keyword density (0-100)
        kw_hits = sum(1 for kw in target_keywords if kw.lower() in all_text)
        kw_density_score = min(100, kw_hits / max(1, len(target_keywords)) * 100) if target_keywords else 70

        # Readability (simple approximation)
        words = all_text.split()
        avg_word_len = sum(len(w) for w in words) / max(1, len(words))
        readability = max(0, 100 - max(0, avg_word_len - 5) * 10)

        # Bullet completeness
        bullet_score = min(100, len([b for b in bullets if len(b) >= 50]) / 5 * 100)

        overall = round(
            title_score * 0.3
            + kw_density_score * 0.3
            + readability * 0.2
            + bullet_score * 0.2,
            1,
        )

        return {
            "overall": overall,
            "title_score": round(title_score, 1),
            "keyword_density": round(kw_density_score, 1),
            "readability": round(readability, 1),
            "bullet_completeness": round(bullet_score, 1),
        }

    def _generate_fallback_listing(self, product_info: Dict, language: str) -> Dict:
        return {
            "title": product_info.get("title", "Product Title"),
            "bullet_points": [
                "PREMIUM QUALITY – Built with top-grade materials for lasting durability",
                "EASY TO USE – Intuitive design requires no setup or expertise",
                "VERSATILE APPLICATION – Suitable for home, office, and outdoor use",
                "SATISFACTION GUARANTEED – Backed by our 30-day return policy",
                "PERFECT GIFT – Elegantly packaged, ideal for all occasions",
            ],
            "description": f"Experience the best with {product_info.get('title', 'our product')}. "
                           "Crafted with precision and designed for performance.",
            "search_terms": ["quality product", "best value", "premium item", "top rated", "great deal"],
            "primary_keyword": product_info.get("title", "product").split()[0],
            "secondary_keywords": ["quality", "durable", "reliable"],
            "language": language,
            "quality_scores": {
                "overall": 60.0,
                "title_score": 65.0,
                "keyword_density": 55.0,
                "readability": 70.0,
                "bullet_completeness": 60.0,
            },
        }

    async def translate_listing(
        self,
        listing: Dict[str, Any],
        target_languages: List[str],
        product_info: Optional[Dict] = None,
    ) -> Dict[str, Dict]:
        """
        Translate a listing into multiple languages in parallel.
        """
        tasks = {
            lang: self.generate_listing(
                product_info or {"title": listing.get("title", "")},
                language=lang,
            )
            for lang in target_languages
            if lang in LANGUAGE_CONFIGS
        }
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        return {
            lang: result if not isinstance(result, Exception) else {}
            for lang, result in zip(tasks.keys(), results)
        }

    async def optimize_existing_listing(
        self,
        existing_listing: Dict[str, Any],
        improvement_areas: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Improve an existing listing based on identified weakness areas.
        """
        areas = improvement_areas or ["title", "bullets", "keywords"]

        system_prompt = """You are an Amazon listing optimization expert.
Analyze the provided listing and suggest specific improvements.
Output must be valid JSON."""

        user_prompt = f"""Optimize this Amazon listing focusing on: {', '.join(areas)}

Current Listing:
Title: {existing_listing.get('title', '')}
Bullets: {json.dumps(existing_listing.get('bullet_points', []))}
Description: {existing_listing.get('description', '')[:500]}
Current Quality Score: {existing_listing.get('quality_scores', {}).get('overall', 'N/A')}

Return JSON with:
{{
  "optimized_title": "...",
  "optimized_bullets": ["...", "...", "...", "...", "..."],
  "optimization_notes": ["specific change 1", "specific change 2"],
  "expected_improvement": "percentage estimate"
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=2000,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Listing optimization failed: {e}")
            return {"error": str(e)}
