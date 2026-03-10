# app/services/inventory_manager.py
"""
Inventory Management Service
Predicts stockouts, calculates safety stock, and generates restock alerts.
"""
import math
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

import numpy as np
from loguru import logger


class InventoryManagerService:

    # ─── Safety Stock Calculation ──────────────────────────────────────────

    @staticmethod
    def calculate_safety_stock(
        avg_daily_demand: float,
        demand_std: float,
        avg_lead_time_days: int,
        lead_time_std: float = 2.0,
        service_level: float = 0.95,
    ) -> Dict[str, Any]:
        """
        Calculate safety stock using statistical method.
        Safety Stock = Z × √(LT × σ²_demand + avg_demand² × σ²_LT)
        where Z is the service-level Z-score.
        """
        # Z-score for common service levels
        z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(service_level, 1.65)

        demand_variance = demand_std ** 2
        lt_variance = lead_time_std ** 2

        # Combined variability
        safety_stock = z * math.sqrt(
            avg_lead_time_days * demand_variance
            + (avg_daily_demand ** 2) * lt_variance
        )
        safety_stock = math.ceil(safety_stock)

        # Reorder Point = avg demand during lead time + safety stock
        reorder_point = math.ceil(avg_daily_demand * avg_lead_time_days + safety_stock)

        return {
            "safety_stock": safety_stock,
            "reorder_point": reorder_point,
            "avg_daily_demand": round(avg_daily_demand, 2),
            "lead_time_days": avg_lead_time_days,
            "service_level_pct": service_level * 100,
            "z_score": z,
            "formula_explanation": (
                f"Safety Stock = {z} × √({avg_lead_time_days} × {demand_std:.1f}² + "
                f"{avg_daily_demand:.1f}² × {lead_time_std:.1f}²) = {safety_stock}"
            ),
        }

    @staticmethod
    def calculate_reorder_quantity(
        avg_daily_demand: float,
        order_cost: float = 50.0,         # cost per purchase order
        holding_cost_per_unit_day: float = 0.05,
        review_period_days: int = 7,
    ) -> Dict[str, Any]:
        """
        Economic Order Quantity (EOQ) calculation.
        EOQ = √(2 × D × S / H)
        where D = annual demand, S = order cost, H = annual holding cost per unit.
        """
        annual_demand = avg_daily_demand * 365
        annual_holding_cost = holding_cost_per_unit_day * 365

        if annual_holding_cost <= 0:
            return {"eoq": int(annual_demand / 12), "error": "Invalid holding cost"}

        eoq = math.sqrt(2 * annual_demand * order_cost / annual_holding_cost)
        eoq = max(1, math.ceil(eoq))

        # Total annual cost at EOQ
        total_cost = (annual_demand / eoq * order_cost) + (eoq / 2 * annual_holding_cost)

        return {
            "eoq": eoq,
            "annual_demand": round(annual_demand, 0),
            "order_frequency_per_year": round(annual_demand / eoq, 1),
            "avg_days_between_orders": round(365 / (annual_demand / eoq), 0),
            "total_annual_inventory_cost": round(total_cost, 2),
        }

    # ─── Stockout Prediction ───────────────────────────────────────────────

    def predict_stockout(
        self,
        current_stock: int,
        inbound_stock: int,
        sales_history: List[Dict],
        lead_time_days: int = 30,
    ) -> Dict[str, Any]:
        """
        Predict when stockout will occur and when to reorder.
        """
        if not sales_history:
            return {"error": "No sales history available"}

        # Calculate average daily demand from last 30 days
        recent = sales_history[-30:]
        units = [d.get("units_sold", d.get("units", 0)) for d in recent]
        avg_daily = np.mean(units) if units else 1.0
        std_daily = np.std(units) if len(units) > 1 else avg_daily * 0.2

        available_stock = current_stock + inbound_stock

        # Days of stock remaining
        days_remaining = available_stock / avg_daily if avg_daily > 0 else 999

        # Predicted stockout date
        stockout_date = (datetime.utcnow() + timedelta(days=days_remaining)).strftime("%Y-%m-%d")
        reorder_date = (
            datetime.utcnow() + timedelta(days=max(0, days_remaining - lead_time_days))
        ).strftime("%Y-%m-%d")

        # Restock quantity recommendation (30-day supply + safety stock)
        safety = self.calculate_safety_stock(avg_daily, std_daily, lead_time_days)
        recommended_reorder = math.ceil(avg_daily * 45 + safety["safety_stock"])

        # Status
        if days_remaining <= 7:
            status = "critical"
            urgency = "🔴 CRITICAL"
        elif days_remaining <= 15:
            status = "low"
            urgency = "🟠 LOW"
        elif days_remaining <= 30:
            status = "warning"
            urgency = "🟡 WARNING"
        elif days_remaining > 180:
            status = "overstock"
            urgency = "🔵 OVERSTOCK"
        else:
            status = "normal"
            urgency = "🟢 NORMAL"

        return {
            "current_stock": current_stock,
            "inbound_stock": inbound_stock,
            "available_stock": available_stock,
            "avg_daily_demand": round(avg_daily, 2),
            "std_daily_demand": round(std_daily, 2),
            "days_of_stock_remaining": round(days_remaining, 1),
            "predicted_stockout_date": stockout_date,
            "recommended_reorder_date": reorder_date,
            "recommended_reorder_quantity": recommended_reorder,
            "safety_stock": safety["safety_stock"],
            "status": status,
            "urgency_label": urgency,
            "lead_time_days": lead_time_days,
        }

    # ─── Slow-moving / Dead Stock Detection ───────────────────────────────

    def detect_slow_movers(
        self,
        products: List[Dict],
        threshold_days: int = 60,
    ) -> List[Dict]:
        """
        Identify slow-moving or dead stock items.
        Items with inventory turnover > threshold_days are flagged.
        """
        slow_movers = []
        for product in products:
            current_stock = product.get("inventory", {}).get("current_stock", 0)
            sales_history = product.get("sales_history", [])

            if not sales_history or current_stock == 0:
                continue

            recent = sales_history[-30:]
            avg_daily = np.mean([d.get("units_sold", 0) for d in recent])

            if avg_daily <= 0:
                turnover_days = 999
            else:
                turnover_days = current_stock / avg_daily

            if turnover_days > threshold_days:
                excess_stock = int(current_stock - avg_daily * threshold_days)
                slow_movers.append({
                    "product_id": product.get("id"),
                    "product_title": product.get("title", "")[:80],
                    "current_stock": current_stock,
                    "avg_daily_sales": round(avg_daily, 2),
                    "turnover_days": round(turnover_days, 0),
                    "excess_stock": max(0, excess_stock),
                    "estimated_holding_cost": round(excess_stock * 0.05 * 30, 2),
                    "recommended_actions": self._slow_mover_actions(turnover_days, excess_stock),
                })

        return sorted(slow_movers, key=lambda x: x["turnover_days"], reverse=True)

    @staticmethod
    def _slow_mover_actions(turnover_days: float, excess_stock: int) -> List[str]:
        actions = []
        if turnover_days > 180:
            actions.append("🔴 Consider liquidation or donation to avoid long-term storage fees")
            actions.append("💰 Run 40-50% off promotion immediately")
        elif turnover_days > 90:
            actions.append("🟠 Launch clearance sale with 20-30% discount")
            actions.append("📣 Increase PPC advertising to boost visibility")
            actions.append("🎁 Create bundle with fast-moving product")
        else:
            actions.append("🟡 Monitor closely and run targeted promotions")
            actions.append("📊 Review pricing competitiveness")
        return actions

    # ─── Inventory Optimization ────────────────────────────────────────────

    def optimize_inventory_portfolio(self, products: List[Dict]) -> Dict[str, Any]:
        """
        ABC analysis for inventory prioritization.
        A: top 20% products = 80% revenue
        B: next 30% products = 15% revenue
        C: bottom 50% products = 5% revenue
        """
        product_revenues = []
        for p in products:
            revenue = sum(
                d.get("revenue", 0) for d in p.get("sales_history", [])[-30:]
            )
            product_revenues.append({"product": p, "revenue": revenue})

        product_revenues.sort(key=lambda x: x["revenue"], reverse=True)
        total_revenue = sum(item["revenue"] for item in product_revenues)

        cumulative = 0
        abc_results = {"A": [], "B": [], "C": []}

        for item in product_revenues:
            cumulative += item["revenue"]
            pct = cumulative / total_revenue if total_revenue else 0

            if pct <= 0.80:
                category = "A"
            elif pct <= 0.95:
                category = "B"
            else:
                category = "C"

            abc_results[category].append({
                "product_id": item["product"].get("id"),
                "title": item["product"].get("title", "")[:60],
                "monthly_revenue": round(item["revenue"], 2),
                "abc_category": category,
                "strategy": {
                    "A": "🚀 High priority: maintain max service level (99%)",
                    "B": "📊 Medium priority: standard replenishment (95%)",
                    "C": "🟡 Low priority: periodic review, minimize stock",
                }[category],
            })

        return {
            "total_products": len(product_revenues),
            "a_products": len(abc_results["A"]),
            "b_products": len(abc_results["B"]),
            "c_products": len(abc_results["C"]),
            "abc_breakdown": abc_results,
        }
