# app/services/supplier_evaluator.py
"""
Supplier Evaluation Service
Scores and ranks suppliers across 4 dimensions.
"""
from typing import Dict, Any, List
from loguru import logger


SUPPLIER_WEIGHTS = {
    "price": 0.35,
    "quality": 0.30,
    "delivery": 0.20,
    "service": 0.15,
}

LOGISTICS_MODES = {
    "express": {
        "base_rate_per_kg": 12.0,
        "min_weight_kg": 0,
        "transit_days": (3, 7),
        "suitable_for": "urgent, small volume",
        "carriers": ["DHL", "FedEx", "UPS"],
    },
    "air": {
        "base_rate_per_kg": 5.5,
        "min_weight_kg": 10,
        "transit_days": (7, 14),
        "suitable_for": "high-value, time-sensitive",
        "carriers": ["Air China Cargo", "Cathay Pacific Cargo"],
    },
    "rail": {
        "base_rate_per_kg": 1.8,
        "min_weight_kg": 100,
        "transit_days": (18, 25),
        "suitable_for": "EU market, medium volume",
        "carriers": ["China-Europe Rail", "COSCO Rail"],
    },
    "sea_lcl": {
        "base_rate_per_cbm": 120.0,
        "min_weight_kg": 50,
        "transit_days": (25, 40),
        "suitable_for": "small volume, cost-sensitive",
        "carriers": ["COSCO", "MSC", "Maersk"],
    },
    "sea_fcl": {
        "base_rate_per_20ft": 1800.0,
        "base_rate_per_40ft": 2800.0,
        "min_weight_kg": 5000,
        "transit_days": (25, 40),
        "suitable_for": "large volume, best unit cost",
        "carriers": ["COSCO", "MSC", "Evergreen"],
    },
}


class SupplierEvaluatorService:

    def evaluate_supplier(self, supplier_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a supplier across 4 dimensions and return composite score.
        """
        price_score = self._score_price(supplier_data)
        quality_score = self._score_quality(supplier_data)
        delivery_score = self._score_delivery(supplier_data)
        service_score = self._score_service(supplier_data)

        composite = round(
            price_score * SUPPLIER_WEIGHTS["price"]
            + quality_score * SUPPLIER_WEIGHTS["quality"]
            + delivery_score * SUPPLIER_WEIGHTS["delivery"]
            + service_score * SUPPLIER_WEIGHTS["service"],
            1,
        )

        tier = self._assign_tier(composite)

        return {
            "supplier_id": supplier_data.get("id"),
            "supplier_name": supplier_data.get("name"),
            "scores": {
                "price": round(price_score, 1),
                "quality": round(quality_score, 1),
                "delivery": round(delivery_score, 1),
                "service": round(service_score, 1),
                "composite": composite,
            },
            "tier": tier,
            "tier_label": {"gold": "🥇 Gold", "silver": "🥈 Silver", "bronze": "🥉 Bronze", "blacklisted": "⛔ Blacklisted"}[tier],
            "strengths": self._identify_strengths(price_score, quality_score, delivery_score, service_score),
            "weaknesses": self._identify_weaknesses(price_score, quality_score, delivery_score, service_score),
            "recommendation": self._generate_recommendation(composite, tier, supplier_data),
        }

    def _score_price(self, data: Dict) -> float:
        """Score based on price competitiveness. 0-100."""
        # Use price relative to market average
        market_avg = data.get("market_avg_price", data.get("unit_price", 10))
        unit_price = data.get("unit_price", market_avg)

        if market_avg <= 0:
            return 50.0

        ratio = unit_price / market_avg
        if ratio <= 0.80:
            return 100.0
        elif ratio <= 0.90:
            return 80.0
        elif ratio <= 1.00:
            return 65.0
        elif ratio <= 1.10:
            return 40.0
        elif ratio <= 1.20:
            return 20.0
        else:
            return 5.0

    def _score_quality(self, data: Dict) -> float:
        """Score based on quality metrics. 0-100."""
        score = 0.0

        # Defect rate (0-40 pts)
        defect_rate = data.get("defect_rate_pct", 2.0)
        if defect_rate <= 0.5:
            score += 40
        elif defect_rate <= 1.0:
            score += 30
        elif defect_rate <= 2.0:
            score += 20
        elif defect_rate <= 5.0:
            score += 10
        else:
            score += 0

        # Certifications (0-30 pts)
        certs = data.get("certifications", [])
        score += min(30, len(certs) * 10)

        # Customer rating (0-30 pts)
        rating = data.get("platform_rating", 0.0)
        score += min(30, rating / 5.0 * 30)

        return min(100, score)

    def _score_delivery(self, data: Dict) -> float:
        """Score based on delivery performance. 0-100."""
        score = 0.0

        # On-time delivery rate (0-50 pts)
        otd = data.get("on_time_delivery_rate_pct", 90)
        score += otd * 0.5

        # Lead time (0-30 pts)
        lead_days = data.get("lead_time_days", 45)
        if lead_days <= 7:
            score += 30
        elif lead_days <= 14:
            score += 22
        elif lead_days <= 21:
            score += 15
        elif lead_days <= 30:
            score += 10
        elif lead_days <= 45:
            score += 5
        else:
            score += 0

        # Tracking capability (0-20 pts)
        if data.get("has_tracking", True):
            score += 20

        return min(100, score)

    def _score_service(self, data: Dict) -> float:
        """Score based on service quality. 0-100."""
        score = 0.0

        # Response time (0-30 pts)
        response_hours = data.get("avg_response_hours", 24)
        if response_hours <= 2:
            score += 30
        elif response_hours <= 8:
            score += 20
        elif response_hours <= 24:
            score += 10
        else:
            score += 0

        # Language support (0-20 pts)
        if data.get("english_support", True):
            score += 20

        # Returns policy (0-20 pts)
        if data.get("accepts_returns", False):
            score += 20

        # Years in business (0-30 pts)
        years = data.get("years_in_business", 1)
        score += min(30, years * 3)

        return min(100, score)

    def _assign_tier(self, score: float) -> str:
        if score >= 80:
            return "gold"
        elif score >= 65:
            return "silver"
        elif score >= 50:
            return "bronze"
        else:
            return "blacklisted"

    def _identify_strengths(self, price, quality, delivery, service) -> List[str]:
        strengths = []
        if price >= 80:
            strengths.append("✅ Highly competitive pricing")
        if quality >= 80:
            strengths.append("✅ Excellent quality track record")
        if delivery >= 80:
            strengths.append("✅ Reliable on-time delivery")
        if service >= 80:
            strengths.append("✅ Outstanding customer service")
        return strengths

    def _identify_weaknesses(self, price, quality, delivery, service) -> List[str]:
        weaknesses = []
        if price < 50:
            weaknesses.append("⚠️ Above-market pricing")
        if quality < 50:
            weaknesses.append("⚠️ Quality consistency issues")
        if delivery < 50:
            weaknesses.append("⚠️ Delivery performance needs improvement")
        if service < 50:
            weaknesses.append("⚠️ Service responsiveness is poor")
        return weaknesses

    def _generate_recommendation(self, score: float, tier: str, data: Dict) -> str:
        if tier == "gold":
            return f"🥇 Preferred supplier. Consider exclusive partnership for key SKUs."
        elif tier == "silver":
            return f"🥈 Good supplier. Use as primary with backup diversification."
        elif tier == "bronze":
            return f"🥉 Acceptable. Work on performance improvement plan."
        else:
            return f"⛔ Performance below threshold. Discontinue or require remediation plan."

    def rank_suppliers(self, suppliers: List[Dict]) -> List[Dict]:
        """Evaluate and rank a list of suppliers."""
        evaluated = [self.evaluate_supplier(s) for s in suppliers]
        return sorted(evaluated, key=lambda x: x["scores"]["composite"], reverse=True)

    # ─── Logistics Cost Calculator ────────────────────────────────────────

    def calculate_logistics_cost(
        self,
        weight_kg: float,
        volume_cbm: float,
        mode: str = "sea_lcl",
        destination: str = "US",
        quantity: int = 1,
    ) -> Dict[str, Any]:
        """
        Calculate logistics cost for a shipment.
        """
        config = LOGISTICS_MODES.get(mode)
        if not config:
            return {"error": f"Unknown mode: {mode}"}

        # Volumetric weight calculation
        vol_weight_kg = volume_cbm * 167  # 1 CBM = 167 kg (air) or 1000 kg (sea)
        chargeable_weight = max(weight_kg, vol_weight_kg)

        if mode == "express":
            cost = chargeable_weight * config["base_rate_per_kg"]
        elif mode == "air":
            cost = chargeable_weight * config["base_rate_per_kg"]
        elif mode == "rail":
            cost = chargeable_weight * config["base_rate_per_kg"]
        elif mode == "sea_lcl":
            cost = volume_cbm * config["base_rate_per_cbm"]
        elif mode == "sea_fcl":
            # Estimate container size needed
            if volume_cbm <= 25:
                cost = config["base_rate_per_20ft"]
            else:
                cost = config["base_rate_per_40ft"]
        else:
            cost = chargeable_weight * 3.0

        # Additional charges
        customs_clearance = 150 if destination == "US" else 120
        documentation = 50
        total_cost = cost + customs_clearance + documentation
        cost_per_unit = total_cost / max(1, quantity)

        return {
            "mode": mode,
            "destination": destination,
            "weight_kg": weight_kg,
            "volume_cbm": volume_cbm,
            "chargeable_weight_kg": round(chargeable_weight, 2),
            "freight_cost": round(cost, 2),
            "customs_clearance": customs_clearance,
            "documentation": documentation,
            "total_cost_usd": round(total_cost, 2),
            "cost_per_unit_usd": round(cost_per_unit, 2),
            "transit_days": config["transit_days"],
            "carriers": config.get("carriers", []),
            "suitable_for": config.get("suitable_for", ""),
        }

    def recommend_logistics(
        self,
        weight_kg: float,
        volume_cbm: float,
        deadline_days: Optional[int] = None,
        budget_usd: Optional[float] = None,
        quantity: int = 1,
    ) -> List[Dict]:
        """
        Recommend best logistics options based on constraints.
        """
        from typing import Optional
        results = []
        for mode in LOGISTICS_MODES:
            calc = self.calculate_logistics_cost(weight_kg, volume_cbm, mode, quantity=quantity)
            if "error" in calc:
                continue

            transit_max = calc["transit_days"][1]
            total_cost = calc["total_cost_usd"]

            # Filter by deadline
            if deadline_days and transit_max > deadline_days:
                continue
            # Filter by budget
            if budget_usd and total_cost > budget_usd:
                continue

            results.append({**calc, "score": self._logistics_score(calc, deadline_days, budget_usd)})

        return sorted(results, key=lambda x: x["score"], reverse=True)

    def _logistics_score(self, calc: Dict, deadline: Optional[int], budget: Optional[float]) -> float:
        from typing import Optional
        cost_score = max(0, 100 - calc["total_cost_usd"] / 50)
        speed_score = max(0, 100 - calc["transit_days"][1] * 2)
        return round(cost_score * 0.6 + speed_score * 0.4, 1)
