#!/usr/bin/env python3
"""
AI Brewery Production Configuration
"""
import os

class ProductionConfig:
    # Production server settings
    PRODUCTION_IP = "173.234.25.130"
    AI_BREWERY_PORT = 6100
    
    # Database configuration
    DATABASE_CONFIG = {
        'host': 'localhost',
        'port': 5432,
        'database': 'analytics_data',
        'user': 'analytics_user',
        'password': 'analytics_password'
    }
    
    # XRPL configuration
    XRPL_MAINNET_URL = "https://xrplcluster.com"
    VALIDATOR_ID = "n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav"
    
    # Apify configuration (configure with real token)
    APIFY_TOKEN = os.getenv('APIFY_TOKEN', 'CONFIGURE_WITH_REAL_TOKEN')
    
    # MCP Services
    MCP_SERVICES = {
        "business_server": "http://173.234.25.130:3002",
        "command_center": "http://173.234.25.130:8002",
        "validator_analytics": "http://173.234.25.130:8001",
        "workforce_ops": "http://173.234.25.130:5003",
        "goldmine_data": "http://173.234.25.130:5001"
    }
    
    # Production settings
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'CONFIGURE_PRODUCTION_SECRET')
