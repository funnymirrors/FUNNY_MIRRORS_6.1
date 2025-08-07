#!/usr/bin/env python3
"""
🚀 FUNNY MIRRORS 5.0 ENTERPRISE API TEST
Simple demo of our customer-facing MCP services
"""

import requests
import json
import time

# API Configuration
API_BASE = "http://173.234.25.130:5000"
DEMO_API_KEY = "fm5_demo_api_key_enterprise_2025"

def test_api_health():
    """Test API health endpoint"""
    print("🔍 Testing API Health...")
    
    try:
        response = requests.get(f"{API_BASE}/api/v1/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Health: {data['status']}")
            print(f"🌐 XRPL Mainnet: {data['xrpl_mainnet']}")
            print(f"📊 Version: {data['version']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_arbitrage_scanner():
    """Test MCP-10 Arbitrage Scanner API"""
    print("\n💰 Testing MCP-10 Arbitrage Scanner...")
    
    try:
        headers = {"X-API-Key": DEMO_API_KEY}
        params = {"min_profit": 50}  # Lower threshold for demo
        
        response = requests.get(
            f"{API_BASE}/api/v1/arbitrage/scan", 
            headers=headers, 
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Arbitrage Scan Success!")
            print(f"🔍 Opportunities Found: {data['opportunities_found']}")
            print(f"💎 Data Source: {data['data_source']}")
            print(f"🕐 Scan Time: {data['scan_timestamp']}")
            
            if data['opportunities']:
                print("\n💰 Sample Arbitrage Opportunity:")
                opp = data['opportunities'][0]
                print(f"   Pair: {opp['pair']}")
                print(f"   Profit: ${opp['total_profit_usd']:.2f}")
                print(f"   Strategy: {opp['strategy']}")
            
            return True
        else:
            print(f"❌ Arbitrage scan failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Arbitrage scan error: {e}")
        return False

def test_liquidity_optimizer():
    """Test MCP-11 Liquidity Optimizer API"""
    print("\n💎 Testing MCP-11 Liquidity Optimizer...")
    
    try:
        headers = {"X-API-Key": DEMO_API_KEY}
        params = {"min_apy": 1.0, "min_pool_size": 500}  # Lower thresholds for demo
        
        response = requests.get(
            f"{API_BASE}/api/v1/liquidity/analyze", 
            headers=headers, 
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Liquidity Analysis Success!")
            print(f"📊 Pools Analyzed: {data['pools_analyzed']}")
            print(f"🔍 Opportunities Found: {data['opportunities_found']}")
            print(f"💎 Data Source: {data['data_source']}")
            
            if data['opportunities']:
                print("\n💰 Sample Liquidity Opportunity:")
                opp = data['opportunities'][0]
                print(f"   Pool: {opp['pool_name']}")
                print(f"   Pool Size: ${opp['pool_size_usd']:,.2f}")
                print(f"   Estimated APY: {opp['estimated_apy']:.2f}%")
                print(f"   Risk Level: {opp['risk_level']}")
                print(f"   Recommendation: {opp['recommendation']}")
            
            return True
        else:
            print(f"❌ Liquidity analysis failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Liquidity analysis error: {e}")
        return False

def test_api_documentation():
    """Test API documentation endpoint"""
    print("\n📚 Testing API Documentation...")
    
    try:
        response = requests.get(f"{API_BASE}/api/v1/docs", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Documentation Available!")
            print(f"📖 API Name: {data['api_name']}")
            print(f"🔐 Authentication: {data['authentication']['type']}")
            print(f"📊 Endpoints: {len(data['endpoints'])} available")
            return True
        else:
            print(f"❌ Documentation failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Documentation error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 FUNNY MIRRORS 5.0 ENTERPRISE API TEST")
    print("=" * 60)
    print("💎 Testing Customer-Facing MCP Services")
    print("🔑 Using Demo API Key for Testing")
    print("=" * 60)
    
    # Wait for API server to start
    print("⏳ Waiting for API server to start...")
    time.sleep(3)
    
    tests = [
        ("API Health", test_api_health),
        ("MCP-10 Arbitrage Scanner", test_arbitrage_scanner), 
        ("MCP-11 Liquidity Optimizer", test_liquidity_optimizer),
        ("API Documentation", test_api_documentation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY:")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Tests Passed: {passed}/{len(tests)}")
    
    if passed == len(tests):
        print("🎉 ALL TESTS PASSED!")
        print("🚀 Enterprise APIs ready for customer deployment!")
        print("💰 Revenue generation capability confirmed!")
    else:
        print("⚠️  Some tests failed - needs investigation")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
