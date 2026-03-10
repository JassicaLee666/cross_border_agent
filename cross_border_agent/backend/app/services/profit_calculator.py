# app/services/profit_calculator.py
"""
Profit Calculator
Calculates product profit after accounting for 8 cost categories.
Supports multi-currency.
"""
from dataclasses import dataclass, field
from typing import Optional, Dict
from enum import Enum


class Platform(str, Enum):
    AMAZON_FBA = "amazon_fba"
    AMAZON_FBM = "amazon_fbm"
    EBAY = "ebay"
    SHOPIFY = "shopify"


# Amazon FBA fee table (approximate, based on standard size items)
AMAZON_FBA_FEES = {
    "referral_rate": {           # by category
        "electronics": 0.08,
        "clothing": 0.17,
        "home_garden": 0.15,
        "sports": 0.15,
        "toys": 0.15,
        "default": 0.15,
    },
    "fba_fulfillment": {         # by weight in lbs
        "small_standard": 3.22,  # <= 1 lb
        "large_standard_1lb": 5.32,
        "large_standard_2lb": 6.15,
        "large_standard_per_lb": 0.96,
        "large_bulky": 9.73,
    },
    "storage_monthly_per_cbft": {
        "jan_sep": 0.87,
        "oct_dec": 2.40,   # Q4 peak
    },
    "long_term_storage_per_unit": 6.90,  # > 365 days
}

EBAY_FEES = {
    "insertion": 0.35,
    "final_value_rate": 0.1265,
    "payment_processing": 0.03,
}

SHOPIFY_FEES = {
    "subscription_monthly": 79,  # Shopify plan
    "payment_processing": 0.022,
    "transaction_fee": 0.0,      # 0 with Shopify Payments
}

# Exchange rates (update via API in production)
EXCHANGE_RATES = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "JPY": 0.0067,
    "CAD": 0.74,
    "CNY": 0.14,
}


@dataclass
class CostBreakdown:
    # Input parameters
    selling_price: float
    product_cost: float             # COGS from supplier
    shipping_to_warehouse: float    # per unit freight cost
    platform: Platform = Platform.AMAZON_FBA
    category: str = "default"
    weight_lbs: float = 1.0
    volume_cbft: float = 0.1        # cubic feet
    months_in_storage: int = 2
    vat_rate: float = 0.0           # for EU markets
    import_duty_rate: float = 0.025 # HS code-based
    other_costs: float = 0.0        # packaging, labeling, etc.
    currency: str = "USD"
    monthly_units_sold: int = 100

    # Calculated fields
    referral_fee: float = field(default=0.0, init=False)
    fba_fee: float = field(default=0.0, init=False)
    storage_fee: float = field(default=0.0, init=False)
    import_duty: float = field(default=0.0, init=False)
    vat_amount: float = field(default=0.0, init=False)
    payment_processing: float = field(default=0.0, init=False)
    total_cost: float = field(default=0.0, init=False)
    gross_profit: float = field(default=0.0, init=False)
    net_profit: float = field(default=0.0, init=False)
    profit_margin: float = field(default=0.0, init=False)
    roi: float = field(default=0.0, init=False)

    def __post_init__(self):
        self.calculate()

    def calculate(self):
        rate = EXCHANGE_RATES.get(self.currency, 1.0)
        sp = self.selling_price / rate    # normalize to USD

        # 1. Referral Fee
        ref_rate = AMAZON_FBA_FEES["referral_rate"].get(
            self.category, AMAZON_FBA_FEES["referral_rate"]["default"]
        )
        self.referral_fee = sp * ref_rate

        # 2. FBA Fulfillment Fee
        if self.platform == Platform.AMAZON_FBA:
            if self.weight_lbs <= 1:
                self.fba_fee = AMAZON_FBA_FEES["fba_fulfillment"]["small_standard"]
            elif self.weight_lbs <= 2:
                self.fba_fee = AMAZON_FBA_FEES["fba_fulfillment"]["large_standard_1lb"]
            else:
                extra_lbs = self.weight_lbs - 1
                self.fba_fee = (
                    AMAZON_FBA_FEES["fba_fulfillment"]["large_standard_1lb"]
                    + extra_lbs * AMAZON_FBA_FEES["fba_fulfillment"]["large_standard_per_lb"]
                )
        else:
            self.fba_fee = 0.0

        # 3. Storage Fee (monthly, per unit)
        monthly_fee_per_cbft = AMAZON_FBA_FEES["storage_monthly_per_cbft"]["jan_sep"]
        self.storage_fee = (
            self.volume_cbft * monthly_fee_per_cbft * self.months_in_storage
        )

        # 4. Import Duty
        self.import_duty = self.product_cost * self.import_duty_rate

        # 5. VAT (for EU sales)
        self.vat_amount = sp * self.vat_rate

        # 6. Payment processing (eBay/Shopify)
        if self.platform == Platform.EBAY:
            self.payment_processing = sp * EBAY_FEES["payment_processing"]
        elif self.platform == Platform.SHOPIFY:
            self.payment_processing = sp * SHOPIFY_FEES["payment_processing"]
        else:
            self.payment_processing = 0.0

        # 7. Total Cost
        self.total_cost = (
            self.product_cost
            + self.shipping_to_warehouse
            + self.referral_fee
            + self.fba_fee
            + self.storage_fee
            + self.import_duty
            + self.vat_amount
            + self.payment_processing
            + self.other_costs
        )

        # 8. Profit
        self.gross_profit = sp - self.product_cost - self.shipping_to_warehouse
        self.net_profit = sp - self.total_cost
        self.profit_margin = (self.net_profit / sp * 100) if sp > 0 else 0
        self.roi = (self.net_profit / self.product_cost * 100) if self.product_cost > 0 else 0

    def to_dict(self) -> Dict:
        return {
            "selling_price": self.selling_price,
            "currency": self.currency,
            "costs": {
                "product_cost": round(self.product_cost, 2),
                "shipping_to_warehouse": round(self.shipping_to_warehouse, 2),
                "referral_fee": round(self.referral_fee, 2),
                "fba_fee": round(self.fba_fee, 2),
                "storage_fee": round(self.storage_fee, 2),
                "import_duty": round(self.import_duty, 2),
                "vat_amount": round(self.vat_amount, 2),
                "payment_processing": round(self.payment_processing, 2),
                "other_costs": round(self.other_costs, 2),
                "total_cost": round(self.total_cost, 2),
            },
            "profitability": {
                "gross_profit": round(self.gross_profit, 2),
                "net_profit": round(self.net_profit, 2),
                "profit_margin_pct": round(self.profit_margin, 2),
                "roi_pct": round(self.roi, 2),
            },
            "monthly_projections": {
                "units_sold": self.monthly_units_sold,
                "monthly_revenue": round(self.selling_price * self.monthly_units_sold, 2),
                "monthly_net_profit": round(self.net_profit * self.monthly_units_sold, 2),
            },
            "viability": self._assess_viability(),
        }

    def _assess_viability(self) -> Dict:
        if self.profit_margin >= 30:
            status = "excellent"
            emoji = "🟢"
        elif self.profit_margin >= 20:
            status = "good"
            emoji = "🟡"
        elif self.profit_margin >= 10:
            status = "marginal"
            emoji = "🟠"
        else:
            status = "poor"
            emoji = "🔴"
        return {
            "status": status,
            "emoji": emoji,
            "recommendation": self._profit_recommendation(),
        }

    def _profit_recommendation(self) -> str:
        if self.profit_margin < 10:
            return "Margin too thin. Consider negotiating lower COGS or targeting higher price point."
        elif self.profit_margin < 20:
            return "Acceptable margin. Look for logistics optimization to improve."
        elif self.profit_margin < 30:
            return "Good margin. Scale safely with ads to increase volume."
        else:
            return "Excellent margin. Prioritize this product for aggressive scaling."


class ProfitCalculatorService:

    @staticmethod
    def calculate(
        selling_price: float,
        product_cost: float,
        shipping_to_warehouse: float,
        platform: str = "amazon_fba",
        category: str = "default",
        weight_lbs: float = 1.0,
        volume_cbft: float = 0.1,
        months_in_storage: int = 2,
        vat_rate: float = 0.0,
        import_duty_rate: float = 0.025,
        other_costs: float = 0.0,
        currency: str = "USD",
        monthly_units: int = 100,
    ) -> Dict:
        breakdown = CostBreakdown(
            selling_price=selling_price,
            product_cost=product_cost,
            shipping_to_warehouse=shipping_to_warehouse,
            platform=Platform(platform),
            category=category,
            weight_lbs=weight_lbs,
            volume_cbft=volume_cbft,
            months_in_storage=months_in_storage,
            vat_rate=vat_rate,
            import_duty_rate=import_duty_rate,
            other_costs=other_costs,
            currency=currency,
            monthly_units_sold=monthly_units,
        )
        return breakdown.to_dict()

    @staticmethod
    def batch_calculate(products: list) -> list:
        results = []
        for p in products:
            result = ProfitCalculatorService.calculate(**p)
            results.append(result)
        return results
