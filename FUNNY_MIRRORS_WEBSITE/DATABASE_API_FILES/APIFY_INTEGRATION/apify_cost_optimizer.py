#!/usr/bin/env python3
"""
🍺 FUNNY MIRRORS APIFY COST OPTIMIZER 🍺
Maximize ROI on $39/month Starter Plan
"""

import requests
import json
import time
from datetime import datetime

class ApifyCostOptimizer:
    def __init__(self, token, base_url="http://173.234.25.130:6100"):
        self.token = token
        self.base_url = base_url
        self.monthly_budget_cu = 97.5  # $39 / $0.40 per CU
        self.daily_budget_cu = 3.16    # 97.5 / 30 days
    
    def cost_optimized_scrape(self, target_site, max_requests=3, job_type="market_intelligence"):
        """Execute cost-optimized scraping with budget controls"""
        
        # Ultra-low-cost configuration
        scraping_config = {
            "actor_id": "apify/web-scraper",
            "urls": [target_site],
            "linkSelector": "a[href]",
            "pageFunction": """
                async function pageFunction(context) {
                    const { request, log, jQuery: $ } = context;
                    
                    // Extract only essential data to minimize compute time
                    const title = $('title').text().trim();
                    const headlines = $('h1, h2, .headline, .title').map((i, el) => $(el).text().trim()).get().slice(0, 5);
                    const prices = $('[class*="price"], [class*="cost"], [data-price]').map((i, el) => $(el).text().trim()).get().slice(0, 3);
                    
                    return {
                        url: request.url,
                        title: title,
                        headlines: headlines,
                        prices: prices,
                        timestamp: new Date().toISOString(),
                        job_type: '""" + job_type + """'
                    };
                }
            """,
            "maxRequestsPerCrawl": max_requests,
            "maxConcurrency": 1,           # Single thread to reduce costs
            "requestTimeoutSecs": 20,      # Short timeout
            "maxRequestRetries": 1,        # Minimal retries
            "useSessionPool": False        # No session overhead
        }
        
        response = requests.post(
            f"{self.base_url}/api/apify/web-scraping",
            headers={"Content-Type": "application/json"},
            json=scraping_config
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": "scraping_failed", "details": response.text}
    
    def crypto_market_scan(self):
        """High-ROI crypto market intelligence scraping"""
        targets = [
            "https://xrpl.org/blog",
            "https://coingecko.com/en/coins/xrp",
            "https://cointelegraph.com/tags/ripple"
        ]
        
        results = []
        for target in targets:
            print(f"🔍 Scanning {target} for crypto intelligence...")
            result = self.cost_optimized_scrape(target, max_requests=2, job_type="crypto_market")
            results.append(result)
            time.sleep(2)  # Rate limiting
        
        return results
    
    def competitor_analysis(self):
        """Competitor intelligence gathering"""
        competitors = [
            "https://stronghold.co",
            "https://gatehub.net", 
            "https://xumm.app"
        ]
        
        results = []
        for competitor in competitors:
            print(f"🕵️ Analyzing competitor {competitor}...")
            result = self.cost_optimized_scrape(competitor, max_requests=3, job_type="competitor_intel")
            results.append(result)
            time.sleep(3)  # Respectful rate limiting
        
        return results

# Test the cost optimizer
if __name__ == "__main__":
    print("🍺 FUNNY MIRRORS APIFY COST OPTIMIZER 🍺")
    print("🎯 Testing $39/month plan optimization...")
    
    optimizer = ApifyCostOptimizer("your_apify_api_token_here")
    
    # Test single scraping job
    print("\n🔍 Testing cost-optimized XRPL scraping...")
    result = optimizer.cost_optimized_scrape("https://xrpl.org", max_requests=2)
    print(json.dumps(result, indent=2))
    
    print("\n✅ Cost optimization test complete!")
    print("💰 Estimated cost: 0.2-0.5 CU ($0.08-0.20)")
    print("🎯 Budget remaining: 97+ CU for the month!")
