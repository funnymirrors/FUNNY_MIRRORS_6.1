#!/usr/bin/env python3
# 🔥 FUNNY MIRRORS LLC - REAL-TIME XRPL DATA COLLECTOR
# Connects to live XRPL network + market data APIs (100% FREE)

import asyncio
import websockets
import json
import requests
import psycopg2
import time
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/opt/funny-mirrors/logs/xrpl_collector.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FunnyMirrorsXRPLCollector:
    def __init__(self):
        self.validator_key = "n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav"
        
        # XRPL WebSocket endpoints (free)
        self.xrpl_endpoints = [
            "wss://xrpl.ws",
            "wss://s1.ripple.com:443",
            "wss://s2.ripple.com:443"
        ]
        
        # Free market data APIs
        self.market_apis = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            'binance': 'https://api.binance.com/api/v3',
            'coinbase': 'https://api.exchange.coinbase.com'
        }
        
        # Database connection
        self.db_config = {
            'host': 'localhost',
            'port': 5432,
            'database': 'analytics_data',
            'user': 'analytics_user',
            'password': 'analytics_password'
        }
        
        self.running = True
        self.stats = {
            'ledgers_processed': 0,
            'transactions_processed': 0,
            'validator_updates': 0,
            'price_updates': 0,
            'errors': 0,
            'start_time': datetime.now()
        }

    def connect_db(self):
        """Connect to PostgreSQL database"""
        try:
            conn = psycopg2.connect(**self.db_config)
            conn.autocommit = True
            return conn
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            return None

    def setup_database_schema(self):
        """Create tables for real-time data"""
        conn = self.connect_db()
        if not conn:
            return False
            
        try:
            cursor = conn.cursor()
            
            # Create real-time XRPL metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS xrpl_realtime_metrics (
                    id SERIAL PRIMARY KEY,
                    ledger_index BIGINT UNIQUE,
                    close_time TIMESTAMP,
                    close_time_human TIMESTAMP,
                    parent_hash VARCHAR(64),
                    account_hash VARCHAR(64),
                    transaction_hash VARCHAR(64),
                    tx_count INTEGER,
                    base_fee_xrp DECIMAL(20,6),
                    reserve_base_xrp DECIMAL(20,6),
                    reserve_inc_xrp DECIMAL(20,6),
                    total_coins BIGINT,
                    validated BOOLEAN,
                    recorded_at TIMESTAMP DEFAULT NOW()
                );
            """)
            
            # Create validator performance table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS validator_performance (
                    id SERIAL PRIMARY KEY,
                    validator_key VARCHAR(64),
                    ledger_index BIGINT,
                    validation_signature VARCHAR(128),
                    seen_time TIMESTAMP,
                    flags INTEGER,
                    response_time_ms INTEGER,
                    recorded_at TIMESTAMP DEFAULT NOW()
                );
            """)
            
            # Create market data table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS market_data_realtime (
                    id SERIAL PRIMARY KEY,
                    source VARCHAR(20),
                    symbol VARCHAR(10),
                    price_usd DECIMAL(15,8),
                    price_eur DECIMAL(15,8),
                    price_btc DECIMAL(15,8),
                    volume_24h DECIMAL(20,2),
                    market_cap DECIMAL(20,2),
                    change_24h DECIMAL(8,4),
                    change_7d DECIMAL(8,4),
                    last_updated TIMESTAMP,
                    recorded_at TIMESTAMP DEFAULT NOW()
                );
            """)
            
            # Create system performance table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_performance (
                    id SERIAL PRIMARY KEY,
                    metric_name VARCHAR(50),
                    metric_value DECIMAL(15,6),
                    unit VARCHAR(20),
                    source VARCHAR(50),
                    recorded_at TIMESTAMP DEFAULT NOW()
                );
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_xrpl_ledger_index ON xrpl_realtime_metrics(ledger_index);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_xrpl_close_time ON xrpl_realtime_metrics(close_time);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_validator_key_ledger ON validator_performance(validator_key, ledger_index);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_market_symbol_time ON market_data_realtime(symbol, recorded_at);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_system_metric_time ON system_performance(metric_name, recorded_at);")
            
            logger.info("✅ Database schema setup complete")
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Database schema setup failed: {e}")
            if conn:
                conn.close()
            return False

    async def collect_xrpl_data(self):
        """Collect real-time XRPL ledger and transaction data"""
        for endpoint in self.xrpl_endpoints:
            try:
                logger.info(f"🔌 Connecting to XRPL: {endpoint}")
                
                async with websockets.connect(endpoint) as websocket:
                    # Subscribe to ledger closes and validator data
                    subscribe_msg = {
                        "command": "subscribe",
                        "streams": ["ledger", "validations", "server"]
                    }
                    
                    await websocket.send(json.dumps(subscribe_msg))
                    logger.info(f"✅ Subscribed to XRPL streams at {endpoint}")
                    
                    while self.running:
                        try:
                            message = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                            data = json.loads(message)
                            
                            await self.process_xrpl_message(data)
                            
                        except asyncio.TimeoutError:
                            # Send ping to keep connection alive
                            await websocket.send(json.dumps({"command": "ping"}))
                            
                        except Exception as e:
                            logger.error(f"Error processing XRPL message: {e}")
                            self.stats['errors'] += 1
                            
            except Exception as e:
                logger.error(f"XRPL connection failed for {endpoint}: {e}")
                self.stats['errors'] += 1
                await asyncio.sleep(5)  # Wait before trying next endpoint

    async def process_xrpl_message(self, data: Dict):
        """Process incoming XRPL WebSocket messages"""
        try:
            if data.get('type') == 'ledgerClosed':
                await self.store_ledger_data(data)
                self.stats['ledgers_processed'] += 1
                
            elif data.get('type') == 'validationReceived':
                await self.store_validation_data(data)
                self.stats['validator_updates'] += 1
                
            elif data.get('type') == 'serverStatus':
                await self.store_server_data(data)
                
        except Exception as e:
            logger.error(f"Error processing XRPL message: {e}")
            self.stats['errors'] += 1

    async def store_ledger_data(self, ledger_data: Dict):
        """Store ledger close data"""
        try:
            ledger = ledger_data.get('ledger_index')
            if not ledger:
                return
                
            conn = self.connect_db()
            if not conn:
                return
                
            cursor = conn.cursor()
            
            # Extract ledger information
            close_time = ledger_data.get('ledger_time')
            close_time_human = datetime.fromtimestamp(close_time + 946684800, tz=timezone.utc) if close_time else None
            
            cursor.execute("""
                INSERT INTO xrpl_realtime_metrics 
                (ledger_index, close_time, close_time_human, tx_count, base_fee_xrp, 
                 reserve_base_xrp, total_coins, validated)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (ledger_index) DO UPDATE SET
                validated = EXCLUDED.validated,
                recorded_at = NOW()
            """, (
                ledger,
                close_time_human,
                close_time_human,
                ledger_data.get('txn_count', 0),
                float(ledger_data.get('base_fee', 0)) / 1000000,  # Convert drops to XRP
                float(ledger_data.get('reserve_base', 0)) / 1000000,
                ledger_data.get('total_coins'),
                True
            ))
            
            conn.close()
            logger.info(f"💾 Stored ledger {ledger} with {ledger_data.get('txn_count', 0)} transactions")
            
        except Exception as e:
            logger.error(f"Error storing ledger data: {e}")

    async def store_validation_data(self, validation_data: Dict):
        """Store validator performance data"""
        try:
            validation = validation_data.get('validation', {})
            validator_key = validation.get('validation_public_key')
            
            if validator_key == self.validator_key:
                conn = self.connect_db()
                if not conn:
                    return
                    
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO validator_performance 
                    (validator_key, ledger_index, validation_signature, flags)
                    VALUES (%s, %s, %s, %s)
                """, (
                    validator_key,
                    validation.get('ledger_index'),
                    validation.get('signature'),
                    validation.get('flags', 0)
                ))
                
                conn.close()
                logger.info(f"🎯 Stored validation for our validator at ledger {validation.get('ledger_index')}")
                
        except Exception as e:
            logger.error(f"Error storing validation data: {e}")

    async def collect_market_data(self):
        """Collect real-time market data from free APIs"""
        while self.running:
            try:
                # CoinGecko (most reliable free API)
                await self.fetch_coingecko_data()
                
                # Binance public API
                await self.fetch_binance_data()
                
                # Coinbase Pro API
                await self.fetch_coinbase_data()
                
                self.stats['price_updates'] += 1
                
                # Wait 30 seconds between market data updates
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"Market data collection error: {e}")
                self.stats['errors'] += 1
                await asyncio.sleep(60)

    async def fetch_coingecko_data(self):
        """Fetch XRP price data from CoinGecko"""
        try:
            url = f"{self.market_apis['coingecko']}/simple/price"
            params = {
                'ids': 'ripple',
                'vs_currencies': 'usd,eur,btc',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'ripple' in data:
                await self.store_market_data('coingecko', 'XRP', data['ripple'])
                logger.info(f"💰 Updated CoinGecko: XRP ${data['ripple'].get('usd', 0):.4f}")
                
        except Exception as e:
            logger.error(f"CoinGecko API error: {e}")

    async def fetch_binance_data(self):
        """Fetch XRP price from Binance"""
        try:
            url = f"{self.market_apis['binance']}/ticker/24hr"
            params = {'symbol': 'XRPUSDT'}
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            market_data = {
                'usd': float(data.get('lastPrice', 0)),
                'usd_24h_vol': float(data.get('volume', 0)),
                'usd_24h_change': float(data.get('priceChangePercent', 0))
            }
            
            await self.store_market_data('binance', 'XRP', market_data)
            logger.info(f"📈 Updated Binance: XRP ${market_data['usd']:.4f}")
            
        except Exception as e:
            logger.error(f"Binance API error: {e}")

    async def fetch_coinbase_data(self):
        """Fetch XRP price from Coinbase"""
        try:
            url = f"{self.market_apis['coinbase']}/products/XRP-USD/ticker"
            
            response = requests.get(url, timeout=10)
            data = response.json()
            
            market_data = {
                'usd': float(data.get('price', 0)),
                'usd_24h_vol': float(data.get('volume', 0))
            }
            
            await self.store_market_data('coinbase', 'XRP', market_data)
            logger.info(f"🏦 Updated Coinbase: XRP ${market_data['usd']:.4f}")
            
        except Exception as e:
            logger.error(f"Coinbase API error: {e}")

    async def store_market_data(self, source: str, symbol: str, data: Dict):
        """Store market data in database"""
        try:
            conn = self.connect_db()
            if not conn:
                return
                
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO market_data_realtime 
                (source, symbol, price_usd, price_eur, price_btc, volume_24h, 
                 market_cap, change_24h, last_updated)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                source,
                symbol,
                data.get('usd', 0),
                data.get('eur', 0),
                data.get('btc', 0),
                data.get('usd_24h_vol', 0),
                data.get('usd_market_cap', 0),
                data.get('usd_24h_change', 0),
                datetime.now()
            ))
            
            conn.close()
            
        except Exception as e:
            logger.error(f"Error storing market data: {e}")

    async def collect_system_metrics(self):
        """Collect system performance metrics"""
        while self.running:
            try:
                import psutil
                
                conn = self.connect_db()
                if not conn:
                    await asyncio.sleep(60)
                    continue
                    
                cursor = conn.cursor()
                
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                cursor.execute("""
                    INSERT INTO system_performance (metric_name, metric_value, unit, source)
                    VALUES (%s, %s, %s, %s)
                """, ('cpu_usage', cpu_percent, 'percent', 'psutil'))
                
                # Memory usage
                memory = psutil.virtual_memory()
                cursor.execute("""
                    INSERT INTO system_performance (metric_name, metric_value, unit, source)
                    VALUES (%s, %s, %s, %s)
                """, ('memory_usage', memory.percent, 'percent', 'psutil'))
                
                # Disk usage
                disk = psutil.disk_usage('/')
                disk_percent = (disk.used / disk.total) * 100
                cursor.execute("""
                    INSERT INTO system_performance (metric_name, metric_value, unit, source)
                    VALUES (%s, %s, %s, %s)
                """, ('disk_usage', disk_percent, 'percent', 'psutil'))
                
                # Network stats
                network = psutil.net_io_counters()
                cursor.execute("""
                    INSERT INTO system_performance (metric_name, metric_value, unit, source)
                    VALUES (%s, %s, %s, %s)
                """, ('network_bytes_sent', network.bytes_sent, 'bytes', 'psutil'))
                
                conn.close()
                
                # Wait 5 minutes between system metric collections
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error(f"System metrics collection error: {e}")
                await asyncio.sleep(300)

    def print_stats(self):
        """Print collection statistics"""
        runtime = datetime.now() - self.stats['start_time']
        
        print(f"""
🔥 FUNNY MIRRORS LLC - REAL-TIME DATA COLLECTOR STATS
════════════════════════════════════════════════════════════════
📊 RUNTIME: {runtime}
📈 LEDGERS PROCESSED: {self.stats['ledgers_processed']}
🎯 VALIDATOR UPDATES: {self.stats['validator_updates']}
💰 PRICE UPDATES: {self.stats['price_updates']}
⚠️ ERRORS: {self.stats['errors']}
🎭 STATUS: {'🟢 RUNNING' if self.running else '🔴 STOPPED'}
════════════════════════════════════════════════════════════════
""")

    async def run(self):
        """Main run loop - start all collection tasks"""
        logger.info("🚀 Starting Funny Mirrors XRPL Real-Time Data Collector")
        
        # Setup database schema
        if not self.setup_database_schema():
            logger.error("❌ Database setup failed - exiting")
            return
        
        # Start all collection tasks concurrently
        tasks = [
            asyncio.create_task(self.collect_xrpl_data()),
            asyncio.create_task(self.collect_market_data()),
            asyncio.create_task(self.collect_system_metrics())
        ]
        
        # Print stats every 5 minutes
        async def stats_printer():
            while self.running:
                await asyncio.sleep(300)
                self.print_stats()
        
        tasks.append(asyncio.create_task(stats_printer()))
        
        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            logger.info("🛑 Shutdown requested")
            self.running = False
            self.print_stats()

if __name__ == "__main__":
    collector = FunnyMirrorsXRPLCollector()
    asyncio.run(collector.run())
