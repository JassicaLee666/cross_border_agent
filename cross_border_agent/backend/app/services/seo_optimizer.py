# app/services/seo_optimizer.py
"""
SEO Keyword Optimizer
Analyzes and suggests high-converting keywords for listings.
"""
import asyncio
from typing import Dict, Any, List, Optional
from pytrends.request import TrendReq
from loguru import logger


# Simulated keyword database for demo (replace with real API in production)
KEYWORD_DATABASE = {
    "wireless earbuds": {"volume": 450000, "cpc": 1.2, "competition": 0.8},
    "bluetooth headphones": {"volume": 380000, "cpc": 0.9, "competition": 0.75},
    "noise cancelling": {"volume": 210000, "cpc": 1.5, "competition": 0.9},
    "yoga mat": {"volume": 300000, "cpc": 0.8, "competition": 0.6},
    "fitness tracker": {"volume": 280000, "cpc": 1.1, "competition": 0.7},
    "phone stand": {"volume": 120000, "cpc": 0.5, "competition": 0.5},
}


class SEOOptimizerService:

    def __init__(self):
        self._trends_client = None

    def _get_trends_client(self):
        if self._trends_client is None:
            self._trends_client = TrendReq(hl="en-US", tz=360)
        return self._trends_client

    async def analyze_keywords(
        self,
        seed_keywords: List[str],
        marketplace: str = "US",
        max_keywords: int = 20,
    ) -> Dict[str, Any]:
        """
        Analyze and expand seed keywords.
        Returns ranked keyword list with metrics.
        """
        all_keywords = []

        for seed in seed_keywords[:5]:  # limit API calls
            try:
                expanded = await asyncio.to_thread(self._expand_keywords, seed)
                all_keywords.extend(expanded)
            except Exception as e:
                logger.warning(f"Keyword expansion failed for '{seed}': {e}")
                all_keywords.extend(self._fallback_keywords(seed))

        # Deduplicate and score
        seen = set()
        unique_kws = []
        for kw in all_keywords:
            if kw["keyword"] not in seen:
                seen.add(kw["keyword"])
                unique_kws.append(kw)

        # Sort by opportunity score
        unique_kws.sort(key=lambda x: x.get("opportunity_score", 0), reverse=True)
        top_kws = unique_kws[:max_keywords]

        return {
            "seed_keywords": seed_keywords,
            "marketplace": marketplace,
            "total_found": len(unique_kws),
            "top_keywords": top_kws,
            "analysis": self._analyze_keyword_set(top_kws),
        }

    def _expand_keywords(self, seed: str) -> List[Dict]:
        """Expand a seed keyword using pytrends related queries."""
        try:
            pytrends = self._get_trends_client()
            pytrends.build_payload([seed], cat=0, timeframe="today 12-m")
            related = pytrends.related_queries()
            keywords = []

            if seed in related and related[seed].get("top") is not None:
                df = related[seed]["top"]
                for _, row in df.iterrows():
                    kw = str(row["query"])
                    value = int(row["value"])
                    db_info = KEYWORD_DATABASE.get(kw, {})
                    keywords.append(self._build_keyword_entry(kw, value, db_info))

            if seed in related and related[seed].get("rising") is not None:
                df = related[seed]["rising"]
                for _, row in df.iterrows():
                    kw = str(row["query"])
                    value = int(row["value"])
                    db_info = KEYWORD_DATABASE.get(kw, {})
                    kw_entry = self._build_keyword_entry(kw, value, db_info)
                    kw_entry["is_rising"] = True
                    keywords.append(kw_entry)

            return keywords
        except Exception:
            return self._fallback_keywords(seed)

    def _build_keyword_entry(self, keyword: str, trend_value: int, db_info: Dict) -> Dict:
        volume = db_info.get("volume", trend_value * 1000)
        cpc = db_info.get("cpc", 0.8)
        competition = db_info.get("competition", 0.6)

        # Opportunity = volume × (1 - competition) / max(cpc, 0.1)
        opportunity = round(volume * (1 - competition) / max(cpc, 0.1), 0)

        return {
            "keyword": keyword,
            "monthly_search_volume": volume,
            "trend_value": trend_value,
            "avg_cpc": cpc,
            "competition_index": competition,
            "opportunity_score": opportunity,
            "is_rising": False,
            "recommended_match_type": self._suggest_match_type(competition),
        }

    def _fallback_keywords(self, seed: str) -> List[Dict]:
        """Generate simulated keyword data for demo."""
        variants = [
            seed,
            f"best {seed}",
            f"{seed} for beginners",
            f"premium {seed}",
            f"affordable {seed}",
            f"{seed} review",
            f"buy {seed}",
        ]
        result = []
        for i, kw in enumerate(variants):
            volume = max(1000, 50000 - i * 7000)
            cpc = round(0.5 + i * 0.1, 2)
            competition = round(0.4 + i * 0.05, 2)
            result.append(self._build_keyword_entry(kw, 50 - i * 5, {
                "volume": volume, "cpc": cpc, "competition": competition
            }))
        return result

    def _suggest_match_type(self, competition: float) -> str:
        if competition >= 0.8:
            return "exact"
        elif competition >= 0.6:
            return "phrase"
        else:
            return "broad"

    def _analyze_keyword_set(self, keywords: List[Dict]) -> Dict:
        if not keywords:
            return {}
        volumes = [kw["monthly_search_volume"] for kw in keywords]
        rising = [kw for kw in keywords if kw.get("is_rising")]
        low_comp = [kw for kw in keywords if kw.get("competition_index", 1) < 0.5]

        return {
            "total_search_volume": sum(volumes),
            "avg_search_volume": round(sum(volumes) / len(volumes), 0),
            "rising_keywords": [kw["keyword"] for kw in rising[:5]],
            "low_competition_opportunities": [kw["keyword"] for kw in low_comp[:5]],
            "recommended_primary": keywords[0]["keyword"] if keywords else None,
            "recommended_secondary": [kw["keyword"] for kw in keywords[1:4]],
        }

    async def get_google_trends(
        self, keywords: List[str], timeframe: str = "today 12-m"
    ) -> Dict[str, Any]:
        """Fetch Google Trends interest over time."""
        try:
            pytrends = self._get_trends_client()
            kws = keywords[:5]  # pytrends limit
            pytrends.build_payload(kws, timeframe=timeframe)
            interest_df = pytrends.interest_over_time()

            result = {}
            for kw in kws:
                if kw in interest_df.columns:
                    series = interest_df[kw]
                    result[kw] = {
                        "current": int(series.iloc[-1]),
                        "avg": round(series.mean(), 1),
                        "max": int(series.max()),
                        "trend": "rising" if series.iloc[-1] > series.mean() else "declining",
                        "data_points": [
                            {"date": str(idx.date()), "value": int(val)}
                            for idx, val in series.items()
                        ][-52:],  # last 52 weeks
                    }
            return result
        except Exception as e:
            logger.warning(f"Google Trends failed: {e}")
            # Return simulated data
            return {
                kw: {
                    "current": 65,
                    "avg": 55,
                    "max": 100,
                    "trend": "rising",
                    "data_points": [{"date": f"2024-{m:02d}-01", "value": 40 + m * 3} for m in range(1, 13)],
                }
                for kw in keywords
            }
