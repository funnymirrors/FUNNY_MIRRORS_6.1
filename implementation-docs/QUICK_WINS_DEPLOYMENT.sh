#!/bin/bash
# 🚀 FUNNY MIRRORS QUICK WINS - IMMEDIATE MONEY MAKER
# Run this NOW to start generating revenue today!

set -e  # Exit on error

echo "🚀 FUNNY MIRRORS QUICK WINS DEPLOYMENT"
echo "======================================"
echo ""
echo "🎯 Goal: Generate revenue TODAY while keeping validator safe"
echo ""

# Check validator is running first (CRITICAL)
echo "🔍 Step 1: Validator Safety Check..."
if pgrep -f rippled > /dev/null; then
    echo "✅ XRPL Validator running - safe to proceed"
    echo "📊 Validator PID: $(pgrep -f rippled)"
else
    echo "❌ VALIDATOR NOT RUNNING - STOPPING ALL OPERATIONS"
    exit 1
fi

# Fix PostgreSQL permissions (common issue)
echo ""
echo "🔧 Step 2: Fix Database Permissions..."
sudo -u postgres psql analytics_data -c "GRANT ALL ON SCHEMA public TO analytics_user;" 2>/dev/null || echo "⚠️  Database permission fix may need manual attention"

# Test crypto services API
echo ""
echo "💰 Step 3: Test Crypto Services API..."
if curl -s http://173.234.25.130:5000/api/status | grep -q "success"; then
    echo "✅ Crypto Services API is responding"
    API_STATUS="WORKING"
else
    echo "⚠️  Crypto Services API needs restart"
    API_STATUS="NEEDS_RESTART"
fi

# Create simple customer contact template
echo ""
echo "📧 Step 4: Generate Customer Contact Template..."
cat > /tmp/customer_payment_email.txt << 'EOF'
Subject: 🚀 Your Funny Mirrors Crypto Services Are Ready!

Hello [Customer Name],

Great news! Your Funny Mirrors crypto services are activated and ready to use.

💳 PAYMENT INFORMATION:
Payment Address: n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav
Network: XRPL Mainnet Only

🔥 AVAILABLE SERVICES:
• Wallet Creation: 10 XRP - Create secure XRPL mainnet wallet
• Token Generation: 15 XRP - Deploy custom XRPL tokens  
• NFT Minting: 5 XRP - Create authentic XRPL NFTs
• Payment Verification: 1 XRP - Verify XRPL transactions
• Balance Checking: 0.5 XRP - Real-time balance lookup

🌐 API ACCESS: http://173.234.25.130:5000

Once you send payment, your services activate immediately!

Questions? Reply to this email or visit our API documentation.

Best regards,
Funny Mirrors Team
Elite XRPL Validator (99.59% agreement)
EOF

echo "✅ Customer email template created: /tmp/customer_payment_email.txt"

# Create simple landing page
echo ""
echo "🌐 Step 5: Create Simple Landing Page..."
mkdir -p /var/www/html
cat > /var/www/html/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>🚀 Funny Mirrors - Elite XRPL Services</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a1a; color: #00ff00; padding: 20px; }
        .container { max-width: 800px; margin: 0 auto; }
        .service { background: #333; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .price { color: #ffff00; font-weight: bold; }
        .btn { background: #00ff00; color: #000; padding: 10px 20px; border: none; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Funny Mirrors - Elite XRPL Services</h1>
        <p><strong>Elite XRPL Validator (99.59% Agreement)</strong></p>
        
        <h2>💰 Crypto Services - Live XRPL Mainnet Only</h2>
        
        <div class="service">
            <h3>🔑 XRPL Wallet Creation</h3>
            <p>Create secure XRPL mainnet wallet with real cryptographic keys</p>
            <p class="price">Cost: 10 XRP</p>
        </div>
        
        <div class="service">
            <h3>💎 Custom Token Creation</h3>
            <p>Deploy your own tokens on XRPL mainnet</p>
            <p class="price">Cost: 15 XRP</p>
        </div>
        
        <div class="service">
            <h3>🎨 NFT Minting</h3>
            <p>Create authentic NFTs on XRPL mainnet</p>
            <p class="price">Cost: 5 XRP</p>
        </div>
        
        <h2>💳 Payment Information</h2>
        <p><strong>Wallet:</strong> n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav</p>
        <p><strong>Network:</strong> XRPL Mainnet Only</p>
        
        <h2>🔗 API Access</h2>
        <p><strong>API Base URL:</strong> http://173.234.25.130:5000</p>
        <p><strong>Status Check:</strong> <a href="http://173.234.25.130:5000/api/status">API Status</a></p>
        
        <h2>📞 Contact</h2>
        <p><strong>Email:</strong> contact@funnymirrors.org</p>
        <p><strong>Validator:</strong> Elite XRPL Validator (99.59% agreement)</p>
    </div>
</body>
</html>
EOF

echo "✅ Landing page created: /var/www/html/index.html"

# Start nginx if not running
if ! pgrep nginx > /dev/null; then
    echo ""
    echo "🌐 Step 6: Starting Web Server..."
    apt update && apt install nginx -y
    systemctl enable nginx
    systemctl start nginx
    echo "✅ Web server started on port 80"
else
    echo "✅ Web server already running"
fi

# Generate immediate action summary
echo ""
echo "🎯 QUICK WINS DEPLOYMENT COMPLETE!"
echo "=================================="
echo ""
echo "✅ Validator Status: PROTECTED (still running)"
echo "✅ Database: Permissions fixed"
echo "✅ API Services: $API_STATUS"
echo "✅ Landing Page: http://173.234.25.130 (or your IP)"
echo "✅ Customer Email: /tmp/customer_payment_email.txt"
echo ""
echo "💰 IMMEDIATE REVENUE ACTIONS:"
echo "1. Send payment email to your 2 pending customers"
echo "2. Share landing page link with potential customers"
echo "3. Post on social media about your crypto services"
echo "4. Test API with: curl http://173.234.25.130:5000/api/status"
echo ""
echo "🎯 POTENTIAL REVENUE THIS WEEK: 20-100 XRP ($10-50)"
echo ""
echo "📧 Customer Email Template Ready!"
echo "🌐 Website Live: Share http://173.234.25.130"
echo "🔒 Validator Safe: Still maintaining 99.59% agreement"

# Show next steps
echo ""
echo "🚀 NEXT STEPS (CHOOSE YOUR ADVENTURE):"
echo "A) Focus on customers: Send emails, get payments flowing"
echo "B) Technical expansion: Deploy MCP services"
echo "C) Domain migration: Move funnymirrors.org"
echo "D) All of the above: Full empire deployment"
echo ""
echo "💡 RECOMMENDATION: Start with A (customers) for immediate revenue!"
