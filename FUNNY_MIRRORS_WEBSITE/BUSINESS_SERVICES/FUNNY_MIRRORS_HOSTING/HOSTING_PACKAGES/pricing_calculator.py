# Package Pricing Calculator
# Advanced pricing calculator for Funny Mirrors Hosting packages

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class HostingPriceCalculator:
    """
    Calculate pricing for hosting packages with crypto discounts and promotions
    """
    
    def __init__(self):
        self.packages = {
            "starter": {
                "base_price": 65,
                "features": ["1 website", "10GB storage", "5 emails", "SSL", "daily backups"],
                "resources": {"cpu": 1, "ram": 1, "bandwidth": 100}
            },
            "business": {
                "base_price": 275,
                "features": ["5 websites", "50GB storage", "25 emails", "SSL", "e-commerce"],
                "resources": {"cpu": 2, "ram": 4, "bandwidth": 500}
            },
            "enterprise": {
                "base_price": 1000,
                "features": ["unlimited websites", "200GB storage", "unlimited emails", "VIP support"],
                "resources": {"cpu": 4, "ram": 8, "bandwidth": 2000}
            },
            "crypto_native": {
                "base_price": 550,
                "features": ["unlimited websites", "100GB storage", "XRPL node", "NFT integration"],
                "resources": {"cpu": 3, "ram": 6, "bandwidth": 1000}
            }
        }
        
        self.discounts = {
            "xrp_payment": 0.10,          # 10% for XRP payments
            "annual_plan": 0.20,          # 20% for annual payment
            "crypto_annual": 0.25,        # 25% for XRP annual payment
            "launch_promo": 0.25,         # 25% launch discount
            "referral": 0.15,             # 15% referral discount
            "loyalty_6_months": 0.05,     # 5% after 6 months
            "loyalty_12_months": 0.10,    # 10% after 1 year
            "loyalty_24_months": 0.15     # 15% after 2 years
        }
    
    def calculate_package_price(self, 
                              package: str, 
                              payment_method: str = "usd",
                              billing_cycle: str = "monthly",
                              promotions: List[str] = None,
                              customer_tenure_months: int = 0) -> Dict:
        """
        Calculate final price for a hosting package with all applicable discounts
        """
        if package not in self.packages:
            raise ValueError(f"Package {package} not found")
        
        base_price = self.packages[package]["base_price"]
        total_discount = 0
        applied_discounts = []
        
        # Payment method discounts
        if payment_method.lower() == "xrp":
            if billing_cycle == "annual":
                total_discount += self.discounts["crypto_annual"]
                applied_discounts.append(f"XRP Annual Payment: -{self.discounts['crypto_annual']*100:.0f}%")
            else:
                total_discount += self.discounts["xrp_payment"]
                applied_discounts.append(f"XRP Payment: -{self.discounts['xrp_payment']*100:.0f}%")
        elif billing_cycle == "annual":
            total_discount += self.discounts["annual_plan"]
            applied_discounts.append(f"Annual Plan: -{self.discounts['annual_plan']*100:.0f}%")
        
        # Promotional discounts
        if promotions:
            for promo in promotions:
                if promo in self.discounts:
                    total_discount += self.discounts[promo]
                    applied_discounts.append(f"{promo.replace('_', ' ').title()}: -{self.discounts[promo]*100:.0f}%")
        
        # Loyalty discounts
        if customer_tenure_months >= 24:
            total_discount += self.discounts["loyalty_24_months"]
            applied_discounts.append(f"2+ Year Loyalty: -{self.discounts['loyalty_24_months']*100:.0f}%")
        elif customer_tenure_months >= 12:
            total_discount += self.discounts["loyalty_12_months"]
            applied_discounts.append(f"1+ Year Loyalty: -{self.discounts['loyalty_12_months']*100:.0f}%")
        elif customer_tenure_months >= 6:
            total_discount += self.discounts["loyalty_6_months"]
            applied_discounts.append(f"6+ Month Loyalty: -{self.discounts['loyalty_6_months']*100:.0f}%")
        
        # Cap total discount at 50%
        total_discount = min(total_discount, 0.50)
        
        # Calculate final price
        discount_amount = base_price * total_discount
        final_price = base_price - discount_amount
        
        # Annual calculation
        if billing_cycle == "annual":
            annual_price = final_price * 12
            monthly_equivalent = annual_price / 12
        else:
            monthly_equivalent = final_price
            annual_price = final_price * 12
        
        return {
            "package": package,
            "base_price": base_price,
            "total_discount_percent": total_discount * 100,
            "discount_amount": discount_amount,
            "final_monthly_price": final_price,
            "annual_price": annual_price,
            "monthly_equivalent": monthly_equivalent,
            "applied_discounts": applied_discounts,
            "billing_cycle": billing_cycle,
            "payment_method": payment_method,
            "savings_vs_base": base_price - final_price
        }
    
    def compare_packages(self, payment_method: str = "usd", billing_cycle: str = "monthly") -> Dict:
        """
        Compare all packages with same payment terms
        """
        comparison = {}
        for package in self.packages.keys():
            comparison[package] = self.calculate_package_price(
                package, payment_method, billing_cycle
            )
        return comparison
    
    def calculate_competitor_savings(self, package: str, final_price: float) -> Dict:
        """
        Calculate savings compared to major competitors
        """
        competitor_prices = {
            "bluehost": {"starter": 120, "business": 400, "enterprise": 1500},
            "wpengine": {"starter": 150, "business": 500, "enterprise": 2000},
            "kinsta": {"starter": 140, "business": 450, "enterprise": 1800}
        }
        
        savings = {}
        for competitor, prices in competitor_prices.items():
            if package in prices:
                competitor_price = prices[package]
                savings[competitor] = {
                    "competitor_price": competitor_price,
                    "our_price": final_price,
                    "monthly_savings": competitor_price - final_price,
                    "annual_savings": (competitor_price - final_price) * 12,
                    "savings_percentage": ((competitor_price - final_price) / competitor_price) * 100
                }
        
        return savings
    
    def generate_quote(self, 
                      package: str,
                      customer_name: str = "Valued Customer",
                      payment_method: str = "usd",
                      billing_cycle: str = "monthly",
                      promotions: List[str] = None,
                      custom_requirements: str = "") -> str:
        """
        Generate a professional quote for a customer
        """
        pricing = self.calculate_package_price(package, payment_method, billing_cycle, promotions)
        
        quote = f"""
🎯 FUNNY MIRRORS HOSTING - PROFESSIONAL QUOTE

Customer: {customer_name}
Date: {datetime.now().strftime('%B %d, %Y')}
Quote Valid Until: {(datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 PACKAGE: {package.upper().replace('_', ' ')} HOSTING

💰 PRICING BREAKDOWN:
├── Base Package Price: ${pricing['base_price']:.2f}/month
├── Total Discount: -{pricing['total_discount_percent']:.1f}%
├── Monthly Price: ${pricing['final_monthly_price']:.2f}
└── Annual Price: ${pricing['annual_price']:.2f} (${pricing['monthly_equivalent']:.2f}/month equivalent)

🎁 APPLIED DISCOUNTS:
"""
        
        for discount in pricing['applied_discounts']:
            quote += f"├── {discount}\n"
        
        quote += f"""
✨ PACKAGE FEATURES:
"""
        for feature in self.packages[package]['features']:
            quote += f"├── ✅ {feature.title()}\n"
        
        quote += f"""
🏆 COMPETITIVE ADVANTAGE:
├── Personal service (not corporate support)
├── XRPL crypto integration (unique in market)
├── Enterprise hardware (173.234.25.130)
├── 24/7 AI-powered support (MCP workforce)
└── Complete business ecosystem integration

💎 TOTAL VALUE:
├── Monthly Investment: ${pricing['final_monthly_price']:.2f}
├── Annual Investment: ${pricing['annual_price']:.2f}
├── Monthly Savings vs Competition: $50-200+
└── Annual ROI through crypto features: Potential thousands

{custom_requirements}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 READY TO START YOUR HOSTING EMPIRE?

Contact Information:
📧 Email: hosting@funnymirrors.org
💬 Support: Available 24/7
🌐 Website: www.funnymirrors.org
💰 XRP Payments: Additional 10-25% savings available

This quote includes setup, migration assistance, and 30 days of premium support.
Your success is our mission!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        return quote

# Example usage and testing
if __name__ == "__main__":
    calculator = HostingPriceCalculator()
    
    # Example 1: Starter package with XRP payment
    print("=== STARTER PACKAGE WITH XRP PAYMENT ===")
    pricing = calculator.calculate_package_price("starter", "xrp", "monthly")
    print(json.dumps(pricing, indent=2))
    
    # Example 2: Enterprise package with annual XRP payment and launch promo
    print("\n=== ENTERPRISE PACKAGE - FULL DISCOUNTS ===")
    pricing = calculator.calculate_package_price(
        "enterprise", 
        "xrp", 
        "annual", 
        ["launch_promo"], 
        18  # 18 months tenure
    )
    print(json.dumps(pricing, indent=2))
    
    # Example 3: Generate a quote
    print("\n=== PROFESSIONAL QUOTE ===")
    quote = calculator.generate_quote(
        "business",
        "John's E-commerce Store",
        "xrp",
        "annual",
        ["launch_promo"],
        """
🎯 CUSTOM REQUIREMENTS:
├── E-commerce optimization for WooCommerce
├── XRP payment gateway integration
├── Priority migration from current hosting
└── Monthly strategy consultation included
        """
    )
    print(quote)
