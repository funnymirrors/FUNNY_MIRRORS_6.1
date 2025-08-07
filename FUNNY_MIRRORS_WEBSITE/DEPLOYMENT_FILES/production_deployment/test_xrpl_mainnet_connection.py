#!/usr/bin/env python3
"""
🚀 FUNNY MIRRORS 5.0 - FIRST LIVE XRPL MAINNET CONNECTION TEST
ZERO DEMO DATA - 100% REAL MAINNET ONLY!

This script tests our direct connection to XRPL mainnet and validates our
validator data access for MCP-10 (Arbitrage Scanner) development.
"""

import asyncio
import json
import requests
from datetime import datetime

# XRPL Mainnet WebSocket endpoint (NO test networks!)
XRPL_MAINNET_WS = "wss://s1.ripple.com"
XRPL_MAINNET_HTTP = "https://s1.ripple.com:51234"

def test_http_connection():
    """Test basic HTTP connection to XRPL mainnet"""
    print("🔗 Testing HTTP connection to XRPL mainnet...")
    
    try:
        # Get server info from mainnet
        payload = {
            "method": "server_info",
            "params": [{}]
        }
        
        response = requests.post(XRPL_MAINNET_HTTP, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'result' in data:
                server_info = data['result']['info']
                
                print("✅ MAINNET CONNECTION SUCCESSFUL!")
                print(f"🌐 Network: {server_info.get('network_id', 'mainnet')}")
                print(f"📊 Ledger Index: {server_info.get('validated_ledger', {}).get('seq', 'unknown')}")
                print(f"🔗 Peers: {server_info.get('peers', 0)}")
                print(f"⚡ Load Factor: {server_info.get('load_factor', 'unknown')}")
                
                # Validate this is MAINNET (not testnet)
                network_id = server_info.get('network_id', 0)
                if network_id == 0:  # Mainnet has network_id 0
                    print("🎯 CONFIRMED: Connected to XRPL MAINNET (Real blockchain data!)")
                    return True
                else:
                    print(f"❌ ERROR: Connected to wrong network (ID: {network_id})")
                    return False
            else:
                print(f"❌ Invalid response: {data}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_amm_info():
    """Test AMM info API for MCP-10 Arbitrage Scanner"""
    print("\n🔄 Testing AMM API for arbitrage detection...")
    
    try:
        # Test amm_info call for XRP/USD arbitrage opportunities
        payload = {
            "method": "amm_info",
            "params": [{
                "asset": {"currency": "XRP"},
                "asset2": {"currency": "USD", "issuer": "rvYAfWj5gh67oV6fW32ZzP3Aw4Eubs59B"}  # Bitstamp USD
            }]
        }
        
        response = requests.post(XRPL_MAINNET_HTTP, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'result' in data and 'amm' in data['result']:
                amm = data['result']['amm']
                
                print("✅ AMM DATA RETRIEVED (Real arbitrage opportunities!)")
                print(f"💰 AMM Account: {amm.get('account', 'unknown')}")
                print(f"📊 XRP Amount: {amm.get('amount', 'unknown')}")
                print(f"💵 USD Amount: {amm.get('amount2', 'unknown')}")
                print(f"🎯 Trading Fee: {amm.get('trading_fee', 'unknown')}")
                
                return True
            else:
                print(f"❌ No AMM data found: {data}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ AMM test failed: {e}")
        return False

def test_book_offers():
    """Test order book API for liquidity analysis"""
    print("\n📚 Testing order book API for liquidity optimization...")
    
    try:
        # Get XRP/USD order book for liquidity analysis
        payload = {
            "method": "book_offers",
            "params": [{
                "taker_gets": {"currency": "XRP"},
                "taker_pays": {"currency": "USD", "issuer": "rvYAfWj5gh67oV6fW32ZzP3Aw4Eubs59B"},
                "limit": 5
            }]
        }
        
        response = requests.post(XRPL_MAINNET_HTTP, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'result' in data and 'offers' in data['result']:
                offers = data['result']['offers']
                
                print(f"✅ ORDER BOOK DATA RETRIEVED ({len(offers)} offers)")
                if offers:
                    for i, offer in enumerate(offers[:3]):  # Show first 3 offers
                        print(f"🏷️  Offer {i+1}: {offer.get('TakerGets', 'unknown')} XRP → {offer.get('TakerPays', 'unknown')} USD")
                
                return True
            else:
                print(f"❌ No order book data: {data}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Order book test failed: {e}")
        return False

def main():
    """Main test function for XRPL mainnet connection"""
    print("🚀 FUNNY MIRRORS 5.0 - XRPL MAINNET CONNECTION TEST")
    print("=" * 60)
    print("⚠️  ZERO DEMO DATA POLICY: Testing LIVE MAINNET ONLY!")
    print(f"🕐 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 60)
    
    # Test basic connection
    http_success = test_http_connection()
    
    if not http_success:
        print("\n❌ CRITICAL: Cannot connect to XRPL mainnet!")
        print("🚨 This violates our ZERO DEMO DATA policy!")
        return False
    
    # Test MCP-10 APIs (Arbitrage Scanner)
    amm_success = test_amm_info()
    book_success = test_book_offers()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY:")
    print("=" * 60)
    print(f"🌐 Mainnet Connection: {'✅ SUCCESS' if http_success else '❌ FAILED'}")
    print(f"💰 AMM Data Access: {'✅ SUCCESS' if amm_success else '❌ FAILED'}")
    print(f"📚 Order Book Access: {'✅ SUCCESS' if book_success else '❌ FAILED'}")
    
    all_success = http_success and amm_success and book_success
    
    if all_success:
        print("\n🎉 ALL TESTS PASSED!")
        print("🚀 Ready for MCP-10 Arbitrage Scanner development!")
        print("💎 Real XRPL mainnet data confirmed - NO DEMO DATA!")
        print("🎯 Week 1 Goal: Live mainnet API connections - ACHIEVED!")
    else:
        print("\n⚠️  Some tests failed - needs investigation")
        print("🚨 Cannot proceed with MCP development until mainnet access is confirmed")
    
    print("=" * 60)
    return all_success

if __name__ == "__main__":
    main()
