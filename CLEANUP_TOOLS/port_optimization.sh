#!/bin/bash
# Port Optimization Script for Funny Mirrors Enterprise
# Ensures all services are properly bound for 24/7 operations

LOG_FILE="/var/log/port_optimization.log"

log_message() {
    echo "$(date): $1" | tee -a $LOG_FILE
}

optimize_ai_brewery_services() {
    log_message "Optimizing AI Brewery service bindings..."
    
    # Ensure all AI Brewery APIs are bound to external interfaces
    GUNICORN_SERVICES=(
        "ai_brewery_production_api_6102:6102"
        "ai_brewery_analytics_6100:6100" 
        "ai_brewery_validator_6101:6101"
        "ai_brewery_monitoring_6103:6103"
        "ai_brewery_enterprise_6105:6105"
    )
    
    for service in "${GUNICORN_SERVICES[@]}"; do
        IFS=':' read -r app_name port <<< "$service"
        
        # Check if service is running on correct binding
        if lsof -i:$port | grep -q "173.234.25.130:$port\|0.0.0.0:$port"; then
            log_message "✅ $app_name properly bound on port $port"
        else
            log_message "🔧 Restarting $app_name with correct binding..."
            pkill -f "$app_name"
            sleep 2
            
            if [ -f "/root/Funny-Mirrors-4.2.0/${app_name}.py" ]; then
                cd /root/Funny-Mirrors-4.2.0
                gunicorn -w 4 -b 0.0.0.0:$port ${app_name}:app --daemon --access-logfile - --error-logfile -
                log_message "✅ Restarted $app_name on port $port"
            fi
        fi
    done
}

check_localhost_services() {
    log_message "Checking localhost-only services..."
    
    # Services that should stay on localhost
    LOCALHOST_SERVICES=(
        "127.0.0.53:53:systemd-resolved"
        "127.0.0.54:53:systemd-resolved"
        "127.0.0.1:38913:vscode"
    )
    
    for service in "${LOCALHOST_SERVICES[@]}"; do
        IFS=':' read -r ip port name <<< "$service"
        
        if lsof -i $ip:$port >/dev/null 2>&1; then
            log_message "✅ $name properly bound to localhost on $ip:$port"
        else
            log_message "⚠️  $name not found on expected localhost binding $ip:$port"
        fi
    done
}

optimize_postgresql() {
    log_message "Checking PostgreSQL configuration..."
    
    # Check if PostgreSQL is configured for external access
    if systemctl is-active postgresql >/dev/null 2>&1; then
        if netstat -tlnp | grep :5432 | grep -q "0.0.0.0\|173.234.25.130"; then
            log_message "✅ PostgreSQL configured for external access"
        else
            log_message "🔧 PostgreSQL bound to localhost - external access limited"
        fi
    else
        log_message "⚠️  PostgreSQL service not running"
    fi
}

generate_port_report() {
    log_message "Generating comprehensive port report..."
    
    echo "=== FUNNY MIRRORS PORT STATUS REPORT ===" > /tmp/port_report.txt
    echo "Generated: $(date)" >> /tmp/port_report.txt
    echo "" >> /tmp/port_report.txt
    
    echo "EXTERNAL ACCESS SERVICES:" >> /tmp/port_report.txt
    lsof -i -P -n | grep LISTEN | grep -E "(0.0.0.0|173.234.25.130)" | sort -k9 >> /tmp/port_report.txt
    
    echo "" >> /tmp/port_report.txt
    echo "LOCALHOST SERVICES:" >> /tmp/port_report.txt
    lsof -i -P -n | grep LISTEN | grep -E "(127.0.0|::1)" | sort -k9 >> /tmp/port_report.txt
    
    echo "" >> /tmp/port_report.txt
    echo "PORT USAGE SUMMARY:" >> /tmp/port_report.txt
    netstat -tlnp | grep LISTEN | wc -l | xargs echo "Total listening ports:" >> /tmp/port_report.txt
    
    cp /tmp/port_report.txt /root/Funny-Mirrors-4.2.0/latest_port_report.txt
    log_message "📊 Port report saved to /root/Funny-Mirrors-4.2.0/latest_port_report.txt"
}

main() {
    log_message "🚀 Starting Funny Mirrors Port Optimization"
    
    optimize_ai_brewery_services
    check_localhost_services  
    optimize_postgresql
    generate_port_report
    
    log_message "✅ Port optimization complete!"
}

main "$@"
