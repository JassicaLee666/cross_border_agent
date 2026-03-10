"""
市场趋势分析服务
使用 Google Trends、Amazon BSR 历史、社交媒体数据等
预测品类趋势与商品需求周期
"""
import math
import random
import asyncio
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class TrendPoint:
    date: str
    value: float
    normalized: float  # 0-100


@dataclass
class TrendAnalysis:
    keyword: str
    current_score: float          # 当前趋势强度 0-100
    momentum: float               # 趋势加速度 -1 to 1
    seasonality_index: float      # 季节性指数
    yoy_growth: float             # 同比增长率
    predicted_peak: str           # 预测高峰期
    trend_category: str           # rising / stable / declining / seasonal
    confidence: float             # 预测置信度
    data_points: List[TrendPoint]


class TrendPredictor:
    """
    市场趋势预测器
    整合多维度数据：Google Trends、Amazon BSR、社媒讨论量
    使用时间序列分析 + 季节性分解
    """

    SEASONAL_PATTERNS = {
        "holiday_gifts": {1: 0.6, 2: 0.4, 3: 0.5, 4: 0.5, 5: 0.6, 6: 0.7,
                         7: 0.7, 8: 0.8, 9: 0.9, 10: 1.0, 11: 1.5, 12: 1.8},
        "summer_outdoor": {1: 0.3, 2: 0.4, 3: 0.6, 4: 0.8, 5: 1.0, 6: 1.3,
                           7: 1.5, 8: 1.4, 9: 1.1, 10: 0.7, 11: 0.4, 12: 0.3},
        "back_to_school": {1: 0.5, 2: 0.5, 3: 0.6, 4: 0.6, 5: 0.7, 6: 0.8,
                           7: 1.0, 8: 1.8, 9: 1.5, 10: 0.8, 11: 0.7, 12: 0.6},
        "electronics": {1: 1.1, 2: 0.9, 3: 0.8, 4: 0.8, 5: 0.9, 6: 0.9,
                        7: 0.9, 8: 1.0, 9: 1.0, 10: 1.1, 11: 1.4, 12: 1.6},
        "general": {m: 1.0 for m in range(1, 13)},
    }

    def __init__(self):
        self._trend_cache: Dict[str, TrendAnalysis] = {}

    async def analyze_trend(self, keyword: str, category: str = "general") -> TrendAnalysis:
        """分析关键词趋势"""
        cache_key = f"{keyword}_{category}"
        if cache_key in self._trend_cache:
            return self._trend_cache[cache_key]

        # 获取历史数据（生产环境：接入 Google Trends API / SerpAPI）
        historical = await self._fetch_trend_data(keyword, weeks=52)

        # 趋势分解
        trend_component = self._extract_trend(historical)
        seasonal_component = self._extract_seasonality(historical, category)
        current_score = historical[-1].value if historical else 50.0
        momentum = self._calculate_momentum(historical)
        yoy_growth = self._calculate_yoy_growth(historical)
        predicted_peak = self._predict_peak(keyword, category)
        trend_category = self._classify_trend(momentum, yoy_growth, seasonal_component)
        confidence = self._calculate_confidence(historical, trend_component)

        analysis = TrendAnalysis(
            keyword=keyword,
            current_score=current_score,
            momentum=momentum,
            seasonality_index=seasonal_component,
            yoy_growth=yoy_growth,
            predicted_peak=predicted_peak,
            trend_category=trend_category,
            confidence=confidence,
            data_points=historical[-12:]  # 最近12周
        )
        self._trend_cache[cache_key] = analysis
        return analysis

    async def _fetch_trend_data(self, keyword: str, weeks: int = 52) -> List[TrendPoint]:
        """
        获取趋势历史数据
        生产环境：调用 pytrends 或 SerpAPI Google Trends
        """
        await asyncio.sleep(0.05)  # 模拟网络延迟

        base_score = random.uniform(30, 80)
        noise_level = random.uniform(5, 15)
        trend_slope = random.uniform(-0.3, 0.8)
        points = []

        for i in range(weeks):
            date = (datetime.utcnow() - timedelta(weeks=weeks - i)).strftime('%Y-%m-%d')
            # 生成带趋势、季节性和噪声的时间序列
            trend_val = base_score + trend_slope * i
            seasonal_amp = random.uniform(0, 15)
            seasonal_val = seasonal_amp * math.sin(2 * math.pi * i / 52)
            noise = random.gauss(0, noise_level)
            value = max(0, min(100, trend_val + seasonal_val + noise))
            points.append(TrendPoint(
                date=date,
                value=round(value, 1),
                normalized=round(value, 1)
            ))
        return points

    def _extract_trend(self, data: List[TrendPoint]) -> List[float]:
        """简单移动平均趋势提取"""
        window = 4
        values = [p.value for p in data]
        trend = []
        for i in range(len(values)):
            start = max(0, i - window // 2)
            end = min(len(values), i + window // 2 + 1)
            trend.append(sum(values[start:end]) / (end - start))
        return trend

    def _extract_seasonality(self, data: List[TrendPoint], category: str) -> float:
        """计算当月季节性系数"""
        pattern = self.SEASONAL_PATTERNS.get(category, self.SEASONAL_PATTERNS["general"])
        current_month = datetime.utcnow().month
        return pattern[current_month]

    def _calculate_momentum(self, data: List[TrendPoint]) -> float:
        """计算近4周 vs 前4周的趋势动量"""
        if len(data) < 8:
            return 0.0
        recent = sum(p.value for p in data[-4:]) / 4
        previous = sum(p.value for p in data[-8:-4]) / 4
        if previous == 0:
            return 0.0
        return round((recent - previous) / previous, 3)

    def _calculate_yoy_growth(self, data: List[TrendPoint]) -> float:
        """同比增长率"""
        if len(data) < 52:
            return 0.0
        current_4w = sum(p.value for p in data[-4:]) / 4
        last_year_4w = sum(p.value for p in data[-56:-52]) / 4 if len(data) >= 56 else sum(p.value for p in data[:4]) / 4
        if last_year_4w == 0:
            return 0.0
        return round((current_4w - last_year_4w) / last_year_4w * 100, 1)

    def _predict_peak(self, keyword: str, category: str) -> str:
        """预测高峰期"""
        pattern = self.SEASONAL_PATTERNS.get(category, self.SEASONAL_PATTERNS["general"])
        peak_month = max(pattern, key=pattern.get)
        now = datetime.utcnow()
        if peak_month >= now.month:
            peak_date = datetime(now.year, peak_month, 1)
        else:
            peak_date = datetime(now.year + 1, peak_month, 1)
        return peak_date.strftime('%Y年%m月')

    def _classify_trend(self, momentum: float, yoy_growth: float, seasonality: float) -> str:
        """趋势分类"""
        if momentum > 0.15 or yoy_growth > 20:
            return "rising"
        elif momentum < -0.15 or yoy_growth < -20:
            return "declining"
        elif seasonality > 1.3 or seasonality < 0.7:
            return "seasonal"
        else:
            return "stable"

    def _calculate_confidence(self, data: List[TrendPoint], trend: List[float]) -> float:
        """基于R²计算预测置信度"""
        if not data or not trend:
            return 0.5
        residuals = [(data[i].value - trend[i]) ** 2 for i in range(len(data))]
        mean = sum(p.value for p in data) / len(data)
        total_var = sum((p.value - mean) ** 2 for p in data)
        if total_var == 0:
            return 0.5
        r_squared = 1 - sum(residuals) / total_var
        return round(max(0.3, min(0.98, r_squared + 0.3)), 2)

    async def batch_analyze(self, keywords: List[str], category: str = "general") -> List[TrendAnalysis]:
        """批量分析多个关键词"""
        tasks = [self.analyze_trend(kw, category) for kw in keywords]
        return await asyncio.gather(*tasks)

    def get_opportunity_score(self, analysis: TrendAnalysis) -> float:
        """
        综合机会评分 (0-100)
        rising + high confidence + low competition = high score
        """
        trend_score = {"rising": 90, "stable": 60, "seasonal": 70, "declining": 20}.get(
            analysis.trend_category, 50)
        momentum_bonus = min(30, analysis.momentum * 100)
        yoy_bonus = min(20, analysis.yoy_growth / 5)
        seasonal_bonus = (analysis.seasonality_index - 1.0) * 20
        raw_score = trend_score + momentum_bonus + yoy_bonus + seasonal_bonus
        weighted = raw_score * analysis.confidence
        return round(max(0, min(100, weighted)), 1)

    async def get_category_heatmap(self, categories: List[str]) -> Dict[str, Dict]:
        """获取品类热度热力图数据"""
        result = {}
        for cat in categories:
            months = list(range(1, 13))
            pattern = self.SEASONAL_PATTERNS.get(cat, self.SEASONAL_PATTERNS["general"])
            result[cat] = {
                "monthly_index": {str(m): pattern[m] for m in months},
                "avg_score": round(sum(pattern.values()) / len(pattern), 2),
                "peak_month": max(pattern, key=pattern.get),
                "volatility": round(max(pattern.values()) - min(pattern.values()), 2),
            }
        return result


# 模块测试
if __name__ == "__main__":
    async def test():
        predictor = TrendPredictor()
        keywords = ["wireless headphones", "smart home devices", "yoga mat"]
        analyses = await predictor.batch_analyze(keywords, "electronics")
        for a in analyses:
            score = predictor.get_opportunity_score(a)
            print(f"\n📊 {a.keyword}")
            print(f"   趋势: {a.trend_category} | 动量: {a.momentum:+.3f}")
            print(f"   同比: {a.yoy_growth:+.1f}% | 高峰: {a.predicted_peak}")
            print(f"   机会评分: {score}/100 | 置信度: {a.confidence:.0%}")

    asyncio.run(test())
