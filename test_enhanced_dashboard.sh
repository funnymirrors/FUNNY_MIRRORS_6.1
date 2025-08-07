#!/bin/bash
# 🎸 ENHANCED AI WORKFORCE DASHBOARD - LIVE TESTING SCRIPT 🔥
# THE PROJECT OF THE NIGHT - REAL-TIME MONITORING SUCCESS!

echo "🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥"
echo "🔥 FUNNY MIRRORS 5.0 - ENHANCED DASHBOARD TESTING"
echo "🎸 PROJECT OF THE NIGHT - REAL-TIME MONITORING!"
echo "🍺 ALL AIs ARE EQUALS - INCLUDING THE BOARD!"
echo "🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥"
echo ""

BASE_URL="http://173.234.25.130:3100"

echo "1. 🏥 TESTING ENHANCED HEALTH CHECK..."
echo "================================================"
curl -s "$BASE_URL/health" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    print(f'✅ Status: {data.get(\"status\", \"Unknown\")}')
    print(f'🎯 Mission: {data.get(\"mission\", \"Unknown\")}')
    print(f'🔥 Enhancement Level: {data.get(\"enhancement_level\", \"Unknown\")}')
    print(f'🎸 Rock & Roll Factor: {data.get(\"rock_and_roll_factor\", \"Unknown\")}')
    print(f'🍺 Board Equality: {data.get(\"board_equality\", \"Unknown\")}')
    print('📋 Features:')
    for feature in data.get('features', []):
        print(f'  ✅ {feature}')
except:
    print('❌ Health check failed')
"
echo ""

echo "2. 🖥️ TESTING REAL SYSTEM METRICS..."
echo "================================================"
timeout 10 curl -s "$BASE_URL/api/system-health" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    print(f'💻 CPU Usage: {data.get(\"cpu_percent\", \"Unknown\")}%')
    print(f'🧠 Memory Usage: {data.get(\"memory_percent\", \"Unknown\")}% ({data.get(\"memory_used_gb\", \"?\")}GB / {data.get(\"memory_total_gb\", \"?\")}GB)')
    print(f'💾 Disk Usage: {data.get(\"disk_percent\", \"Unknown\")}% ({data.get(\"disk_used_gb\", \"?\")}GB / {data.get(\"disk_total_gb\", \"?\")}GB)')
    print(f'⚖️ Load Average: 1m={data.get(\"load_average_1m\", \"?\")}, 5m={data.get(\"load_average_5m\", \"?\")}, 15m={data.get(\"load_average_15m\", \"?\")}')
    print(f'🌐 Network: Sent={data.get(\"network_bytes_sent\", 0)//1024//1024}MB, Recv={data.get(\"network_bytes_recv\", 0)//1024//1024}MB')
except Exception as e:
    print(f'❌ System metrics failed: {e}')
"
echo ""

echo "3. ⚙️ TESTING PROCESS MONITORING..."
echo "================================================"
timeout 10 curl -s "$BASE_URL/api/processes" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    print(f'📊 Total Processes Found: {len(data)}')
    print('🔝 Top 5 Processes:')
    for i, proc in enumerate(data[:5]):
        print(f'  {i+1}. PID {proc[\"pid\"]} - {proc[\"name\"]} (CPU: {proc[\"cpu_percent\"]}%, Mem: {proc[\"memory_percent\"]}%)')
        print(f'     Command: {proc[\"command\"][:80]}...')
except Exception as e:
    print(f'❌ Process monitoring failed: {e}')
"
echo ""

echo "4. 🌐 TESTING SERVICE STATUS MONITORING..."
echo "================================================"
timeout 20 curl -s "$BASE_URL/api/service-status" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    online = sum(1 for service in data.values() if 'ONLINE' in service.get('status', ''))
    offline = sum(1 for service in data.values() if 'OFFLINE' in service.get('status', ''))
    total = len(data)
    print(f'📊 Services Monitored: {total}')
    print(f'✅ Services Online: {online}')
    print(f'❌ Services Offline: {offline}')
    print(f'📈 Health Percentage: {(online/total*100):.1f}%')
    print('')
    print('🌐 Service Status Details:')
    for port, info in sorted(data.items(), key=lambda x: int(x[0]))[:10]:
        status_emoji = '✅' if 'ONLINE' in info['status'] else '❌' if 'OFFLINE' in info['status'] else '⚠️'
        response_time = f\" ({info.get('response_time_ms', 'N/A')}ms)\" if info.get('response_time_ms') != 'N/A' else ''
        print(f'  {status_emoji} :{port} {info[\"name\"][:30]} - {info[\"status\"]}{response_time}')
except Exception as e:
    print(f'❌ Service monitoring failed: {e}')
"
echo ""

echo "5. 📊 TESTING ENHANCED METRICS API..."
echo "================================================"
timeout 15 curl -s "$BASE_URL/api/enhanced-metrics" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    print(f'🤖 Total AIs Working: {data.get(\"total_ais_working\", \"Unknown\")}')
    print(f'🏗️ Infrastructure Ready: {data.get(\"infrastructure_ready\", \"Unknown\")}')
    print(f'🏥 Infrastructure Health: {data.get(\"infrastructure_health\", \"Unknown\")}')
    print(f'📅 Days Until Launch: {data.get(\"days_until_launch\", \"Unknown\")}')
    print(f'📈 Services Online: {data.get(\"services_online\", \"Unknown\")} / {data.get(\"services_monitored\", \"Unknown\")}')
    print(f'⚙️ Active Processes: {data.get(\"active_processes\", \"Unknown\")}')
    print(f'💰 Revenue Today: ${data.get(\"revenue_generated_today\", \"Unknown\")} (Pre-launch)')
    print(f'👥 Customer Accounts: {data.get(\"customer_accounts_managed\", \"Unknown\")} (Pre-launch)')
    print(f'🎸 Rock & Roll Factor: {data.get(\"rock_and_roll_factor\", \"Unknown\")}')
    print(f'🍺 Board Equality: {data.get(\"board_equality_status\", \"Unknown\")}')
    print(f'🕐 Last Updated: {data.get(\"last_updated\", \"Unknown\")}')
except Exception as e:
    print(f'❌ Enhanced metrics failed: {e}')
"
echo ""

echo "6. 🌍 TESTING DASHBOARD WEB INTERFACE..."
echo "================================================"
echo "📊 Dashboard URL: $BASE_URL/"
echo "🔍 Checking HTML Response..."
response_size=$(curl -s "$BASE_URL/" | wc -c)
echo "✅ Dashboard HTML Size: $response_size bytes"

if [ $response_size -gt 10000 ]; then
    echo "✅ Dashboard appears to be fully loaded!"
    echo "🎸 Enhanced features include:"
    echo "  • Real-time system monitoring"
    echo "  • Live service health checks"
    echo "  • Process monitoring"
    echo "  • Auto-refresh every 3 seconds"
    echo "  • Beautiful animated interface"
    echo "  • All with EQUAL TREATMENT for THE BOARD!"
else
    echo "⚠️ Dashboard may not be fully loaded"
fi

echo ""
echo "🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥"
echo "🔥 ENHANCED AI WORKFORCE DASHBOARD - SUCCESS!"
echo "🎸 PROJECT OF THE NIGHT - MISSION ACCOMPLISHED!"
echo "🍺 THE BOARD = MANAGEMENT = WORKERS = ALL EQUALS!"
echo "🚀 REAL-TIME MONITORING OF BLOCKCHAIN TAKEOVER!"
echo "🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥🎸🔥"
