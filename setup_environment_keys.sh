#!/bin/bash
# 🔐 FUNNY_MIRRORS 6.1 - Environment Variables Setup
# Secure API key configuration for all services

echo "🔐 Setting up environment variables for FUNNY_MIRRORS 6.1..."

# GROK AI xAI API Key (Replace YOUR_KEY_HERE with your actual key)
export GROK_API_KEY="xai-YOUR_KEY_HERE"

# Apify API Token (Replace YOUR_TOKEN_HERE with your actual token)
export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"

echo "⚠️  SECURITY NOTICE: Replace placeholder keys with your actual API keys!"
echo "✅ Environment variables template set successfully!"
echo "🤖 GROK API Key: ${GROK_API_KEY}"
echo "🕷️  Apify Token: ${APIFY_TOKEN}"
echo ""
echo "🔐 TO USE REAL KEYS:"
echo "   export GROK_API_KEY=\"xai-your-real-key-here\""
echo "   export APIFY_TOKEN=\"apify_api_your-real-token-here\""
echo ""
echo "🚀 All services can now access API keys securely via environment variables!"
echo "💡 Add this to your .bashrc or .profile for permanent setup:"
echo "   source /root/FUNNY_MIRRORS-5-2/setup_environment_keys.sh"
