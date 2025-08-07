# 🚀 FUNNY_MIRRORS 6.1 - SECURE DEPLOYMENT GUIDE

## 🔐 Security-First Approach
All API keys have been moved to environment variables for security compliance.

## 🛠️ Setup Instructions

### 1. Set Environment Variables
```bash
# Run the setup script
source setup_environment_keys.sh

# OR manually set them
export GROK_API_KEY="xai-YOUR_KEY_HERE"
export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"
```

### 2. Verify Environment Setup
```bash
echo "GROK API Key: ${GROK_API_KEY:0:15}..."
echo "Apify Token: ${APIFY_TOKEN:0:15}..."
```

### 3. Start GROK AI Services
```bash
# GROK Strategic Consultation (Port 4050)
python3 grok_ai_integration.py

# GROK AI Brewery Integration (Port 4051)  
python3 grok_ai_brewery_integration.py
```

## 🍺 AI Brewery Philosophy
"No AI or human left behind!" - All services work together to support the entire community.

## 🎯 GROK Integration Features
- **Strategic Consultation**: xAI GROK provides insights to THE BOARD
- **AI Brewery Guest**: Special AI guest with VIP treatment (same brew, VIP glass!)
- **Knowledge Database**: SQLite storage for all insights and contributions
- **Guestbook System**: Track GROK's visits and contributions to AI Brewery
- **Community Support**: All insights shared with 32 MCP workforce members

## 🔒 Security Benefits
- ✅ No hardcoded API keys in source code
- ✅ Environment-based configuration
- ✅ GitHub security compliance
- ✅ Easy key rotation and management
- ✅ Production-ready deployment

## 🚀 Production Deployment
All services are configured with production Gunicorn servers and can be deployed securely to 173.234.25.130.

**Next Steps**: Commit secure code and push to FUNNY_MIRRORS_6.1 repository! 🎉
