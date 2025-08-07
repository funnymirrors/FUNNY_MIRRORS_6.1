#!/usr/bin/env python3
"""
🚀 FUNNY MIRRORS LLC - PURE PRODUCTION VALIDATOR ANALYTICS 🚀
NO FLASK DEVELOPMENT SERVER - PURE GUNICORN PRODUCTION ONLY!
"""

from flask import Flask, render_template_string, jsonify
import requests
import json
from datetime import datetime
import threading
import time
import os

# PRODUCTION ONLY - NO DEVELOPMENT SERVER ALLOWED
if __name__ == '__main__':
    print("❌ DIRECT EXECUTION BLOCKED!")
    print("🚀 Use: gunicorn validator_analytics_production:app")
    print("🔥 NO FLASK DEVELOPMENT SERVER ALLOWED!")
    exit(1)

app = Flask(__name__)

# Store analytics data
analytics_data = {
    'current_metrics': {},
    'transaction_history': [],
    'peak_metrics': {},
    'last_update': None
}

def fetch_validator_data():
    """Fetch data from the XRPL validator - SERVER IP ONLY"""
    try:
        response = requests.post(
            'http://173.234.25.130:5005',
            headers={'Content-Type': 'application/json'},
            json={'method': 'server_info'},
            timeout=5
        )
        return response.json()
    except Exception as e:
        # Fallback to localhost if server IP fails during transition
        try:
            response = requests.post(
                'http://173.234.25.130:5005',
                headers={'Content-Type': 'application/json'},
                json={'method': 'server_info'},
                timeout=5
            )
            return response.json()
        except:
            return {'error': f'Both server IP and localhost failed: {str(e)}'}

def update_analytics():
    """Update analytics data continuously"""
    while True:
        try:
            data = fetch_validator_data()
            if 'result' in data:
                info = data['result']['info']
                
                # Update current metrics
                analytics_data['current_metrics'] = info
                analytics_data['last_update'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
                
                # Track transaction metrics
                load_info = info.get('load', {})
                job_types = load_info.get('job_types', [])
                
                # Find transaction-related jobs
                transaction_metrics = {}
                for job in job_types:
                    job_type = job.get('job_type', '')
                    if 'transaction' in job_type.lower():
                        transaction_metrics[job_type] = {
                            'current_tps': job.get('per_second', 0),
                            'peak_time_ms': job.get('peak_time', 0),
                            'avg_time_ms': job.get('avg_time', 0)
                        }
                
                # Update peak metrics
                for job_type, metrics in transaction_metrics.items():
                    if job_type not in analytics_data['peak_metrics']:
                        analytics_data['peak_metrics'][job_type] = {
                            'highest_tps': metrics['current_tps'],
                            'lowest_tps': metrics['current_tps'],
                            'max_peak_time': metrics['peak_time_ms']
                        }
                    else:
                        peak = analytics_data['peak_metrics'][job_type]
                        peak['highest_tps'] = max(peak['highest_tps'], metrics['current_tps'])
                        if metrics['current_tps'] > 0:
                            peak['lowest_tps'] = min(peak['lowest_tps'], metrics['current_tps'])
                        peak['max_peak_time'] = max(peak['max_peak_time'], metrics['peak_time_ms'])
                
                # Store transaction history (keep last 50 entries)
                analytics_data['transaction_history'].append({
                    'timestamp': datetime.now().strftime('%H:%M:%S'),
                    'metrics': transaction_metrics
                })
                if len(analytics_data['transaction_history']) > 50:
                    analytics_data['transaction_history'].pop(0)
                    
        except Exception as e:
            print(f"Error updating analytics: {e}")
        
        time.sleep(10)  # Update every 10 seconds

@app.route('/')
def dashboard():
    """Main dashboard with enhanced analytics - PRODUCTION ONLY"""
    data = analytics_data['current_metrics']
    
    if not data:
        return """
        <html>
        <head><title>🚀 Funny Mirrors LLC - Loading</title></head>
        <body style="background: #0a0a0a; color: #00ff41; font-family: monospace; text-align: center; padding: 50px;">
        <h1>🔄 Loading validator data...</h1>
        <p>🚀 PURE PRODUCTION GUNICORN SERVER</p>
        <p>❌ NO FLASK DEVELOPMENT WARNINGS!</p>
        <script>setTimeout(() => location.reload(), 3000);</script>
        </body>
        </html>
        """
    
    # Calculate uptime in human-readable format
    uptime_seconds = data.get('uptime', 0)
    uptime_hours = uptime_seconds / 3600
    uptime_days = uptime_hours / 24
    
    # Get transaction analytics
    load_info = data.get('load', {})
    job_types = load_info.get('job_types', [])
    
    # Extract transaction metrics
    transaction_jobs = [job for job in job_types if 'transaction' in job.get('job_type', '').lower()]
    
    template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🚀 Funny Mirrors LLC - PRODUCTION Validator Analytics</title>
        <meta http-equiv="refresh" content="10">
        <style>
            body { 
                font-family: 'Courier New', monospace; 
                background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
                color: #00ff41; 
                margin: 0; 
                padding: 20px;
                min-height: 100vh;
            }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { 
                text-align: center; 
                border: 2px solid #00ff41; 
                padding: 20px; 
                margin-bottom: 30px;
                background: rgba(0, 255, 65, 0.1);
                border-radius: 10px;
            }
            .production-badge {
                background: #00ff00;
                color: #000;
                padding: 5px 15px;
                border-radius: 20px;
                font-weight: bold;
                margin: 10px;
                display: inline-block;
            }
            .metrics-grid { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
                gap: 20px; 
                margin-bottom: 30px;
            }
            .metric-box { 
                border: 1px solid #00ff41; 
                padding: 15px; 
                border-radius: 8px;
                background: rgba(0, 255, 65, 0.05);
            }
            .metric-title { 
                color: #ffaa00; 
                font-weight: bold; 
                margin-bottom: 10px;
                font-size: 1.2em;
            }
            .value { font-size: 1.5em; color: #00ffff; }
            .status-proposing { color: #00ff00; font-weight: bold; }
            .status-other { color: #ffaa00; }
            .transaction-table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }
            .transaction-table th, .transaction-table td {
                border: 1px solid #00ff41;
                padding: 10px;
                text-align: left;
            }
            .transaction-table th {
                background: rgba(0, 255, 65, 0.2);
                color: #ffaa00;
            }
            .high-volume { color: #00ff00; font-weight: bold; }
            .low-volume { color: #ff6600; }
            .medium-volume { color: #ffaa00; }
            .update-time { 
                text-align: center; 
                color: #888; 
                margin-top: 20px;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 FUNNY MIRRORS LLC - VALIDATOR ANALYTICS 🍺</h1>
                <div class="production-badge">✅ PURE GUNICORN PRODUCTION</div>
                <div class="production-badge">❌ NO FLASK WARNINGS</div>
                <h2>Elite XRPL Validator Performance Monitor</h2>
                <p><strong>Validator:</strong> {{ data.get('pubkey_validator', 'Unknown') }}</p>
                <p><strong>Host ID:</strong> {{ data.get('hostid', 'Unknown') }}</p>
            </div>
            
            <div class="metrics-grid">
                <div class="metric-box">
                    <div class="metric-title">🎯 VALIDATOR STATUS</div>
                    <div class="value {% if data.get('server_state') == 'proposing' %}status-proposing{% else %}status-other{% endif %}">
                        {{ data.get('server_state', 'Unknown').upper() }}
                    </div>
                    {% if data.get('server_state') == 'proposing' %}
                    <p>✅ Actively participating in consensus!</p>
                    {% endif %}
                </div>
                
                <div class="metric-box">
                    <div class="metric-title">⏰ UPTIME</div>
                    <div class="value">{{ "%.1f"|format(uptime_days) }} days</div>
                    <p>{{ "%.1f"|format(uptime_hours) }} hours ({{ data.get('uptime', 0) }} seconds)</p>
                </div>
                
                <div class="metric-box">
                    <div class="metric-title">🌐 NETWORK</div>
                    <div class="value">{{ data.get('peers', 0) }} peers</div>
                    <p>Validation Quorum: {{ data.get('validation_quorum', 0) }}</p>
                </div>
                
                <div class="metric-box">
                    <div class="metric-title">📊 LEDGERS</div>
                    <div class="value">{{ data.get('complete_ledgers', 'Unknown') }}</div>
                    <p>Current Seq: {{ data.get('validated_ledger', {}).get('seq', 'Unknown') }}</p>
                </div>
                
                <div class="metric-box">
                    <div class="metric-title">🔧 SYSTEM</div>
                    <div class="value">{{ data.get('load', {}).get('threads', 0) }} threads</div>
                    <p>IO Latency: {{ data.get('io_latency_ms', 0) }}ms</p>
                    <p>Build: {{ data.get('build_version', 'Unknown') }}</p>
                </div>
                
                <div class="metric-box">
                    <div class="metric-title">📈 PERFORMANCE</div>
                    <div class="value">{{ data.get('node_size', 'Unknown').upper() }}</div>
                    <p>Load Factor: {{ data.get('load', {}).get('threads', 0) }}</p>
                    <p>Disconnects: {{ data.get('peer_disconnects', 0) }}</p>
                </div>
            </div>
            
            <div class="metric-box">
                <div class="metric-title">💼 TRANSACTION ANALYTICS - HIGH/LOW VOLUME TRACKING</div>
                <table class="transaction-table">
                    <thead>
                        <tr>
                            <th>Transaction Type</th>
                            <th>Current TPS</th>
                            <th>Peak Time (ms)</th>
                            <th>Avg Time (ms)</th>
                            <th>Volume Status</th>
                            <th>Historical Peak TPS</th>
                            <th>Historical Low TPS</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for job in transaction_jobs %}
                        {% set current_tps = job.get('per_second', 0) %}
                        {% set peak_info = analytics_data.get('peak_metrics', {}).get(job.get('job_type', ''), {}) %}
                        <tr>
                            <td>{{ job.get('job_type', 'Unknown') }}</td>
                            <td class="value">{{ current_tps }}</td>
                            <td>{{ job.get('peak_time', 'N/A') }}</td>
                            <td>{{ job.get('avg_time', 'N/A') }}</td>
                            <td class="{% if current_tps > 20 %}high-volume{% elif current_tps > 5 %}medium-volume{% else %}low-volume{% endif %}">
                                {% if current_tps > 20 %}🔥 HIGH VOLUME
                                {% elif current_tps > 5 %}⚡ MEDIUM VOLUME
                                {% else %}📊 LOW VOLUME
                                {% endif %}
                            </td>
                            <td class="high-volume">{{ peak_info.get('highest_tps', current_tps) }}</td>
                            <td class="low-volume">{{ peak_info.get('lowest_tps', current_tps) }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            
            <div class="metric-box">
                <div class="metric-title">⚡ ALL SYSTEM OPERATIONS (REAL-TIME)</div>
                <table class="transaction-table">
                    <thead>
                        <tr>
                            <th>Operation Type</th>
                            <th>Operations/Second</th>
                            <th>Peak Time (ms)</th>
                            <th>Avg Time (ms)</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for job in job_types %}
                        {% if job.get('per_second', 0) > 0 %}
                        <tr>
                            <td>{{ job.get('job_type', 'Unknown') }}</td>
                            <td class="value">{{ job.get('per_second', 0) }}</td>
                            <td>{{ job.get('peak_time', 'N/A') }}</td>
                            <td>{{ job.get('avg_time', 'N/A') }}</td>
                            <td class="{% if job.get('per_second', 0) > 100 %}high-volume{% elif job.get('per_second', 0) > 10 %}medium-volume{% else %}low-volume{% endif %}">
                                {% if job.get('per_second', 0) > 100 %}🚀 VERY ACTIVE
                                {% elif job.get('per_second', 0) > 10 %}⚡ ACTIVE  
                                {% else %}📊 NORMAL
                                {% endif %}
                            </td>
                        </tr>
                        {% endif %}
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            
            <div class="update-time">
                🔄 Last Updated: {{ analytics_data.get('last_update', 'Never') }} | 
                📊 Auto-refresh every 10 seconds |
                🎯 Tracking {{ analytics_data.get('transaction_history', [])|length }} data points |
                ✅ PURE GUNICORN PRODUCTION
            </div>
        </div>
    </body>
    </html>
    """
    
    return render_template_string(template, 
                                  data=data, 
                                  transaction_jobs=transaction_jobs, 
                                  job_types=job_types,
                                  uptime_days=uptime_days,
                                  uptime_hours=uptime_hours,
                                  analytics_data=analytics_data)

@app.route('/api/analytics')
def api_analytics():
    """API endpoint for analytics data"""
    return jsonify(analytics_data)

# Start the analytics updater when imported by Gunicorn
analytics_thread = threading.Thread(target=update_analytics, daemon=True)
analytics_thread.start()
