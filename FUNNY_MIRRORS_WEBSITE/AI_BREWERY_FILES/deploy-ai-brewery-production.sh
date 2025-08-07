#!/bin/bash

# 🍺 FUNNY MIRRORS 5.0 - AI BREWERY PRODUCTION DEPLOYMENT 🍺
# Deploy enterprise-grade AI Brewery API with real business intelligence

echo "🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺"
echo "🚀 DEPLOYING AI BREWERY PRODUCTION API 🚀"
echo "🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺"
echo "📅 $(date)"
echo "🎯 Target: Enterprise-grade backend for 26 MCP workforce"
echo "✅ ZERO LOCALHOST | ✅ ZERO FAKE DATA | ✅ 100% MCP READY"
echo ""

# Configuration
PRODUCTION_IP="173.234.25.130"
API_PORT="6100"
SERVICE_NAME="ai-brewery-production"
INSTALL_DIR="/opt/funny-mirrors/ai-brewery"
LOG_DIR="/var/log/funny-mirrors"
DATA_DIR="/opt/funny-mirrors/data"

echo "🔧 Production Configuration:"
echo "   📍 Production IP: $PRODUCTION_IP"
echo "   🔌 API Port: $API_PORT"
echo "   📁 Install Directory: $INSTALL_DIR"
echo "   📝 Log Directory: $LOG_DIR"
echo ""

# Create directory structure
echo "📁 Creating AI Brewery directory structure..."
sudo mkdir -p $INSTALL_DIR/{config,logs,data,scripts}
sudo mkdir -p $LOG_DIR
sudo mkdir -p $DATA_DIR/apify-results
sudo mkdir -p $DATA_DIR/xrpl-analytics
sudo mkdir -p $DATA_DIR/mcp-intelligence

# Copy AI Brewery Production API
echo "📦 Installing AI Brewery Production API..."
sudo cp /root/FUNNY_MIRRORS-5/ai_brewery_production_api.py $INSTALL_DIR/
sudo cp /root/FUNNY_MIRRORS-5/.env $INSTALL_DIR/ 2>/dev/null || echo "⚠️ .env file not found - will create template"

# Create .env template if it doesn't exist
if [ ! -f "$INSTALL_DIR/.env" ]; then
    echo "📝 Creating .env template..."
    sudo tee $INSTALL_DIR/.env > /dev/null << 'EOF'
# 🍺 AI BREWERY PRODUCTION ENVIRONMENT 🍺
# Copy from /root/FUNNY_MIRRORS-5/.env or configure manually

# Apify Configuration
APIFY_TOKEN=your_apify_token_here

# Database Configuration
DB_HOST=173.234.25.130
DB_PORT=5432
DB_NAME=funny_mirrors_production
DB_USER=brewery_api
DB_PASSWORD=secure_brewery_password

# XRPL Configuration
XRPL_MAINNET_URL=https://xrplcluster.com
VALIDATOR_ID=n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav

# API Configuration
PRODUCTION_IP=173.234.25.130
API_PORT=6100
EOF
fi

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
sudo pip3 install flask gunicorn psycopg2-binary xrpl-py requests flask-cors python-dotenv schedule aiohttp

# Create systemd service
echo "⚙️ Creating systemd service..."
sudo tee /etc/systemd/system/$SERVICE_NAME.service > /dev/null << EOF
[Unit]
Description=🍺 AI Brewery Production API - Enterprise Backend for 26 MCP Workforce
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=exec
User=root
WorkingDirectory=$INSTALL_DIR
Environment=PYTHONPATH=$INSTALL_DIR
Environment=FLASK_ENV=production
ExecStart=/usr/bin/gunicorn --bind $PRODUCTION_IP:$API_PORT --workers 4 --worker-class gevent --worker-connections 1000 --timeout 120 --keep-alive 5 --log-level info --access-logfile $LOG_DIR/ai-brewery-access.log --error-logfile $LOG_DIR/ai-brewery-error.log ai_brewery_production_api:ProductionAIBreweryAPI().app
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create Gunicorn configuration
echo "🦄 Creating Gunicorn configuration..."
sudo tee $INSTALL_DIR/gunicorn.conf.py > /dev/null << 'EOF'
# 🍺 AI Brewery Production Gunicorn Configuration 🍺

bind = "173.234.25.130:6100"
workers = 4
worker_class = "gevent"
worker_connections = 1000
timeout = 120
keepalive = 5
max_requests = 1000
max_requests_jitter = 100
preload_app = True
reload = False

# Logging
loglevel = "info"
accesslog = "/var/log/funny-mirrors/ai-brewery-access.log"
errorlog = "/var/log/funny-mirrors/ai-brewery-error.log"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "ai-brewery-production-api"

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190
EOF

# Create startup script for easy management
echo "🚀 Creating startup script..."
sudo tee $INSTALL_DIR/start-brewery.sh > /dev/null << 'EOF'
#!/bin/bash
# 🍺 AI BREWERY PRODUCTION STARTUP SCRIPT 🍺

echo "🍺 Starting AI Brewery Production API..."
echo "📅 $(date)"

# Check if .env file exists and has valid configuration
if [ ! -f "/opt/funny-mirrors/ai-brewery/.env" ]; then
    echo "❌ .env file not found! Please configure at /opt/funny-mirrors/ai-brewery/.env"
    exit 1
fi

# Check for Apify token
if ! grep -q "APIFY_TOKEN=apify_api_" /opt/funny-mirrors/ai-brewery/.env; then
    echo "⚠️ Warning: APIFY_TOKEN not configured in .env file"
    echo "📋 Please add your real Apify token to enable web scraping"
fi

# Start the service
sudo systemctl start ai-brewery-production
sudo systemctl enable ai-brewery-production

echo "✅ AI Brewery Production API started successfully!"
echo "🌐 Access at: http://173.234.25.130:6100"
echo "📊 Dashboard: http://173.234.25.130:6100/api/brewery/dashboard"
echo "🔍 Health check: http://173.234.25.130:6100/health"
EOF

sudo chmod +x $INSTALL_DIR/start-brewery.sh

# Create monitoring script
echo "📊 Creating monitoring script..."
sudo tee $INSTALL_DIR/monitor-brewery.sh > /dev/null << 'EOF'
#!/bin/bash
# 🍺 AI BREWERY PRODUCTION MONITORING 🍺

echo "🍺 AI Brewery Production API Status 🍺"
echo "========================================"
echo "📅 $(date)"
echo ""

# Service status
echo "🔧 Service Status:"
sudo systemctl status ai-brewery-production --no-pager -l
echo ""

# API health check
echo "🏥 API Health Check:"
curl -s http://173.234.25.130:6100/health | jq '.' 2>/dev/null || echo "❌ API not responding"
echo ""

# Resource usage
echo "💻 Resource Usage:"
ps aux | grep ai_brewery_production_api | grep -v grep
echo ""

# Recent logs
echo "📝 Recent Logs (last 10 lines):"
sudo tail -n 10 /var/log/funny-mirrors/ai-brewery-error.log 2>/dev/null || echo "No error logs found"
echo ""

# Port status
echo "🔌 Port Status:"
sudo netstat -tlnp | grep :6100 || echo "Port 6100 not listening"
echo ""

# MCP services connectivity
echo "🤖 MCP Services Connectivity:"
for service in "3002:business_server" "8002:command_center" "8001:validator_analytics" "5003:workforce_ops" "5001:goldmine_data"; do
    port=$(echo $service | cut -d: -f1)
    name=$(echo $service | cut -d: -f2)
    if curl -s --connect-timeout 2 http://173.234.25.130:$port/health >/dev/null 2>&1; then
        echo "✅ $name (port $port) - OPERATIONAL"
    else
        echo "❌ $name (port $port) - NOT RESPONDING"
    fi
done
EOF

sudo chmod +x $INSTALL_DIR/monitor-brewery.sh

# Set permissions
echo "🔐 Setting permissions..."
sudo chown -R root:root $INSTALL_DIR
sudo chmod 755 $INSTALL_DIR
sudo chmod 600 $INSTALL_DIR/.env
sudo chmod 644 $INSTALL_DIR/ai_brewery_production_api.py

# Reload systemd and start service
echo "🔄 Reloading systemd configuration..."
sudo systemctl daemon-reload

echo ""
echo "🎊 AI BREWERY PRODUCTION API DEPLOYMENT COMPLETE! 🎊"
echo "======================================================"
echo ""
echo "🚀 Next Steps:"
echo "   1. Configure .env file: sudo nano $INSTALL_DIR/.env"
echo "   2. Add your real Apify token"
echo "   3. Start the service: $INSTALL_DIR/start-brewery.sh"
echo "   4. Monitor status: $INSTALL_DIR/monitor-brewery.sh"
echo ""
echo "🌐 Access Points:"
echo "   📍 Homepage: http://$PRODUCTION_IP:$API_PORT"
echo "   📊 Dashboard: http://$PRODUCTION_IP:$API_PORT/api/brewery/dashboard"
echo "   🔍 Health: http://$PRODUCTION_IP:$API_PORT/health"
echo "   📋 Business Intelligence: http://$PRODUCTION_IP:$API_PORT/api/business-intelligence"
echo "   💰 Market Data: http://$PRODUCTION_IP:$API_PORT/api/market-data"
echo ""
echo "🍺 'Intelligence So Good, You'll Want to Drink It!' - Now Production Grade! 🍺"
echo "🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺🍺"
