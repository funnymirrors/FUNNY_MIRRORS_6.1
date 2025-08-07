#!/bin/bash
# 🔧 FUNNY MIRRORS TACTICAL IMPLEMENTATION GUIDE
# How to actually DO the thing without breaking the thing!

echo "🔧 TACTICAL IMPLEMENTATION GUIDE"
echo "================================"
echo ""

echo "🎯 PHILOSOPHY: VALIDATOR FIRST, REVENUE SECOND, EVERYTHING ELSE THIRD"
echo ""

# ============================================================================
echo "📋 STEP 1: SECURE THE VALIDATOR (30 minutes)"
echo "============================================================================"
echo ""
echo "A) Backup validator configuration:"
echo "   mkdir -p /opt/validator/backup/$(date +%Y%m%d)"
echo "   cp /etc/opt/ripple/rippled.cfg /opt/validator/backup/$(date +%Y%m%d)/"
echo "   systemctl status rippled > /opt/validator/backup/$(date +%Y%m%d)/status.txt"
echo ""
echo "B) Document current performance:"
echo "   curl -s http://173.234.25.130:5005 -X POST -H 'Content-Type: application/json' -d '{\"method\":\"server_info\"}' > /opt/validator/backup/$(date +%Y%m%d)/performance.json"
echo ""
echo "C) Test validator health endpoint:"
echo "   python3 /root/FUNNY_MIRRORS-5/server_status_check.py | grep 'Port 5005'"
echo ""

# ============================================================================
echo "📋 STEP 2: FIX DATABASE PERMISSIONS (15 minutes)"
echo "============================================================================"
echo ""
echo "A) Fix PostgreSQL permissions:"
echo "   sudo -u postgres psql analytics_data -c \"GRANT ALL ON SCHEMA public TO analytics_user;\""
echo "   sudo -u postgres psql analytics_data -c \"GRANT ALL ON ALL TABLES IN SCHEMA public TO analytics_user;\""
echo ""
echo "B) Test database connection:"
echo "   sudo -u postgres psql analytics_data -c \"SELECT table_name FROM information_schema.tables WHERE table_schema='public';\""
echo ""
echo "C) Restart business server:"
echo "   pm2 restart mcp-business || echo 'No PM2 process found'"
echo ""

# ============================================================================
echo "📋 STEP 3: CONTACT PENDING CUSTOMERS (30 minutes)"
echo "============================================================================"
echo ""
echo "A) Check current customer status:"
echo "   tail -20 /root/FUNNY_MIRRORS-5/logs/real_mcp_production.log"
echo ""
echo "B) Create payment instructions email:"
cat << 'EOF'

Subject: 🚀 Funny Mirrors - Complete Your XRP Payment

Hello [Customer Name],

Your Funny Mirrors crypto service is ready! To activate your account, please send your payment to our XRPL mainnet wallet:

**Payment Address:** n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav
**Amount:** [Service Amount] XRP
**Network:** XRPL Mainnet Only

Services Available:
- Wallet Creation: 10 XRP
- Token Generation: 15 XRP  
- NFT Minting: 5 XRP

Once payment is received, your service will be activated within 24 hours.

Best regards,
Funny Mirrors Team
contact@funnymirrors.org

EOF
echo ""

# ============================================================================
echo "📋 STEP 4: CREATE SIMPLE LANDING PAGE (60 minutes)"
echo "============================================================================"
echo ""
echo "A) Install basic web server (SAFE - uses different port):"
echo "   apt update && apt install nginx -y"
echo "   systemctl enable nginx && systemctl start nginx"
echo ""
echo "B) Create landing page:"
echo "   mkdir -p /var/www/funnymirrors"
echo "   # We'll create a simple HTML page next"
echo ""
echo "C) Configure nginx (port 80 - safe, not used by validator):"
echo "   # Simple config that doesn't interfere with validator"
echo ""

# ============================================================================
echo "📋 STEP 5: APIFY INTEGRATION ACTIVATION (45 minutes)"
echo "============================================================================"
echo ""
echo "A) Test Apify connection:"
echo "   python3 /root/FUNNY_MIRRORS-5/mcp01_xrpl_intelligence_scanner.py"
echo ""
echo "B) Start daily data collection:"
echo "   # Add to crontab: daily XRPL market data scraping"
echo "   echo '0 9 * * * cd /root/FUNNY_MIRRORS-5 && python3 mcp01_xrpl_intelligence_scanner.py' | crontab -"
echo ""
echo "C) Monitor Apify usage:"
echo "   # Check API limits and costs"
echo ""

# ============================================================================
echo "📋 STEP 6: REVENUE TRACKING ACTIVATION (30 minutes)"
echo "============================================================================"
echo ""
echo "A) Start crypto revenue service:"
echo "   cd /root/FUNNY_MIRRORS-5"
echo "   python3 crypto_revenue_services.py &"
echo ""
echo "B) Test payment verification:"
echo "   curl -X POST http://173.234.25.130:5000/api/verify-payment -H 'Content-Type: application/json' -d '{\"txn_hash\":\"test\"}'"
echo ""
echo "C) Monitor service logs:"
echo "   tail -f /var/log/funny_mirrors_mainnet_crypto.log"
echo ""

# ============================================================================
echo "🎯 SUCCESS VALIDATION CHECKLIST"
echo "============================================================================"
echo ""
echo "✅ Validator Health:"
echo "   ps aux | grep rippled | grep -v grep"
echo "   curl -s http://173.234.25.130:5005 -X POST -H 'Content-Type: application/json' -d '{\"method\":\"server_info\"}' | jq '.result.info.server_state'"
echo ""
echo "✅ Database Working:"
echo "   sudo -u postgres psql analytics_data -c 'SELECT COUNT(*) FROM real_subscriptions;'"
echo ""
echo "✅ API Services:"
echo "   curl -s http://173.234.25.130:5000/api/status | jq '.success'"
echo ""
echo "✅ Revenue Tracking:"
echo "   curl -s http://173.234.25.130:5000/api/pricing | jq '.success'"
echo ""

echo "🚀 IMPLEMENTATION COMPLETE!"
echo "💰 Ready to generate revenue while maintaining validator excellence!"
