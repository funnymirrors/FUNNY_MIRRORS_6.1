#!/bin/bash
# Localhost Port Security Monitor
# Ensures only required services are bound to localhost

LOG_FILE="/var/log/localhost_security.log"

log_message() {
    echo "$(date): $1" | tee -a $LOG_FILE
}

check_localhost_security() {
    log_message "Checking localhost port security..."
    
    # Get current localhost bindings
    LOCALHOST_PORTS=$(lsof -i -P -n | grep LISTEN | grep "127.0.0" | grep -v ":22\|:53")
    
    if [ -n "$LOCALHOST_PORTS" ]; then
        log_message "⚠️  Unexpected localhost bindings detected:"
        echo "$LOCALHOST_PORTS" | while read line; do
            log_message "   $line"
        done
        
        # Check for VS Code server specifically
        if echo "$LOCALHOST_PORTS" | grep -q ":38913"; then
            VS_CODE_ACTIVE=$(pgrep -f "code.*server" | wc -l)
            if [ "$VS_CODE_ACTIVE" -eq 0 ]; then
                log_message "🔧 VS Code server running but no active session - considering shutdown"
                # Could add automatic cleanup here
            fi
        fi
    else
        log_message "✅ No unexpected localhost bindings found"
    fi
}

check_required_services() {
    log_message "Verifying required localhost services..."
    
    # Check DNS resolver
    if lsof -i :53 | grep -q "127.0.0.53\|127.0.0.54"; then
        log_message "✅ DNS resolver properly bound to localhost"
    else
        log_message "⚠️  DNS resolver not found on expected localhost binding"
    fi
    
    # Check SSH availability
    if lsof -i :22 >/dev/null 2>&1; then
        log_message "✅ SSH server available"
    else
        log_message "🚨 SSH server not accessible - CRITICAL"
    fi
}

generate_security_report() {
    log_message "Generating localhost security report..."
    
    echo "=== LOCALHOST SECURITY REPORT ===" > /tmp/localhost_security_report.txt
    echo "Generated: $(date)" >> /tmp/localhost_security_report.txt
    echo "" >> /tmp/localhost_security_report.txt
    
    echo "LOCALHOST SERVICES:" >> /tmp/localhost_security_report.txt
    lsof -i -P -n | grep LISTEN | grep -E "(127.0.0|::1)" >> /tmp/localhost_security_report.txt
    
    echo "" >> /tmp/localhost_security_report.txt
    echo "EXTERNAL SERVICES:" >> /tmp/localhost_security_report.txt
    lsof -i -P -n | grep LISTEN | grep -E "(0.0.0.0|173.234.25.130|\*:)" | wc -l | xargs echo "Total external services:" >> /tmp/localhost_security_report.txt
    
    cp /tmp/localhost_security_report.txt /root/Funny-Mirrors-4.2.0/localhost_security_report.txt
    log_message "📊 Security report saved to localhost_security_report.txt"
}

main() {
    log_message "🔐 Starting localhost security check"
    
    check_localhost_security
    check_required_services
    generate_security_report
    
    log_message "✅ Localhost security check complete"
}

main "$@"
