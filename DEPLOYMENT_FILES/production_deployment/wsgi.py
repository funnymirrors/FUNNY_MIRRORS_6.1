#!/usr/bin/env python3
"""
🍺 WSGI Entry Point for AI Brewery Production API
Gunicorn-compatible application factory
"""

from ai_brewery_production_api import ProductionAIBreweryAPI

# Create the application instance
api_instance = ProductionAIBreweryAPI()
application = api_instance.app

# For gunicorn compatibility
app = application

if __name__ == "__main__":
    # For direct execution (development)
    app.run(
        host="173.234.25.130",
        port=6100,
        debug=False
    )
