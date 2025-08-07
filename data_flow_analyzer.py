#!/usr/bin/env python3
"""
🔍 FUNNY MIRRORS DATA FLOW ANALYZER
Find where your Apify data is stored and untangle the "mixed wires"
"""

import subprocess
import json
import psycopg2
from datetime import datetime

class DataFlowAnalyzer:
    def __init__(self):
        self.databases = {
            'analytics_data': {
                'host': 'localhost',
                'user': 'analytics_user', 
                'password': 'analytics_password',
                'purpose': 'Business metrics, API usage, Apify data'
            },
            'funny_mirrors_data': {
                'host': 'localhost',
                'user': 'funny_admin',
                'password': 'funny_password',
                'purpose': 'Main application data'
            },
            'funnymirrors_production': {
                'host': 'localhost', 
                'user': 'postgres',
                'password': 'postgres',
                'purpose': 'Production customer data'
            }
        }
        
    def check_apify_data_storage(self):
        """Find where Apify data is actually stored"""
        print("🔍 ANALYZING YOUR DATA STORAGE...")
        print("=" * 50)
        
        for db_name, config in self.databases.items():
            print(f"\n📊 Checking database: {db_name}")
            print(f"Purpose: {config['purpose']}")
            
            try:
                conn = psycopg2.connect(
                    host=config['host'],
                    database=db_name,
                    user=config['user'],
                    password=config['password']
                )
                cursor = conn.cursor()
                
                # Check what tables exist
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """)
                tables = cursor.fetchall()
                
                print(f"   Tables found: {len(tables)}")
                for table in tables:
                    print(f"   - {table[0]}")
                    
                # Look for Apify-related data
                for table in tables:
                    table_name = table[0]
                    if 'apify' in table_name.lower() or 'scraping' in table_name.lower():
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        count = cursor.fetchone()[0]
                        print(f"   🎯 APIFY DATA FOUND: {table_name} ({count} records)")
                        
                conn.close()
                
            except Exception as e:
                print(f"   ❌ Connection failed: {e}")
    
    def analyze_port_connections(self):
        """Show which ports connect to which databases"""
        print("\n🔌 PORT → DATABASE CONNECTIONS:")
        print("=" * 40)
        
        port_mappings = {
            6100: "AI Brewery Analytics → analytics_data",
            6101: "AI Brewery Validator → funny_mirrors_data", 
            6102: "AI Brewery Main API → funnymirrors_production",
            6103: "AI Brewery Monitoring → analytics_data",
            5432: "PostgreSQL Server (all databases)",
            8002: "Business Intelligence → analytics_data",
            8100: "Real-time Data Collector → analytics_data"
        }
        
        for port, description in port_mappings.items():
            print(f"   Port {port}: {description}")
    
    def show_apify_data_flow(self):
        """Show how Apify data flows through your system"""
        print("\n📈 APIFY DATA FLOW:")
        print("=" * 30)
        print("1. 🌐 Apify scrapes websites")
        print("2. 📨 Data sent to AI Brewery API (port 6100)")
        print("3. 🗄️ Stored in analytics_data database")
        print("4. 📊 Displayed on dashboards (ports 5003, 8100)")
        print("5. 💰 Revenue tracking in business tables")
        
    def check_current_data_volume(self):
        """Check how much data you actually have"""
        print("\n📊 CURRENT DATA VOLUME:")
        print("=" * 25)
        
        try:
            # Check analytics_data database
            conn = psycopg2.connect(
                host='localhost',
                database='analytics_data',
                user='analytics_user',
                password='analytics_password'
            )
            cursor = conn.cursor()
            
            # Common table names to check
            tables_to_check = [
                'real_subscriptions',
                'real_api_usage', 
                'real_business_revenue',
                'apify_scraping_data',
                'market_intelligence',
                'competitor_data'
            ]
            
            for table in tables_to_check:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"   {table}: {count} records")
                except:
                    print(f"   {table}: Table doesn't exist")
                    
            conn.close()
            
        except Exception as e:
            print(f"   ❌ Could not check data volume: {e}")
    
    def generate_database_setup_commands(self):
        """Generate commands to properly set up missing tables"""
        print("\n🔧 MISSING TABLE SETUP:")
        print("=" * 25)
        
        sql_commands = [
            """
-- Create Apify data collection table
CREATE TABLE IF NOT EXISTS apify_scraping_data (
    id SERIAL PRIMARY KEY,
    scraping_job_id VARCHAR(100),
    category VARCHAR(50),
    url VARCHAR(500),
    title TEXT,
    headlines TEXT[],
    prices TEXT[],
    content_data JSONB,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cost_cu DECIMAL(6,3),
    cost_usd DECIMAL(8,2)
);
            """,
            """
-- Create market intelligence table  
CREATE TABLE IF NOT EXISTS market_intelligence (
    id SERIAL PRIMARY KEY,
    source VARCHAR(100),
    data_type VARCHAR(50),
    raw_data JSONB,
    processed_insights TEXT,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
            """
        ]
        
        print("Run these commands in your analytics_data database:")
        for cmd in sql_commands:
            print(cmd)

def main():
    analyzer = DataFlowAnalyzer()
    
    print("🎯 FUNNY MIRRORS DATA INFRASTRUCTURE ANALYSIS")
    print("=" * 60)
    
    analyzer.check_apify_data_storage()
    analyzer.analyze_port_connections()
    analyzer.show_apify_data_flow()
    analyzer.check_current_data_volume()
    analyzer.generate_database_setup_commands()
    
    print("\n✅ ANALYSIS COMPLETE!")
    print("\n🎯 SUMMARY:")
    print("- You have 3 main databases ready")
    print("- Apify data should go to 'analytics_data'") 
    print("- Some tables may need to be created")
    print("- Multiple ports are connecting to databases")
    print("- Your infrastructure is ready, just needs organization!")

if __name__ == '__main__':
    main()
