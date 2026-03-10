"""
单元测试：选品评分模块
"""
import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.product_scorer import ProductScorer


class TestProductScorer:
    """选品评分器测试"""

    def setup_method(self):
        self.scorer = ProductScorer()

    def test_score_range(self):
        """评分范围应在 0-100 之间"""
        product = {
            "asin": "B001TEST00",
            "price": 35.99,
            "rating": 4.3,
            "review_count": 1200,
            "bsr": 2500,
            "monthly_sales": 800,
            "category": "Electronics",
            "weight_kg": 0.5,
            "dimensions_cm": [15, 10, 5],
            "competition_count": 150,
            "patent_risk": False,
        }
        score = self.scorer.calculate_score(product)
        assert 0 <= score['total_score'] <= 100, f"Score {score['total_score']} out of range"

    def test_high_rating_boosts_score(self):
        """高评分产品应获得更高评分"""
        base = {"asin": "B001", "price": 40, "review_count": 500, "bsr": 3000,
                "monthly_sales": 600, "category": "Electronics", "competition_count": 100}
        high_rated = {**base, "rating": 4.8}
        low_rated = {**base, "rating": 3.2}

        high_score = self.scorer.calculate_score(high_rated)['total_score']
        low_score = self.scorer.calculate_score(low_rated)['total_score']
        assert high_score > low_score, "Higher rating should yield higher score"

    def test_profit_margin_calculation(self):
        """利润率计算测试"""
        result = self.scorer.calculate_profit_margin(
            selling_price=49.99,
            cogs=15.0,
            fba_fee=8.5,
            referral_pct=0.15,
            ad_spend_pct=0.10
        )
        assert 'gross_margin' in result
        assert 'net_margin' in result
        assert result['net_margin'] < result['gross_margin']
        assert 0 < result['gross_margin'] < 1

    def test_competition_analysis(self):
        """竞争分析测试"""
        competitors = [
            {"asin": f"B{i:09d}", "price": 30 + i * 2, "rating": 4.0 + i * 0.1,
             "review_count": 500 * i, "monthly_sales": 200 * i}
            for i in range(1, 11)
        ]
        analysis = self.scorer.analyze_competition(competitors)
        assert 'market_leader_share' in analysis
        assert 'avg_price' in analysis
        assert 'entry_difficulty' in analysis

    def test_empty_product_handles_gracefully(self):
        """空产品数据应优雅处理"""
        result = self.scorer.calculate_score({})
        assert result is not None
        assert 'total_score' in result

    def test_batch_scoring(self):
        """批量评分测试"""
        products = [
            {"asin": f"B{i:09d}", "price": 25 + i * 5, "rating": 3.5 + i * 0.1,
             "review_count": 100 * i, "bsr": 5000 - i * 100, "monthly_sales": 300 + i * 50}
            for i in range(1, 6)
        ]
        results = self.scorer.batch_score(products)
        assert len(results) == len(products)
        # 确保结果已排序（高分在前）
        scores = [r['total_score'] for r in results]
        assert scores == sorted(scores, reverse=True)


class TestProfitCalculator:
    """利润计算器测试"""

    def setup_method(self):
        try:
            from app.services.profit_calculator import ProfitCalculator
            self.calc = ProfitCalculator()
        except ImportError:
            self.calc = None

    def test_fba_fee_by_size(self):
        """FBA 费用按尺寸分类"""
        if self.calc is None:
            pytest.skip("ProfitCalculator not available")
        # 小件商品
        small_fee = self.calc.calculate_fba_fee(
            weight_kg=0.3, dimensions_cm=[10, 8, 4], category="general"
        )
        # 大件商品
        large_fee = self.calc.calculate_fba_fee(
            weight_kg=5.0, dimensions_cm=[40, 30, 20], category="general"
        )
        assert large_fee > small_fee

    def test_roi_calculation(self):
        """ROI 计算"""
        if self.calc is None:
            pytest.skip("ProfitCalculator not available")
        roi = self.calc.calculate_roi(
            investment=10000,
            monthly_revenue=15000,
            monthly_cost=11000,
            months=6
        )
        assert 'roi_pct' in roi
        assert 'payback_months' in roi


class TestTrendPredictor:
    """趋势预测器测试"""

    @pytest.mark.asyncio
    async def test_analyze_returns_analysis(self):
        """趋势分析应返回有效结果"""
        from app.services.market_trend_service import TrendPredictor
        predictor = TrendPredictor()
        result = await predictor.analyze_trend("wireless headphones", "electronics")
        assert result.keyword == "wireless headphones"
        assert 0 <= result.current_score <= 100
        assert result.trend_category in ["rising", "stable", "declining", "seasonal"]
        assert 0 <= result.confidence <= 1

    @pytest.mark.asyncio
    async def test_opportunity_score_range(self):
        """机会评分应在 0-100 之间"""
        from app.services.market_trend_service import TrendPredictor
        predictor = TrendPredictor()
        analysis = await predictor.analyze_trend("test keyword")
        score = predictor.get_opportunity_score(analysis)
        assert 0 <= score <= 100

    @pytest.mark.asyncio
    async def test_batch_analyze(self):
        """批量分析测试"""
        from app.services.market_trend_service import TrendPredictor
        predictor = TrendPredictor()
        keywords = ["yoga mat", "water bottle", "phone case"]
        results = await predictor.batch_analyze(keywords)
        assert len(results) == len(keywords)


class TestPriceMonitor:
    """价格监控测试"""

    @pytest.mark.asyncio
    async def test_register_competitor(self):
        """注册竞品测试"""
        from app.services.price_monitor import PriceMonitor
        monitor = PriceMonitor()
        profile = await monitor.register_competitor("B001TEST00", "B002TEST00")
        assert profile.asin == "B001TEST00"
        assert profile.current_price > 0
        assert len(profile.price_history) == 30

    def test_dynamic_pricing_suggestion(self):
        """动态定价建议测试"""
        from app.services.price_monitor import PriceMonitor
        monitor = PriceMonitor()
        suggestion = monitor.get_dynamic_pricing_suggestion(
            our_price=45.0,
            our_cost=18.0,
            market_analysis={"price_range": {"avg": 42.0, "min": 28.0, "max": 65.0}}
        )
        assert 'suggested_price' in suggestion
        assert 'strategy' in suggestion
        assert suggestion['suggested_price'] >= 18.0 * 1.2  # 最低利润保障
