#!/usr/bin/env python3
"""
🚀 XRPL HISTORICAL BUSINESS INTELLIGENCE SYSTEM
Advanced analytics and trend analysis for Funny Mirrors business decisions
Server: 173.234.25.130:5102 - Historical Dashboard & Business Intelligence
"""

from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS
import sqlite3
import requests
import json
import datetime
import pandas as pd
import numpy as np
from collections import defaultdict
import threading
import time
import os

app = Flask(__name__)
CORS(app)

class XRPLBusinessIntelligence:
    def __init__(self):
        self.validator_url = "http://173.234.25.130:5005"
        self.goldmine_api = "http://173.234.25.130:5101/api/metrics"
        self.business_db = "/var/log/xrpl_business_intelligence.db"
        self.init_business_database()
        self.historical_data = {}
        
    def init_business_database(self):
        """Initialize comprehensive business intelligence database"""
        conn = sqlite3.connect(self.business_db)
        cursor = conn.cursor()
        
        # Daily business metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_business_metrics (
                date TEXT PRIMARY KEY,
                payments INTEGER,
                payment_volume_estimate REAL,
                accounts_created INTEGER,
                accounts_deleted INTEGER,
                net_account_growth INTEGER,
                active_accounts INTEGER,
                ledgers_closed INTEGER,
                total_transactions INTEGER,
                successful_transactions INTEGER,
                success_rate REAL,
                tx_rate_avg REAL,
                tx_rate_peak REAL,
                account_modifications INTEGER,
                offers_created INTEGER,
                dex_volume_estimate REAL,
                escrows_finished INTEGER,
                trust_set INTEGER,
                validator_uptime_hours REAL,
                network_fee REAL,
                xrp_price_usd REAL,
                xrp_24h_change REAL,
                business_opportunity_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Hourly trend tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hourly_trends (
                datetime TEXT PRIMARY KEY,
                hour INTEGER,
                day_of_week INTEGER,
                tx_rate REAL,
                payment_rate REAL,
                dex_activity_rate REAL,
                account_creation_rate REAL,
                network_load REAL,
                validator_peers INTEGER,
                xrp_price_usd REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Weekly business summaries
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weekly_business_summary (
                week_start TEXT PRIMARY KEY,
                total_payments INTEGER,
                avg_daily_payments INTEGER,
                payment_growth_rate REAL,
                new_accounts INTEGER,
                account_growth_rate REAL,
                avg_tx_rate REAL,
                peak_tx_rate REAL,
                dex_volume_growth REAL,
                validator_uptime_pct REAL,
                xrp_price_change REAL,
                business_score REAL,
                key_insights TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Business opportunities tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS business_opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                opportunity_type TEXT,
                description TEXT,
                potential_value TEXT,
                data_source TEXT,
                confidence_score REAL,
                status TEXT DEFAULT 'identified',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("🏢 Business Intelligence Database initialized")
    
    def collect_historical_data(self):
        """Collect and store current data for historical analysis"""
        try:
            # Get current metrics from our goldmine API
            response = requests.get(self.goldmine_api, timeout=10)
            if response.status_code != 200:
                print(f"Failed to get goldmine data: {response.status_code}")
                return
                
            data = response.json()
            current_time = datetime.datetime.now()
            
            # Store daily metrics
            self.store_daily_metrics(data, current_time)
            
            # Store hourly trends
            self.store_hourly_trends(data, current_time)
            
            # Analyze business opportunities
            self.analyze_business_opportunities(data, current_time)
            
            print(f"📊 Historical data collected at {current_time.strftime('%H:%M:%S')}")
            
        except Exception as e:
            print(f"❌ Error collecting historical data: {e}")
    
    def store_daily_metrics(self, data, timestamp):
        """Store comprehensive daily business metrics"""
        conn = sqlite3.connect(self.business_db)
        cursor = conn.cursor()
        
        daily_stats = data.get('daily_stats', {})
        network_metrics = data.get('network_metrics', {})
        market_data = data.get('market_data', {}).get('price', {})
        validator_info = data.get('validator_info', {})
        
        # Calculate business intelligence metrics
        payments = daily_stats.get('payments', 0)
        transactions = daily_stats.get('transactions', 0)
        successful_txs = daily_stats.get('successful_txs', 0)
        offers_created = daily_stats.get('offers_created', 0)
        accounts_created = daily_stats.get('accounts_created', 0)
        accounts_deleted = daily_stats.get('accounts_deleted', 0)
        
        # Business calculations
        success_rate = (successful_txs / transactions * 100) if transactions > 0 else 0
        net_account_growth = accounts_created - accounts_deleted
        payment_volume_estimate = payments * 50  # Estimate $50 avg payment
        dex_volume_estimate = offers_created * 1000  # Estimate $1000 avg offer
        
        # Business opportunity score (0-100)
        opportunity_score = min(100, (
            (payments / 10000) * 20 +  # Payment volume factor
            (accounts_created / 100) * 15 +  # Growth factor
            (success_rate / 100) * 25 +  # Reliability factor
            (offers_created / 5000) * 20 +  # DEX activity factor
            (validator_info.get('uptime', 0) / 86400 * 100 / 100) * 20  # Uptime factor
        ))
        
        date_str = timestamp.strftime('%Y-%m-%d')
        
        cursor.execute('''
            INSERT OR REPLACE INTO daily_business_metrics 
            (date, payments, payment_volume_estimate, accounts_created, accounts_deleted,
             net_account_growth, active_accounts, ledgers_closed, total_transactions,
             successful_transactions, success_rate, tx_rate_avg, account_modifications,
             offers_created, dex_volume_estimate, escrows_finished, trust_set,
             validator_uptime_hours, network_fee, xrp_price_usd, xrp_24h_change,
             business_opportunity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            date_str,
            payments,
            payment_volume_estimate,
            accounts_created,
            accounts_deleted,
            net_account_growth,
            daily_stats.get('active_accounts', 0),
            daily_stats.get('ledgers_closed', 0),
            transactions,
            successful_txs,
            success_rate,
            network_metrics.get('tx_rate', 0),
            daily_stats.get('account_set', 0),
            offers_created,
            dex_volume_estimate,
            daily_stats.get('escrows_finished', 0),
            daily_stats.get('trust_set', 0),
            validator_info.get('uptime', 0) / 3600,
            network_metrics.get('base_fee', 0),
            market_data.get('usd', 0),
            market_data.get('usd_24h_change', 0),
            opportunity_score
        ))
        
        conn.commit()
        conn.close()
    
    def store_hourly_trends(self, data, timestamp):
        """Store hourly trend data for pattern analysis"""
        conn = sqlite3.connect(self.business_db)
        cursor = conn.cursor()
        
        network_metrics = data.get('network_metrics', {})
        daily_stats = data.get('daily_stats', {})
        market_data = data.get('market_data', {}).get('price', {})
        
        # Calculate hourly rates
        tx_rate = network_metrics.get('tx_rate', 0)
        payment_rate = tx_rate * 0.61  # ~61% are payments
        dex_activity_rate = tx_rate * 0.29  # ~29% are offers
        account_creation_rate = daily_stats.get('accounts_created', 0) / 24  # Per hour
        
        cursor.execute('''
            INSERT OR REPLACE INTO hourly_trends 
            (datetime, hour, day_of_week, tx_rate, payment_rate, dex_activity_rate,
             account_creation_rate, network_load, validator_peers, xrp_price_usd)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            timestamp.isoformat(),
            timestamp.hour,
            timestamp.weekday(),
            tx_rate,
            payment_rate,
            dex_activity_rate,
            account_creation_rate,
            data.get('validator_info', {}).get('load_factor', 0),
            data.get('validator_info', {}).get('peers', 0),
            market_data.get('usd', 0)
        ))
        
        conn.commit()
        conn.close()
    
    def analyze_business_opportunities(self, data, timestamp):
        """Analyze current data for business opportunities"""
        conn = sqlite3.connect(self.business_db)
        cursor = conn.cursor()
        
        daily_stats = data.get('daily_stats', {})
        network_metrics = data.get('network_metrics', {})
        market_data = data.get('market_data', {}).get('price', {})
        
        opportunities = []
        date_str = timestamp.strftime('%Y-%m-%d')
        
        # High payment volume opportunity
        payments = daily_stats.get('payments', 0)
        if payments > 500000:
            opportunities.append({
                'type': 'payment_volume_surge',
                'description': f'High payment volume detected: {payments:,} daily payments',
                'potential_value': f'${payments * 0.001:,.0f} potential processing fees',
                'confidence': 0.85
            })
        
        # Account growth opportunity
        accounts_created = daily_stats.get('accounts_created', 0)
        if accounts_created > 2000:
            opportunities.append({
                'type': 'account_growth_spike',
                'description': f'Strong account growth: {accounts_created:,} new accounts',
                'potential_value': f'${accounts_created * 10:,.0f} potential customer value',
                'confidence': 0.90
            })
        
        # DEX volume opportunity
        offers_created = daily_stats.get('offers_created', 0)
        if offers_created > 200000:
            opportunities.append({
                'type': 'dex_activity_boom',
                'description': f'High DEX activity: {offers_created:,} offers created',
                'potential_value': f'${offers_created * 0.5:,.0f} potential trading revenue',
                'confidence': 0.75
            })
        
        # Price movement opportunity
        price_change = market_data.get('usd_24h_change', 0)
        if abs(price_change) > 5:
            direction = "surge" if price_change > 0 else "drop"
            opportunities.append({
                'type': f'price_{direction}',
                'description': f'Significant XRP price movement: {price_change:+.2f}%',
                'potential_value': 'Arbitrage and market-making opportunities',
                'confidence': 0.70
            })
        
        # Store opportunities
        for opp in opportunities:
            cursor.execute('''
                INSERT INTO business_opportunities 
                (date, opportunity_type, description, potential_value, 
                 data_source, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                date_str,
                opp['type'],
                opp['description'],
                opp['potential_value'],
                'XRPL Validator Analysis',
                opp['confidence']
            ))
        
        conn.commit()
        conn.close()
        
        if opportunities:
            print(f"🎯 {len(opportunities)} business opportunities identified")
    
    def get_historical_trends(self, days=30):
        """Get historical trends for business analysis"""
        conn = sqlite3.connect(self.business_db)
        
        # Get daily metrics for trend analysis
        query = '''
            SELECT date, payments, accounts_created, total_transactions, 
                   success_rate, dex_volume_estimate, business_opportunity_score,
                   xrp_price_usd, xrp_24h_change
            FROM daily_business_metrics 
            WHERE date >= date('now', '-{} days')
            ORDER BY date
        '''.format(days)
        
        df = pd.read_sql_query(query, conn)
        
        if len(df) == 0:
            conn.close()
            return {}
        
        # Calculate trends
        trends = {
            'payment_trend': self.calculate_trend(df['payments'].tolist()),
            'account_growth_trend': self.calculate_trend(df['accounts_created'].tolist()),
            'transaction_trend': self.calculate_trend(df['total_transactions'].tolist()),
            'success_rate_trend': self.calculate_trend(df['success_rate'].tolist()),
            'business_score_trend': self.calculate_trend(df['business_opportunity_score'].tolist()),
            'price_correlation': self.calculate_correlation(
                df['payments'].tolist(), 
                df['xrp_price_usd'].tolist()
            )
        }
        
        conn.close()
        return {
            'trends': trends,
            'data': df.to_dict('records'),
            'summary': self.generate_business_summary(df)
        }
    
    def calculate_trend(self, values):
        """Calculate trend direction and strength"""
        if len(values) < 2:
            return {'direction': 'stable', 'strength': 0, 'change_pct': 0}
        
        # Linear regression for trend
        x = np.arange(len(values))
        y = np.array(values)
        
        # Remove NaN values
        mask = ~np.isnan(y)
        if np.sum(mask) < 2:
            return {'direction': 'stable', 'strength': 0, 'change_pct': 0}
        
        x_clean = x[mask]
        y_clean = y[mask]
        
        slope, intercept = np.polyfit(x_clean, y_clean, 1)
        
        # Calculate percentage change
        start_val = y_clean[0] if len(y_clean) > 0 else 0
        end_val = y_clean[-1] if len(y_clean) > 0 else 0
        change_pct = ((end_val - start_val) / start_val * 100) if start_val > 0 else 0
        
        # Determine direction and strength
        if abs(slope) < 0.1:
            direction = 'stable'
        elif slope > 0:
            direction = 'increasing'
        else:
            direction = 'decreasing'
        
        strength = min(abs(slope / np.mean(y_clean)) * 100, 100) if np.mean(y_clean) > 0 else 0
        
        return {
            'direction': direction,
            'strength': strength,
            'change_pct': change_pct,
            'slope': slope
        }
    
    def calculate_correlation(self, series1, series2):
        """Calculate correlation between two data series"""
        if len(series1) != len(series2) or len(series1) < 2:
            return 0
        
        # Remove NaN values
        mask = ~(np.isnan(series1) | np.isnan(series2))
        if np.sum(mask) < 2:
            return 0
        
        clean_s1 = np.array(series1)[mask]
        clean_s2 = np.array(series2)[mask]
        
        return np.corrcoef(clean_s1, clean_s2)[0, 1] if len(clean_s1) > 1 else 0
    
    def generate_business_summary(self, df):
        """Generate business insights summary"""
        if len(df) == 0:
            return {}
        
        latest = df.iloc[-1]
        avg_payments = df['payments'].mean()
        avg_accounts = df['accounts_created'].mean()
        avg_score = df['business_opportunity_score'].mean()
        
        return {
            'latest_payments': int(latest['payments']),
            'avg_daily_payments': int(avg_payments),
            'latest_accounts_created': int(latest['accounts_created']),
            'avg_daily_accounts': int(avg_accounts),
            'current_business_score': latest['business_opportunity_score'],
            'avg_business_score': avg_score,
            'data_points': len(df),
            'date_range': f"{df['date'].iloc[0]} to {df['date'].iloc[-1]}"
        }

# Initialize BI system
bi_system = XRPLBusinessIntelligence()

def collect_bi_data_background():
    """Background thread for continuous business intelligence collection"""
    while True:
        try:
            bi_system.collect_historical_data()
            time.sleep(300)  # Collect every 5 minutes for detailed analysis
        except Exception as e:
            print(f"❌ BI collection error: {e}")
            time.sleep(600)  # Wait 10 minutes on error

# Start background BI collection
bi_thread = threading.Thread(target=collect_bi_data_background, daemon=True)
bi_thread.start()

@app.route('/')
def business_intelligence_dashboard():
    """Funny Mirrors Business Intelligence Dashboard"""
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🏢 Funny Mirrors - XRPL Business Intelligence</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                color: #ffffff; padding: 0; margin: 0; min-height: 100vh;
            }
            .container { max-width: 1600px; margin: 0 auto; padding: 20px; }
            .header { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 30px; margin-bottom: 30px; border-radius: 15px; 
                border: 3px solid #f093fb; text-align: center;
                box-shadow: 0 15px 35px rgba(240, 147, 251, 0.4);
            }
            .header h1 { margin: 0; color: #f093fb; font-size: 2.8em; text-shadow: 2px 2px 4px rgba(0,0,0,0.5); }
            .header p { margin: 10px 0 0 0; color: #e0e6ed; font-size: 1.3em; }
            .bi-grid { 
                display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); 
                gap: 25px; margin-bottom: 30px; 
            }
            .bi-card { 
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                padding: 25px; border-radius: 15px; 
                border: 2px solid #f093fb; position: relative;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                transition: transform 0.3s ease;
            }
            .bi-card:hover { transform: translateY(-8px); }
            .bi-card h3 { color: #1e3c72; margin: 0 0 20px 0; font-size: 1.6em; font-weight: bold; }
            .trend-up { color: #00ff88; }
            .trend-down { color: #ff4757; }
            .trend-stable { color: #ffa726; }
            .metric-big { font-size: 2.2em; font-weight: bold; margin: 15px 0; }
            .opportunity-card {
                background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
                color: #1e3c72; margin: 10px 0; padding: 15px; border-radius: 10px;
            }
            .chart-container { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 25px; margin: 20px 0; border-radius: 15px; 
                border: 2px solid #f093fb;
            }
            .chart-container h3 { color: #f093fb; margin-bottom: 20px; }
            .refresh-btn { 
                background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                color: white; padding: 15px 30px; border: none; 
                border-radius: 25px; cursor: pointer; font-size: 1.1em;
                transition: all 0.3s ease; margin: 10px;
                box-shadow: 0 8px 20px rgba(240, 147, 251, 0.4);
            }
            .refresh-btn:hover { 
                transform: translateY(-3px);
                box-shadow: 0 12px 30px rgba(240, 147, 251, 0.6);
            }
            .insight-box {
                background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
                color: #1e3c72; padding: 20px; margin: 20px 0;
                border-radius: 12px; border-left: 5px solid #f093fb;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏢 Funny Mirrors Business Intelligence</h1>
                <p>XRPL Historical Analytics & Strategic Decision Support</p>
                <button onclick="refreshBI()" class="refresh-btn">📊 Refresh Analytics</button>
                <button onclick="exportData()" class="refresh-btn">📁 Export Data</button>
            </div>

            <div id="biContainer">
                <div class="bi-grid" id="trendsGrid">
                    <!-- Trends will be loaded here -->
                </div>
            </div>

            <div class="chart-container">
                <h3>📈 30-Day Payment Volume Trend</h3>
                <canvas id="paymentsChart" width="400" height="100"></canvas>
            </div>

            <div class="chart-container">
                <h3>👥 Account Growth Analysis</h3>
                <canvas id="accountsChart" width="400" height="100"></canvas>
            </div>

            <div class="chart-container">
                <h3>💰 Business Opportunity Score</h3>
                <canvas id="opportunityChart" width="400" height="100"></canvas>
            </div>

            <div id="opportunitiesContainer">
                <!-- Business opportunities will be loaded here -->
            </div>

            <div id="insightsContainer">
                <!-- Business insights will be loaded here -->
            </div>
        </div>

        <script>
            let paymentsChart, accountsChart, opportunityChart;

            function initCharts() {
                // Payments trend chart
                const ctx1 = document.getElementById('paymentsChart').getContext('2d');
                paymentsChart = new Chart(ctx1, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Daily Payments',
                            data: [],
                            borderColor: '#f093fb',
                            backgroundColor: 'rgba(240, 147, 251, 0.1)',
                            tension: 0.4,
                            fill: true
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { legend: { labels: { color: '#ffffff' } } },
                        scales: {
                            y: { ticks: { color: '#ffffff' } },
                            x: { ticks: { color: '#ffffff' } }
                        }
                    }
                });

                // Accounts chart
                const ctx2 = document.getElementById('accountsChart').getContext('2d');
                accountsChart = new Chart(ctx2, {
                    type: 'bar',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'New Accounts',
                            data: [],
                            backgroundColor: '#4facfe'
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { legend: { labels: { color: '#ffffff' } } },
                        scales: {
                            y: { ticks: { color: '#ffffff' } },
                            x: { ticks: { color: '#ffffff' } }
                        }
                    }
                });

                // Opportunity score chart
                const ctx3 = document.getElementById('opportunityChart').getContext('2d');
                opportunityChart = new Chart(ctx3, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Business Score',
                            data: [],
                            borderColor: '#00ff88',
                            backgroundColor: 'rgba(0, 255, 136, 0.1)',
                            tension: 0.4,
                            fill: true
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { legend: { labels: { color: '#ffffff' } } },
                        scales: {
                            y: { ticks: { color: '#ffffff' }, min: 0, max: 100 },
                            x: { ticks: { color: '#ffffff' } }
                        }
                    }
                });
            }

            function refreshBI() {
                fetch('/api/business-intelligence')
                    .then(response => response.json())
                    .then(data => {
                        updateTrends(data.trends);
                        updateCharts(data.data);
                        updateOpportunities(data.opportunities);
                        updateInsights(data.summary);
                    })
                    .catch(error => console.error('Error:', error));
            }

            function updateTrends(trends) {
                const trendsHTML = `
                    <div class="bi-card">
                        <h3>💰 Payment Volume Trend</h3>
                        <div class="metric-big ${getTrendClass(trends.payment_trend.direction)}">
                            ${trends.payment_trend.direction.toUpperCase()}
                        </div>
                        <p>Change: ${trends.payment_trend.change_pct.toFixed(2)}%</p>
                        <p>Strength: ${trends.payment_trend.strength.toFixed(1)}/100</p>
                    </div>
                    <div class="bi-card">
                        <h3>👥 Account Growth Trend</h3>
                        <div class="metric-big ${getTrendClass(trends.account_growth_trend.direction)}">
                            ${trends.account_growth_trend.direction.toUpperCase()}
                        </div>
                        <p>Change: ${trends.account_growth_trend.change_pct.toFixed(2)}%</p>
                        <p>Strength: ${trends.account_growth_trend.strength.toFixed(1)}/100</p>
                    </div>
                    <div class="bi-card">
                        <h3>🎯 Business Opportunity</h3>
                        <div class="metric-big ${getTrendClass(trends.business_score_trend.direction)}">
                            ${trends.business_score_trend.direction.toUpperCase()}
                        </div>
                        <p>Score Change: ${trends.business_score_trend.change_pct.toFixed(2)}%</p>
                        <p>Market Correlation: ${(trends.price_correlation * 100).toFixed(1)}%</p>
                    </div>
                `;
                document.getElementById('trendsGrid').innerHTML = trendsHTML;
            }

            function getTrendClass(direction) {
                switch(direction) {
                    case 'increasing': return 'trend-up';
                    case 'decreasing': return 'trend-down';
                    default: return 'trend-stable';
                }
            }

            function updateCharts(data) {
                if (!data || data.length === 0) return;

                const dates = data.map(d => d.date);
                const payments = data.map(d => d.payments);
                const accounts = data.map(d => d.accounts_created);
                const scores = data.map(d => d.business_opportunity_score);

                paymentsChart.data.labels = dates;
                paymentsChart.data.datasets[0].data = payments;
                paymentsChart.update();

                accountsChart.data.labels = dates;
                accountsChart.data.datasets[0].data = accounts;
                accountsChart.update();

                opportunityChart.data.labels = dates;
                opportunityChart.data.datasets[0].data = scores;
                opportunityChart.update();
            }

            function updateOpportunities(opportunities) {
                if (!opportunities || opportunities.length === 0) {
                    document.getElementById('opportunitiesContainer').innerHTML = 
                        '<div class="insight-box"><h3>🎯 No Critical Opportunities Detected</h3><p>System monitoring for business opportunities...</p></div>';
                    return;
                }

                const oppsHTML = opportunities.map(opp => `
                    <div class="opportunity-card">
                        <h4>🎯 ${opp.opportunity_type.replace(/_/g, ' ').toUpperCase()}</h4>
                        <p><strong>${opp.description}</strong></p>
                        <p>💰 ${opp.potential_value}</p>
                        <p>📊 Confidence: ${(opp.confidence_score * 100).toFixed(0)}%</p>
                    </div>
                `).join('');

                document.getElementById('opportunitiesContainer').innerHTML = 
                    '<div class="insight-box"><h3>🎯 Business Opportunities Detected</h3>' + oppsHTML + '</div>';
            }

            function updateInsights(summary) {
                if (!summary) return;

                const insightsHTML = `
                    <div class="insight-box">
                        <h3>📋 Business Summary</h3>
                        <p><strong>Current Daily Payments:</strong> ${summary.latest_payments?.toLocaleString() || 'Loading...'}</p>
                        <p><strong>Average Daily Payments:</strong> ${summary.avg_daily_payments?.toLocaleString() || 'Loading...'}</p>
                        <p><strong>New Accounts Today:</strong> ${summary.latest_accounts_created?.toLocaleString() || 'Loading...'}</p>
                        <p><strong>Current Business Score:</strong> ${summary.current_business_score?.toFixed(1) || 'Loading...'}/100</p>
                        <p><strong>Data Range:</strong> ${summary.date_range || 'Loading...'}</p>
                        <p><strong>Analysis Points:</strong> ${summary.data_points || 0} days of data</p>
                    </div>
                `;
                document.getElementById('insightsContainer').innerHTML = insightsHTML;
            }

            function exportData() {
                window.open('/api/export-csv', '_blank');
            }

            // Initialize
            initCharts();
            refreshBI();
            
            // Auto refresh every 5 minutes
            setInterval(refreshBI, 300000);
        </script>
    </body>
    </html>
    ''')

@app.route('/api/business-intelligence')
def api_business_intelligence():
    """Get comprehensive business intelligence data"""
    try:
        trends_data = bi_system.get_historical_trends(30)
        
        # Get recent opportunities
        conn = sqlite3.connect(bi_system.business_db)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT opportunity_type, description, potential_value, confidence_score
            FROM business_opportunities 
            WHERE date >= date('now', '-7 days')
            ORDER BY confidence_score DESC, created_at DESC
            LIMIT 10
        ''')
        opportunities = [dict(zip([col[0] for col in cursor.description], row)) 
                        for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            "status": "success",
            "timestamp": datetime.datetime.now().isoformat(),
            "trends": trends_data.get('trends', {}),
            "data": trends_data.get('data', []),
            "summary": trends_data.get('summary', {}),
            "opportunities": opportunities,
            "source": "Funny Mirrors Business Intelligence System"
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/export-csv')
def export_csv():
    """Export historical data as CSV"""
    conn = sqlite3.connect(bi_system.business_db)
    df = pd.read_sql_query('''
        SELECT * FROM daily_business_metrics 
        ORDER BY date DESC
    ''', conn)
    conn.close()
    
    # Convert to CSV
    csv_data = df.to_csv(index=False)
    
    response = app.response_class(
        csv_data,
        mimetype='text/csv',
        headers={"Content-disposition": "attachment; filename=funny_mirrors_xrpl_business_data.csv"}
    )
    return response

if __name__ == "__main__":
    print("🏢" * 60)
    print("🏢 FUNNY MIRRORS BUSINESS INTELLIGENCE SYSTEM")
    print(f"🏢 Server: 173.234.25.130:5102")
    print(f"🏢 Historical Analytics: 30-day trends")
    print(f"🏢 Business Opportunities: Real-time detection")
    print("🏢" * 60)
    
    # Start initial data collection
    bi_system.collect_historical_data()
    
    app.run(host="173.234.25.130", port=5102, debug=False)
