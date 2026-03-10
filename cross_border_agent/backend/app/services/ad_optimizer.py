# app/services/ad_optimizer.py
"""
Advertising Optimization Service
Implements PID controller-based bid optimization for Amazon PPC.
"""
import math
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from loguru import logger


class PIDController:
    """
    Proportional-Integral-Derivative controller for bid optimization.
    Adjusts CPC bids to hit target ACoS.
    """

    def __init__(
        self,
        target_acos: float,
        kp: float = 0.3,
        ki: float = 0.05,
        kd: float = 0.01,
        min_bid: float = 0.10,
        max_bid: float = 50.0,
    ):
        self.target_acos = target_acos    # target ACoS (e.g. 0.25 = 25%)
        self.kp = kp                       # proportional gain
        self.ki = ki                       # integral gain
        self.kd = kd                       # derivative gain
        self.min_bid = min_bid
        self.max_bid = max_bid
        self._integral = 0.0
        self._prev_error = 0.0

    def update(self, current_acos: float, current_bid: float) -> Dict[str, float]:
        """
        Compute new bid based on current vs target ACoS.
        Returns new bid and diagnostics.
        """
        # Error: positive = ACoS too high (bid too high), negative = ACoS too low
        error = current_acos - self.target_acos

        self._integral += error
        # Anti-windup: clamp integral
        self._integral = max(-1.0, min(1.0, self._integral))

        derivative = error - self._prev_error
        self._prev_error = error

        # PID adjustment (negative because higher ACoS → lower bid)
        adjustment = -(self.kp * error + self.ki * self._integral + self.kd * derivative)

        new_bid = current_bid * (1 + adjustment)
        new_bid = max(self.min_bid, min(self.max_bid, round(new_bid, 2)))

        return {
            "previous_bid": round(current_bid, 2),
            "new_bid": new_bid,
            "adjustment_pct": round(adjustment * 100, 2),
            "current_acos": round(current_acos * 100, 1),
            "target_acos": round(self.target_acos * 100, 1),
            "error": round(error * 100, 2),
        }


class AdOptimizerService:

    def __init__(self):
        self._pid_controllers: Dict[str, PIDController] = {}

    def _get_or_create_pid(
        self,
        campaign_id: str,
        target_acos: float,
    ) -> PIDController:
        if campaign_id not in self._pid_controllers:
            self._pid_controllers[campaign_id] = PIDController(
                target_acos=target_acos / 100  # convert % to decimal
            )
        return self._pid_controllers[campaign_id]

    def optimize_bids(
        self,
        campaign: Dict[str, Any],
        keywords: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Optimize bids for all keywords in a campaign using PID controller.
        """
        campaign_id = str(campaign.get("id", "default"))
        target_acos = campaign.get("target_acos", 25.0)
        pid = self._get_or_create_pid(campaign_id, target_acos)

        results = []
        for kw in keywords:
            if not kw.get("spend") or not kw.get("sales"):
                continue

            current_acos = kw["spend"] / kw["sales"] if kw["sales"] > 0 else 1.0
            current_bid = kw.get("bid", 0.5)

            update = pid.update(current_acos, current_bid)
            action = self._classify_action(update["adjustment_pct"])

            results.append({
                "keyword": kw["keyword"],
                "match_type": kw.get("match_type", "broad"),
                **update,
                "action": action,
                "clicks": kw.get("clicks", 0),
                "orders": kw.get("orders", 0),
                "conversion_rate": round(
                    kw.get("orders", 0) / max(1, kw.get("clicks", 1)) * 100, 2
                ),
            })

        # Identify negative keywords (zero orders, high spend)
        negative_candidates = self._identify_negative_keywords(keywords)

        return {
            "campaign_id": campaign_id,
            "target_acos_pct": target_acos,
            "keywords_optimized": len(results),
            "optimized_keywords": results,
            "negative_keyword_candidates": negative_candidates,
            "campaign_summary": self._summarize_campaign(keywords),
        }

    def _classify_action(self, adjustment_pct: float) -> str:
        if adjustment_pct >= 20:
            return "🚀 Increase bid significantly"
        elif adjustment_pct >= 5:
            return "📈 Increase bid"
        elif adjustment_pct <= -20:
            return "📉 Decrease bid significantly"
        elif adjustment_pct <= -5:
            return "⬇️ Decrease bid"
        else:
            return "✅ Maintain bid"

    def _identify_negative_keywords(self, keywords: List[Dict]) -> List[Dict]:
        negatives = []
        for kw in keywords:
            spend = kw.get("spend", 0)
            orders = kw.get("orders", 0)
            clicks = kw.get("clicks", 0)

            # High spend, no orders
            if spend > 5 and orders == 0:
                negatives.append({
                    "keyword": kw["keyword"],
                    "reason": "High spend, zero orders",
                    "spend_wasted": spend,
                    "recommended_action": "Add as negative keyword",
                })
            # Very low CTR
            elif clicks > 0:
                impressions = kw.get("impressions", 1)
                ctr = clicks / impressions
                if ctr < 0.001 and impressions > 1000:
                    negatives.append({
                        "keyword": kw["keyword"],
                        "reason": f"Very low CTR ({ctr*100:.3f}%)",
                        "spend_wasted": spend,
                        "recommended_action": "Review or pause",
                    })
        return negatives

    def _summarize_campaign(self, keywords: List[Dict]) -> Dict:
        total_spend = sum(kw.get("spend", 0) for kw in keywords)
        total_sales = sum(kw.get("sales", 0) for kw in keywords)
        total_clicks = sum(kw.get("clicks", 0) for kw in keywords)
        total_orders = sum(kw.get("orders", 0) for kw in keywords)
        total_impressions = sum(kw.get("impressions", 0) for kw in keywords)

        return {
            "total_spend": round(total_spend, 2),
            "total_sales": round(total_sales, 2),
            "overall_acos": round(total_spend / total_sales * 100, 1) if total_sales else 0,
            "overall_roas": round(total_sales / total_spend, 2) if total_spend else 0,
            "total_clicks": total_clicks,
            "total_orders": total_orders,
            "total_impressions": total_impressions,
            "overall_ctr": round(total_clicks / total_impressions * 100, 3) if total_impressions else 0,
            "overall_cvr": round(total_orders / total_clicks * 100, 2) if total_clicks else 0,
        }

    def run_ab_test_analysis(self, test: Dict[str, Any]) -> Dict[str, Any]:
        """
        Statistical significance analysis for A/B tests.
        Uses Z-test for proportions (conversion rates).
        """
        variant_a = test.get("variant_a", {})
        variant_b = test.get("variant_b", {})

        n_a = variant_a.get("impressions", 0)
        n_b = variant_b.get("impressions", 0)
        conv_a = variant_a.get("conversions", 0)
        conv_b = variant_b.get("conversions", 0)

        if n_a == 0 or n_b == 0:
            return {"status": "insufficient_data"}

        rate_a = conv_a / n_a
        rate_b = conv_b / n_b

        # Z-test for proportions
        pooled_rate = (conv_a + conv_b) / (n_a + n_b)
        se = math.sqrt(pooled_rate * (1 - pooled_rate) * (1/n_a + 1/n_b))
        z_score = (rate_b - rate_a) / se if se > 0 else 0

        # Two-tailed p-value approximation
        def _z_to_p(z):
            return 2 * (1 - self._normal_cdf(abs(z)))

        p_value = _z_to_p(z_score)
        confidence = (1 - p_value) * 100
        significant = confidence >= 95

        return {
            "variant_a": {"conversion_rate": round(rate_a * 100, 2), "impressions": n_a, "conversions": conv_a},
            "variant_b": {"conversion_rate": round(rate_b * 100, 2), "impressions": n_b, "conversions": conv_b},
            "relative_improvement": round((rate_b - rate_a) / rate_a * 100, 1) if rate_a > 0 else 0,
            "z_score": round(z_score, 3),
            "p_value": round(p_value, 4),
            "confidence_level": round(confidence, 1),
            "is_significant": significant,
            "winner": "B" if (significant and rate_b > rate_a) else ("A" if (significant and rate_a > rate_b) else None),
            "recommendation": "Deploy Variant B" if (significant and rate_b > rate_a) else
                              ("Keep Variant A" if (significant and rate_a > rate_b) else
                               "Continue testing"),
        }

    @staticmethod
    def _normal_cdf(x: float) -> float:
        """Approximate CDF of standard normal distribution."""
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def allocate_budget(
        self,
        total_budget: float,
        campaigns: List[Dict],
    ) -> List[Dict]:
        """
        Allocate budget across campaigns proportionally by ROAS.
        Higher ROAS campaigns get more budget.
        """
        if not campaigns or total_budget <= 0:
            return []

        # Calculate ROAS for each campaign (default 1.0 if no data)
        for c in campaigns:
            spend = c.get("spend", 0)
            sales = c.get("sales", 0)
            c["roas"] = sales / spend if spend > 0 else 1.0

        total_roas = sum(c["roas"] for c in campaigns)
        if total_roas == 0:
            # Equal distribution
            equal_share = total_budget / len(campaigns)
            for c in campaigns:
                c["recommended_budget"] = round(equal_share, 2)
        else:
            for c in campaigns:
                share = c["roas"] / total_roas
                c["recommended_budget"] = round(total_budget * share, 2)

        return campaigns
