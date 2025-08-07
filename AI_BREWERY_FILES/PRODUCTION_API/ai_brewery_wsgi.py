#!/usr/bin/env python3
"""
🍺 FUNNY MIRRORS 5.0 - AI BREWERY WSGI ENTRY POINT 🍺
Gunicorn WSGI entry point for production deployment
ZERO FLASK WARNINGS | 100% PRODUCTION GRADE

Author: GitHub Copilot + FUNNY_MIRRORS-5 Team
Date: July 30, 2025
Purpose: Production WSGI server for AI Brewery API
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(current_dir))

# Set unique process identifier for AI Brewery
os.environ['AI_BREWERY_PROCESS'] = 'production_api'

# Import the AI Brewery Production API
from ai_brewery_production_api import ProductionAIBreweryAPI

def create_app():
    """Create and configure the Flask application for Gunicorn"""
    print("🍺 Creating AI Brewery Production API for Gunicorn...")
    
    # Initialize the production API
    brewery_api = ProductionAIBreweryAPI()
    
    # Initialize connections synchronously for WSGI
    try:
        # Run async initialization in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(brewery_api.initialize_production_connections())
        loop.close()
        
        print("✅ AI Brewery production connections initialized")
    except Exception as e:
        print(f"⚠️ Connection initialization warning: {e}")
        print("🔧 API will continue with degraded functionality")
    
    print("🚀 AI Brewery Flask app ready for Gunicorn")
    return brewery_api.app

# Create the WSGI application
app = create_app()

if __name__ == "__main__":
    print("🍺 AI Brewery WSGI Entry Point")
    print("🚀 Use deploy_ai_brewery_production.sh to start with Gunicorn")
    print("✅ ZERO FLASK WARNINGS | ENTERPRISE GRADE | MCP READY")
