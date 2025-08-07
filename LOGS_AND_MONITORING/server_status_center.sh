#!/bin/bash
# 🚀 FUNNY MIRRORS SERVER STATUS COMMAND CENTER
# Complete server health and monitoring solution

echo "🚀 FUNNY MIRRORS SERVER STATUS COMMAND CENTER"
echo "=============================================="
echo ""

# Function to show menu
show_menu() {
    echo "Available Commands:"
    echo "1. 📊 Full Status Report (Recommended)"
    echo "2. 🔍 Quick Health Check"
    echo "3. 📋 List All Running Services"
    echo "4. 🔧 Check Critical Services Only"
    echo "5. 📈 System Resource Usage"
    echo "6. 🌐 Open Web Dashboard"
    echo "7. 📄 View Last Status Report"
    echo "8. 🔄 Start 24/7 Monitoring"
    echo "9. ❌ Exit"
    echo ""
}

# Function for full status report
full_status() {
    echo "🔍 Running comprehensive server status check..."
    echo ""
    python3 /root/FUNNY_MIRRORS-5/server_status_check.py
}

# Function for quick health check
quick_health() {
    echo "⚡ Quick Health Check:"
    echo "======================"
    
    # Check critical ports quickly
    critical_ports=(22 5432 6102 6100 6101 6103 6105 3004 5003 4000 8002 8100)
    running=0
    total=${#critical_ports[@]}
    
    for port in "${critical_ports[@]}"; do
        if lsof -i:$port > /dev/null 2>&1; then
            ((running++))
        fi
    done
    
    health_percent=$((running * 100 / total))
    
    echo "Critical Services: $running/$total running"
    echo "Health Score: $health_percent%"
    
    if [ $health_percent -ge 95 ]; then
        echo "Status: ✅ Excellent"
    elif [ $health_percent -ge 85 ]; then
        echo "Status: 🟡 Good"
    elif [ $health_percent -ge 70 ]; then
        echo "Status: ⚠️  Warning"
    else
        echo "Status: ❌ Critical"
    fi
    
    echo ""
    echo "💻 System Resources:"
    echo "Memory: $(free | awk 'FNR==2{printf "%.1f%%", $3/($3+$4)*100}')"
    echo "CPU: $(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)%"
    echo "Disk: $(df -h / | awk 'FNR==2{print $5}')"
}

# Function to list all running services
list_services() {
    echo "📋 All Running Services:"
    echo "========================"
    echo ""
    lsof -i -P -n | grep LISTEN | awk '{print $1, $2, $9}' | sort -k3 -n
}

# Function to check critical services only
check_critical() {
    echo "🔥 Critical Services Status:"
    echo "============================"
    
    declare -A critical_services=(
        [22]="SSH Server"
        [5432]="PostgreSQL Database"
        [6102]="AI Brewery Main API"
        [6100]="AI Brewery Analytics"
        [6101]="AI Brewery Validator"
        [6103]="AI Brewery Monitoring"
        [6105]="AI Brewery Enterprise"
        [3004]="GitKraken MCP Server"
        [5003]="Primary Dashboard"
        [4000]="Cryptocurrency API"
        [8002]="Business Intelligence API"
        [8100]="Real-time Data Collector"
    )
    
    for port in "${!critical_services[@]}"; do
        service_name="${critical_services[$port]}"
        if lsof -i:$port > /dev/null 2>&1; then
            echo "   ✅ Port $port: $service_name - RUNNING"
        else
            echo "   ❌ Port $port: $service_name - STOPPED"
        fi
    done
}

# Function to show system resources
system_resources() {
    echo "📈 System Resource Usage:"
    echo "========================="
    echo ""
    echo "💾 Memory Usage:"
    free -h
    echo ""
    echo "⚡ CPU Usage:"
    top -bn1 | head -3
    echo ""
    echo "💽 Disk Usage:"
    df -h /
    echo ""
    echo "🔢 Process Count:"
    echo "Total Processes: $(ps aux | wc -l)"
    echo "Python Processes: $(ps aux | grep python | grep -v grep | wc -l)"
    echo "Gunicorn Processes: $(ps aux | grep gunicorn | grep -v grep | wc -l)"
    echo "Node.js Processes: $(ps aux | grep node | grep -v grep | wc -l)"
}

# Function to open web dashboard
open_dashboard() {
    echo "🌐 Opening Web Dashboard..."
    echo ""
    echo "Dashboard available at:"
    echo "file:///root/FUNNY_MIRRORS-5/server_status_dashboard.html"
    echo ""
    echo "You can open this file in any web browser to view the dashboard."
}

# Function to view last status report
view_last_report() {
    if [ -f "/root/FUNNY_MIRRORS-5/latest_server_status.json" ]; then
        echo "📄 Last Status Report:"
        echo "====================="
        cat /root/FUNNY_MIRRORS-5/latest_server_status.json | jq . 2>/dev/null || cat /root/FUNNY_MIRRORS-5/latest_server_status.json
    else
        echo "❌ No previous status report found. Run option 1 first."
    fi
}

# Function to start 24/7 monitoring
start_monitoring() {
    echo "🔄 Starting 24/7 Service Monitoring..."
    echo ""
    
    if [ -f "/root/FUNNY_MIRRORS-5/24_7_service_monitor.sh" ]; then
        echo "Monitor script found. Starting in background..."
        nohup /root/FUNNY_MIRRORS-5/24_7_service_monitor.sh > /var/log/funny_mirrors_monitor.log 2>&1 &
        echo "✅ 24/7 monitoring started! Check logs at: /var/log/funny_mirrors_monitor.log"
    else
        echo "❌ Monitor script not found. Run option 1 first to generate it."
    fi
}

# Main menu loop
while true; do
    show_menu
    read -p "Enter your choice (1-9): " choice
    echo ""
    
    case $choice in
        1)
            full_status
            ;;
        2)
            quick_health
            ;;
        3)
            list_services
            ;;
        4)
            check_critical
            ;;
        5)
            system_resources
            ;;
        6)
            open_dashboard
            ;;
        7)
            view_last_report
            ;;
        8)
            start_monitoring
            ;;
        9)
            echo "👋 Goodbye! Keep those servers running smoothly!"
            exit 0
            ;;
        *)
            echo "❌ Invalid choice. Please enter 1-9."
            ;;
    esac
    
    echo ""
    read -p "Press Enter to return to menu..."
    echo ""
done
