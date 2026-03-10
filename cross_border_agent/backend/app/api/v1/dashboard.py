# app/api/v1/dashboard.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any, List
import asyncio
import json
import random
from datetime import datetime, timedelta

router = APIRouter(prefix="/dashboard", tags=["BI Dashboard"])

# ─── WebSocket Connection Manager ────────────────────────────────────────────
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        disconnected = []
        for ws in self.active_connections:
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self.disconnect(ws)

manager = ConnectionManager()

# ─── REST Endpoints ──────────────────────────────────────────────────────────

@router.get("/summary", summary="Dashboard summary metrics")
async def get_dashboard_summary():
    """
    Get main dashboard KPIs:
    - Total revenue, orders, profit
    - Top products
    - Alert counts
    - Performance trends
    """
    now = datetime.utcnow()
    return {
        "success": True,
        "data": {
            "generated_at": now.isoformat(),
            "kpis": {
                "total_revenue_30d": 124850.00,
                "total_orders_30d": 4231,
                "avg_profit_margin": 24.8,
                "total_ad_spend_30d": 8420.00,
                "overall_acos": 16.7,
                "overall_roas": 5.99,
                "inventory_health_score": 82.0,
                "active_products": 47,
            },
            "alerts": {
                "low_stock": 3,
                "negative_reviews": 5,
                "high_acos_campaigns": 2,
                "slow_movers": 8,
            },
            "top_products": [
                {"rank": 1, "title": "Premium Wireless Earbuds", "revenue": 32400, "orders": 1080, "margin": 28.5},
                {"rank": 2, "title": "Yoga Mat Extra Thick", "revenue": 18900, "orders": 630, "margin": 32.1},
                {"rank": 3, "title": "USB-C Hub 7-Port", "revenue": 15300, "orders": 510, "margin": 22.4},
            ],
            "revenue_trend": [
                {"date": (now - timedelta(days=30 - i)).strftime("%Y-%m-%d"),
                 "revenue": round(3000 + random.uniform(-500, 1500), 2),
                 "orders": random.randint(100, 200)}
                for i in range(30)
            ],
        },
    }

@router.get("/products-performance", summary="Products performance table")
async def get_products_performance():
    """Get performance metrics for all active products."""
    products = [
        {
            "id": f"prod-{i:03d}",
            "title": f"Product {i}",
            "asin": f"B0TEST{i:04d}",
            "revenue_30d": round(random.uniform(500, 35000), 2),
            "orders_30d": random.randint(20, 1200),
            "profit_margin": round(random.uniform(15, 40), 1),
            "acos": round(random.uniform(10, 35), 1),
            "stock_days": random.randint(5, 120),
            "rating": round(random.uniform(3.5, 5.0), 1),
            "reviews": random.randint(50, 5000),
            "trend": random.choice(["rising", "stable", "declining"]),
        }
        for i in range(1, 48)
    ]
    products.sort(key=lambda x: x["revenue_30d"], reverse=True)
    return {"success": True, "data": products, "total": len(products)}

@router.get("/ad-performance", summary="Advertising performance metrics")
async def get_ad_performance():
    """Get advertising metrics across all campaigns."""
    campaigns = [
        {
            "campaign_name": f"Campaign {i}",
            "type": random.choice(["Sponsored Product", "Sponsored Brand"]),
            "spend": round(random.uniform(100, 2000), 2),
            "sales": round(random.uniform(500, 10000), 2),
            "acos": round(random.uniform(10, 40), 1),
            "roas": round(random.uniform(2, 8), 2),
            "impressions": random.randint(10000, 200000),
            "clicks": random.randint(200, 5000),
            "ctr": round(random.uniform(0.1, 3.0), 2),
            "orders": random.randint(10, 300),
            "status": random.choice(["active", "active", "active", "paused"]),
        }
        for i in range(1, 16)
    ]
    total_spend = sum(c["spend"] for c in campaigns)
    total_sales = sum(c["sales"] for c in campaigns)
    return {
        "success": True,
        "data": {
            "campaigns": campaigns,
            "totals": {
                "total_spend": round(total_spend, 2),
                "total_sales": round(total_sales, 2),
                "overall_acos": round(total_spend / total_sales * 100, 1) if total_sales else 0,
                "overall_roas": round(total_sales / total_spend, 2) if total_spend else 0,
            },
        },
    }

@router.get("/inventory-status", summary="Inventory status overview")
async def get_inventory_status():
    """Get current inventory status across all products."""
    statuses = ["normal", "normal", "normal", "low", "warning", "critical", "overstock"]
    products = [
        {
            "product_title": f"Product {i}",
            "current_stock": random.randint(5, 500),
            "days_remaining": round(random.uniform(3, 180), 1),
            "avg_daily_sales": round(random.uniform(1, 50), 1),
            "status": random.choice(statuses),
            "reorder_date": (datetime.utcnow() + timedelta(days=random.randint(-5, 60))).strftime("%Y-%m-%d"),
        }
        for i in range(1, 48)
    ]
    status_counts = {}
    for p in products:
        s = p["status"]
        status_counts[s] = status_counts.get(s, 0) + 1
    return {
        "success": True,
        "data": {"products": products, "status_summary": status_counts},
    }

# ─── WebSocket for Real-time Updates ─────────────────────────────────────────

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time dashboard updates.
    Pushes data every 30 seconds.
    """
    await manager.connect(websocket)
    try:
        while True:
            # Send real-time update
            update = {
                "type": "dashboard_update",
                "timestamp": datetime.utcnow().isoformat(),
                "data": {
                    "current_orders": random.randint(150, 250),
                    "current_revenue": round(random.uniform(4000, 6000), 2),
                    "active_sessions": random.randint(80, 200),
                    "alerts": random.randint(0, 5),
                },
            }
            await websocket.send_json(update)
            await asyncio.sleep(30)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
