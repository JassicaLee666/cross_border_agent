"""
竞品价格监控服务
实时监控竞品价格、库存状态、评分变化
提供动态定价建议
"""
import asyncio
import random
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class PriceRecord:
    asin: str
    price: float
    currency: str
    seller_type: str      # FBA / FBM / AMZ
    prime: bool
    captured_at: datetime
    availability: str
    coupon: float = 0.0   # 折扣金额


@dataclass
class CompetitorProfile:
    asin: str
    title: str
    brand: str
    current_price: float
    price_history: List[PriceRecord] = field(default_factory=list)
    avg_price_30d: float = 0.0
    min_price_30d: float = 0.0
    max_price_30d: float = 0.0
    rating: float = 4.0
    review_count: int = 0
    bsr: int = 0
    monthly_sales_est: int = 0
    last_updated: Optional[datetime] = None


class PriceMonitor:
    """
    竞品价格监控系统
    - 定期爬取竞品价格
    - 识别降价/促销/清仓信号
    - 生成动态定价建议
    """

    def __init__(self, check_interval_hours: int = 4):
        self.check_interval_hours = check_interval_hours
        self._competitors: Dict[str, CompetitorProfile] = {}
        self._price_alerts: List[Dict] = []

    async def register_competitor(self, asin: str, our_asin: str) -> CompetitorProfile:
        """注册需要监控的竞品"""
        profile = await self._fetch_competitor_profile(asin)
        self._competitors[asin] = profile
        logger.info(f"Registered competitor: {asin} vs our {our_asin}")
        return profile

    async def _fetch_competitor_profile(self, asin: str) -> CompetitorProfile:
        """获取竞品详细档案（生产环境接入 SP-API）"""
        await asyncio.sleep(0.05)
        base_price = random.uniform(25, 150)
        history = [
            PriceRecord(
                asin=asin,
                price=round(base_price + random.gauss(0, 5), 2),
                currency="USD",
                seller_type=random.choice(["FBA", "FBA", "FBM", "AMZ"]),
                prime=True,
                captured_at=datetime.utcnow() - timedelta(days=30 - i),
                availability="In Stock",
                coupon=random.choice([0, 0, 0, 5, 10])
            )
            for i in range(30)
        ]
        prices = [r.price for r in history]
        return CompetitorProfile(
            asin=asin,
            title=f"Competitor Product {asin[-4:]}",
            brand=f"Brand_{asin[:3].upper()}",
            current_price=round(base_price, 2),
            price_history=history,
            avg_price_30d=round(sum(prices) / len(prices), 2),
            min_price_30d=round(min(prices), 2),
            max_price_30d=round(max(prices), 2),
            rating=round(random.uniform(3.8, 4.9), 1),
            review_count=random.randint(200, 8000),
            bsr=random.randint(500, 20000),
            monthly_sales_est=random.randint(200, 3000),
            last_updated=datetime.utcnow()
        )

    async def check_price_changes(self) -> List[Dict]:
        """检查所有竞品价格变化"""
        alerts = []
        for asin, profile in self._competitors.items():
            new_price = await self._get_current_price(asin)
            if new_price is None:
                continue
            old_price = profile.current_price
            change_pct = (new_price - old_price) / old_price * 100 if old_price > 0 else 0

            if abs(change_pct) >= 5:  # 5% 以上变化触发预警
                alert = {
                    "asin": asin,
                    "old_price": old_price,
                    "new_price": new_price,
                    "change_pct": round(change_pct, 1),
                    "alert_type": "price_drop" if change_pct < 0 else "price_increase",
                    "timestamp": datetime.utcnow().isoformat(),
                    "recommendation": self._generate_pricing_recommendation(profile, new_price, change_pct)
                }
                alerts.append(alert)
                profile.current_price = new_price
                logger.warning(f"Price alert: {asin} {change_pct:+.1f}%")

        self._price_alerts.extend(alerts)
        return alerts

    async def _get_current_price(self, asin: str) -> Optional[float]:
        """获取最新价格"""
        await asyncio.sleep(0.02)
        profile = self._competitors.get(asin)
        if not profile:
            return None
        # 模拟价格变化：90% 概率无变化，10% 有变化
        if random.random() < 0.1:
            change = random.uniform(-0.15, 0.15)
            return round(profile.current_price * (1 + change), 2)
        return profile.current_price

    def _generate_pricing_recommendation(
        self, profile: CompetitorProfile, new_price: float, change_pct: float
    ) -> Dict:
        """生成定价建议"""
        if change_pct < -10:
            return {
                "action": "monitor",
                "reason": f"竞品大幅降价{abs(change_pct):.1f}%，可能是促销或清仓，建议观察3天再跟进",
                "suggested_price": None
            }
        elif change_pct < -5:
            return {
                "action": "slight_decrease",
                "reason": f"竞品小幅降价，建议适当跟进维持竞争力",
                "suggested_price": round(new_price * 1.02, 2)
            }
        elif change_pct > 5:
            return {
                "action": "hold_or_increase",
                "reason": f"竞品涨价{change_pct:.1f}%，可考虑维持当前价格或小幅提价提升利润",
                "suggested_price": round(new_price * 0.98, 2)
            }
        return {"action": "no_change", "reason": "价格变化在正常范围内", "suggested_price": None}

    def get_market_price_analysis(self, asins: List[str]) -> Dict:
        """获取竞品价格分析报告"""
        profiles = [self._competitors.get(a) for a in asins if a in self._competitors]
        if not profiles:
            return {}
        prices = [p.current_price for p in profiles]
        return {
            "competitor_count": len(profiles),
            "price_range": {"min": min(prices), "max": max(prices), "avg": round(sum(prices) / len(prices), 2)},
            "price_distribution": self._get_price_distribution(prices),
            "market_leader": max(profiles, key=lambda p: p.monthly_sales_est).asin if profiles else None,
            "price_leader": min(profiles, key=lambda p: p.current_price).asin if profiles else None,
            "competitors": [
                {
                    "asin": p.asin,
                    "title": p.title,
                    "price": p.current_price,
                    "rating": p.rating,
                    "reviews": p.review_count,
                    "est_sales": p.monthly_sales_est,
                    "bsr": p.bsr
                }
                for p in sorted(profiles, key=lambda p: p.monthly_sales_est, reverse=True)[:10]
            ]
        }

    def _get_price_distribution(self, prices: List[float]) -> Dict:
        """价格分布统计"""
        if not prices:
            return {}
        sorted_prices = sorted(prices)
        n = len(sorted_prices)
        return {
            "p25": sorted_prices[int(n * 0.25)],
            "p50": sorted_prices[int(n * 0.50)],
            "p75": sorted_prices[int(n * 0.75)],
            "std_dev": round((sum((p - sum(prices)/n)**2 for p in prices) / n) ** 0.5, 2)
        }

    def get_dynamic_pricing_suggestion(
        self, our_price: float, our_cost: float, market_analysis: Dict
    ) -> Dict:
        """
        动态定价建议
        综合竞品价格、利润目标、市场地位
        """
        avg_price = market_analysis.get("price_range", {}).get("avg", our_price)
        min_price = market_analysis.get("price_range", {}).get("min", our_price * 0.8)
        profit_floor = our_cost * 1.2  # 最低20%毛利

        # 定价策略矩阵
        if our_price < avg_price * 0.85:
            strategy = "penetration"
            suggested = max(profit_floor, avg_price * 0.9)
            reason = "当前价格偏低，可适当提价提升利润"
        elif our_price > avg_price * 1.15:
            strategy = "premium"
            suggested = avg_price * 1.1
            reason = "价格偏高于市场均价，可能影响转化，建议适度调低"
        else:
            strategy = "competitive"
            suggested = our_price
            reason = "定价处于合理区间，维持现价"

        return {
            "current_price": our_price,
            "suggested_price": round(max(profit_floor, suggested), 2),
            "strategy": strategy,
            "reason": reason,
            "profit_margin": round((suggested - our_cost) / suggested * 100, 1),
            "market_avg": avg_price,
            "competitiveness": "high" if our_price <= avg_price else "low"
        }
