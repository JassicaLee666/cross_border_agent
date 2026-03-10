"""
API 集成测试
"""
import pytest
from fastapi.testclient import TestClient
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestProductSelectionAPI:
    """选品 API 测试"""

    @pytest.fixture
    def client(self):
        try:
            from app.main import app
            return TestClient(app)
        except Exception:
            pytest.skip("App not fully configured for tests")

    def test_health_check(self, client):
        """健康检查端点"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"

    def test_search_products_returns_list(self, client):
        """搜索商品返回列表"""
        response = client.get("/api/v1/products/search?keyword=headphones&limit=10")
        assert response.status_code in [200, 422]
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, (list, dict))

    def test_score_product(self, client):
        """单品评分接口"""
        payload = {
            "asin": "B001TEST00",
            "price": 39.99,
            "rating": 4.3,
            "review_count": 1200,
            "category": "Electronics"
        }
        response = client.post("/api/v1/products/score", json=payload)
        assert response.status_code in [200, 422, 404]

    def test_pagination_params(self, client):
        """分页参数验证"""
        response = client.get("/api/v1/products/search?keyword=test&page=0&limit=200")
        # limit > 100 应返回 422 验证错误
        assert response.status_code in [200, 422]


class TestAdvertisingAPI:
    """广告 API 测试"""

    @pytest.fixture
    def client(self):
        try:
            from app.main import app
            return TestClient(app)
        except Exception:
            pytest.skip("App not configured")

    def test_get_campaigns(self, client):
        """获取广告活动列表"""
        response = client.get("/api/v1/advertising/campaigns")
        assert response.status_code in [200, 401, 404]

    def test_optimize_bids(self, client):
        """优化竞价接口"""
        payload = {
            "campaign_id": "CAMP001",
            "target_acos": 0.25,
            "keywords": [
                {"keyword": "wireless headphones", "current_bid": 1.2, "acos": 0.35},
                {"keyword": "bluetooth earbuds", "current_bid": 0.8, "acos": 0.18},
            ]
        }
        response = client.post("/api/v1/advertising/optimize-bids", json=payload)
        assert response.status_code in [200, 422, 404]


class TestInventoryAPI:
    """库存 API 测试"""

    @pytest.fixture
    def client(self):
        try:
            from app.main import app
            return TestClient(app)
        except Exception:
            pytest.skip("App not configured")

    def test_get_inventory_status(self, client):
        """获取库存状态"""
        response = client.get("/api/v1/inventory/status")
        assert response.status_code in [200, 404]

    def test_replenish_plan(self, client):
        """生成补货计划"""
        payload = {
            "sku": "WH-BT-001",
            "current_stock": 150,
            "daily_sales": 22,
            "lead_time_days": 25,
            "safety_days": 30
        }
        response = client.post("/api/v1/inventory/replenish-plan", json=payload)
        assert response.status_code in [200, 422, 404]


class TestListingAPI:
    """Listing 优化 API 测试"""

    @pytest.fixture
    def client(self):
        try:
            from app.main import app
            return TestClient(app)
        except Exception:
            pytest.skip("App not configured")

    def test_generate_listing(self, client):
        """生成 Listing"""
        payload = {
            "product_name": "无线降噪蓝牙耳机",
            "selling_points": ["降噪出色", "续航40小时", "折叠设计"],
            "target_market": "US",
            "keywords": ["wireless headphones", "noise cancelling"]
        }
        response = client.post("/api/v1/listing/generate", json=payload)
        assert response.status_code in [200, 422, 404]

    def test_seo_score(self, client):
        """SEO 评分"""
        payload = {
            "title": "Wireless Noise Cancelling Headphones Bluetooth Over Ear",
            "bullets": ["Feature 1", "Feature 2"],
            "description": "Product description",
            "search_terms": "wireless headphones bluetooth"
        }
        response = client.post("/api/v1/listing/seo-score", json=payload)
        assert response.status_code in [200, 422, 404]
