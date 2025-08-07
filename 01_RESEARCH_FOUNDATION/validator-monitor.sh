#!/bin/bash
#
# FUNNY MIRRORS 5.0 - XRPL Validator Monitoring & Maintenance
# Elite Performance Monitoring for 99.59% Agreement Target
# Generated: January 21, 2025
#

set -euo pipefail

# Configuration
SCRIPT_NAME="validator-monitor.sh"
VERSION="5.0.0"
LOG_FILE="/opt/validator/logs/monitor.log"
METRICS_FILE="/opt/validator/logs/metrics.log"
ALERT_FILE="/opt/validator/logs/alerts.log"

# Thresholds
AGREEMENT_THRESHOLD=99.0  # Minimum agreement percentage
MEMORY_THRESHOLD=80       # Maximum memory usage percentage
DISK_THRESHOLD=85        # Maximum disk usage percentage
PEER_THRESHOLD=10        # Minimum peer count

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Logging function
log() {
    local level=$1
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${timestamp} [${level}] ${message}" | tee -a "${LOG_FILE}"
}

log_info() { log "INFO" "$*"; }
log_warn() { log "WARN" "${YELLOW}$*${NC}"; }
log_error() { log "ERROR" "${RED}$*${NC}"; }
log_success() { log "SUCCESS" "${GREEN}$*${NC}"; }

# Metrics logging
log_metric() {
    local metric="$1"
    local value="$2"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "${timestamp},${metric},${value}" >> "${METRICS_FILE}"
}

# Alert function
send_alert() {
    local severity="$1"
    local message="$2"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    # Log alert
    echo "${timestamp} [${severity}] ${message}" >> "${ALERT_FILE}"
    
    # Display alert
    case "$severity" in
        "CRITICAL")
            echo -e "${RED}🚨 CRITICAL ALERT: ${message}${NC}"
            ;;
        "WARNING")
            echo -e "${YELLOW}⚠️  WARNING: ${message}${NC}"
            ;;
        "INFO")
            echo -e "${BLUE}ℹ️  INFO: ${message}${NC}"
            ;;
    esac
    
    # Here you could add email/webhook notifications
    # curl -X POST webhook_url -d "alert=${severity}: ${message}"
}

# RPC call function
rippled_rpc() {
    local method="$1"
    local params="${2:-[{}]}"
    
    curl -s -X POST http://127.0.0.1:5005 \
        -H "Content-Type: application/json" \
        -d "{\"method\":\"${method}\",\"params\":${params}}" 2>/dev/null || echo "{}"
}

# Check if rippled is running
check_rippled_status() {
    if pgrep -f rippled > /dev/null; then
        log_metric "rippled_running" "1"
        return 0
    else
        log_metric "rippled_running" "0"
        send_alert "CRITICAL" "rippled process is not running"
        return 1
    fi
}

# Get server info
get_server_info() {
    local server_info=$(rippled_rpc "server_info")
    
    if [[ -z "$server_info" ]] || [[ "$server_info" == "{}" ]]; then
        send_alert "CRITICAL" "Unable to connect to rippled RPC"
        return 1
    fi
    
    echo "$server_info"
}

# Check validator status
check_validator_status() {
    log_info "Checking validator status..."
    
    local server_info=$(get_server_info)
    if [[ $? -ne 0 ]]; then
        return 1
    fi
    
    # Extract validation info
    local validation_key=$(echo "$server_info" | jq -r '.result.info.validation_public_key // "none"')
    local validation_seed=$(echo "$server_info" | jq -r '.result.info.validation_seed // "none"')
    local server_state=$(echo "$server_info" | jq -r '.result.info.server_state // "unknown"')
    local network_ledger=$(echo "$server_info" | jq -r '.result.info.validated_ledger.seq // 0')
    local complete_ledgers=$(echo "$server_info" | jq -r '.result.info.complete_ledgers // "none"')
    
    # Log metrics
    log_metric "validation_key_configured" "$([[ "$validation_key" != "none" ]] && echo "1" || echo "0")"
    log_metric "server_state" "$server_state"
    log_metric "network_ledger" "$network_ledger"
    
    # Check validation configuration
    if [[ "$validation_key" == "none" ]]; then
        send_alert "CRITICAL" "Validator key not configured"
        return 1
    fi
    
    # Check server state
    case "$server_state" in
        "full"|"validating"|"proposing")
            log_success "Server state: $server_state"
            ;;
        "syncing"|"tracking"|"connected")
            send_alert "WARNING" "Server state: $server_state (not fully synced)"
            ;;
        *)
            send_alert "CRITICAL" "Server state: $server_state (problematic)"
            return 1
            ;;
    esac
    
    # Check ledger sync
    if [[ "$network_ledger" -eq 0 ]]; then
        send_alert "CRITICAL" "Not synced to network (ledger: $network_ledger)"
        return 1
    fi
    
    log_info "Validator status check completed"
    return 0
}

# Check validation performance
check_validation_performance() {
    log_info "Checking validation performance..."
    
    local validators_info=$(rippled_rpc "validators")
    if [[ -z "$validators_info" ]] || [[ "$validators_info" == "{}" ]]; then
        send_alert "WARNING" "Unable to retrieve validators info"
        return 1
    fi
    
    # Extract validation metrics
    local validation_quorum=$(echo "$validators_info" | jq -r '.result.validation_quorum // 0')
    local trusted_count=$(echo "$validators_info" | jq -r '.result.trusted_validator_keys | length')
    local local_signing_key=$(echo "$validators_info" | jq -r '.result.signing_keys | keys[0] // "none"')
    
    # Log metrics
    log_metric "validation_quorum" "$validation_quorum"
    log_metric "trusted_validators" "$trusted_count"
    log_metric "local_validator_configured" "$([[ "$local_signing_key" != "none" ]] && echo "1" || echo "0")"
    
    # Check if we're validating
    if [[ "$local_signing_key" != "none" ]]; then
        log_success "Local validator is configured and active"
    else
        send_alert "WARNING" "Local validator not found in signing keys"
    fi
    
    # Check validation quorum
    if [[ "$validation_quorum" -lt 20 ]]; then
        send_alert "WARNING" "Low validation quorum: $validation_quorum"
    fi
    
    return 0
}

# Check peer connectivity
check_peer_connectivity() {
    log_info "Checking peer connectivity..."
    
    local peers_info=$(rippled_rpc "peers")
    if [[ -z "$peers_info" ]] || [[ "$peers_info" == "{}" ]]; then
        send_alert "WARNING" "Unable to retrieve peers info"
        return 1
    fi
    
    local peer_count=$(echo "$peers_info" | jq -r '.result.peers | length')
    local inbound_count=$(echo "$peers_info" | jq -r '[.result.peers[] | select(.inbound == true)] | length')
    local outbound_count=$(echo "$peers_info" | jq -r '[.result.peers[] | select(.inbound == false)] | length')
    
    # Log metrics
    log_metric "peer_count" "$peer_count"
    log_metric "inbound_peers" "$inbound_count"
    log_metric "outbound_peers" "$outbound_count"
    
    # Check peer count
    if [[ "$peer_count" -lt "$PEER_THRESHOLD" ]]; then
        send_alert "CRITICAL" "Low peer count: $peer_count (threshold: $PEER_THRESHOLD)"
        return 1
    elif [[ "$peer_count" -lt 20 ]]; then
        send_alert "WARNING" "Suboptimal peer count: $peer_count"
    fi
    
    log_success "Peer connectivity check completed (peers: $peer_count)"
    return 0
}

# Check system resources
check_system_resources() {
    log_info "Checking system resources..."
    
    # Memory usage
    local memory_info=$(free | grep '^Mem')
    local total_mem=$(echo $memory_info | awk '{print $2}')
    local used_mem=$(echo $memory_info | awk '{print $3}')
    local memory_percent=$((used_mem * 100 / total_mem))
    
    # Disk usage
    local disk_usage=$(df /opt/validator | tail -1 | awk '{print $5}' | sed 's/%//')
    
    # CPU load
    local cpu_load=$(uptime | awk -F'load average:' '{ print $2 }' | awk '{ print $1 }' | sed 's/,//')
    
    # Log metrics
    log_metric "memory_usage_percent" "$memory_percent"
    log_metric "disk_usage_percent" "$disk_usage"
    log_metric "cpu_load_1min" "$cpu_load"
    
    # Check memory
    if [[ "$memory_percent" -gt "$MEMORY_THRESHOLD" ]]; then
        send_alert "WARNING" "High memory usage: ${memory_percent}%"
    fi
    
    # Check disk
    if [[ "$disk_usage" -gt "$DISK_THRESHOLD" ]]; then
        send_alert "CRITICAL" "High disk usage: ${disk_usage}%"
    fi
    
    log_success "System resources check completed"
    return 0
}

# Check ledger validation
check_ledger_validation() {
    log_info "Checking recent ledger validations..."
    
    local server_info=$(get_server_info)
    if [[ $? -ne 0 ]]; then
        return 1
    fi
    
    local last_validated=$(echo "$server_info" | jq -r '.result.info.validated_ledger.seq // 0')
    local last_closed=$(echo "$server_info" | jq -r '.result.info.closed_ledger.seq // 0')
    local validation_age=$(echo "$server_info" | jq -r '.result.info.validated_ledger.age // 999')
    
    # Log metrics
    log_metric "last_validated_ledger" "$last_validated"
    log_metric "last_closed_ledger" "$last_closed"
    log_metric "validation_age_seconds" "$validation_age"
    
    # Check validation lag
    local ledger_gap=$((last_closed - last_validated))
    if [[ "$ledger_gap" -gt 5 ]]; then
        send_alert "WARNING" "Large validation gap: $ledger_gap ledgers"
    fi
    
    # Check validation age
    if [[ "$validation_age" -gt 30 ]]; then
        send_alert "WARNING" "Old validation: ${validation_age} seconds"
    fi
    
    return 0
}

# Generate status report
generate_status_report() {
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════════════════════╗"
    echo "║                     XRPL VALIDATOR STATUS REPORT                            ║"
    echo "║                         $timestamp                         ║"
    echo "╚══════════════════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Get server info
    local server_info=$(get_server_info)
    if [[ $? -eq 0 ]]; then
        local validation_key=$(echo "$server_info" | jq -r '.result.info.validation_public_key // "none"')
        local server_state=$(echo "$server_info" | jq -r '.result.info.server_state // "unknown"')
        local network_ledger=$(echo "$server_info" | jq -r '.result.info.validated_ledger.seq // 0')
        local uptime=$(echo "$server_info" | jq -r '.result.info.uptime // 0')
        
        echo -e "${GREEN}Validator Information:${NC}"
        echo "  Validation Key: ${validation_key:0:20}..."
        echo "  Server State: $server_state"
        echo "  Network Ledger: $network_ledger"
        echo "  Uptime: $uptime seconds"
        echo ""
    fi
    
    # Get peer info
    local peers_info=$(rippled_rpc "peers")
    if [[ $? -eq 0 ]] && [[ "$peers_info" != "{}" ]]; then
        local peer_count=$(echo "$peers_info" | jq -r '.result.peers | length')
        echo -e "${GREEN}Network Connectivity:${NC}"
        echo "  Connected Peers: $peer_count"
        echo ""
    fi
    
    # System resources
    local memory_percent=$(free | grep '^Mem' | awk '{printf "%.1f", $3/$2 * 100.0}')
    local disk_usage=$(df /opt/validator | tail -1 | awk '{print $5}')
    local cpu_load=$(uptime | awk -F'load average:' '{ print $2 }' | awk '{ print $1 }' | sed 's/,//')
    
    echo -e "${GREEN}System Resources:${NC}"
    echo "  Memory Usage: ${memory_percent}%"
    echo "  Disk Usage: $disk_usage"
    echo "  CPU Load (1min): $cpu_load"
    echo ""
    
    # Recent alerts
    if [[ -f "$ALERT_FILE" ]]; then
        local recent_alerts=$(tail -5 "$ALERT_FILE")
        if [[ -n "$recent_alerts" ]]; then
            echo -e "${YELLOW}Recent Alerts:${NC}"
            echo "$recent_alerts" | sed 's/^/  /'
            echo ""
        fi
    fi
}

# Main monitoring function
run_monitoring() {
    log_info "Starting validator monitoring cycle..."
    
    local status=0
    
    # Run all checks
    check_rippled_status || ((status++))
    check_validator_status || ((status++))
    check_validation_performance || ((status++))
    check_peer_connectivity || ((status++))
    check_system_resources || ((status++))
    check_ledger_validation || ((status++))
    
    # Log overall status
    if [[ $status -eq 0 ]]; then
        log_success "All validator checks passed"
        log_metric "overall_health" "1"
    else
        log_error "$status validator checks failed"
        log_metric "overall_health" "0"
    fi
    
    log_info "Monitoring cycle completed"
    return $status
}

# Show usage
show_usage() {
    echo "XRPL Validator Monitor v$VERSION"
    echo ""
    echo "Usage: $0 [OPTIONS] COMMAND"
    echo ""
    echo "Commands:"
    echo "  monitor     Run full monitoring cycle"
    echo "  status      Show current validator status"
    echo "  report      Generate detailed status report"
    echo "  metrics     Show recent metrics"
    echo "  alerts      Show recent alerts"
    echo "  health      Quick health check"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -v, --version  Show version information"
    echo ""
}

# Show recent metrics
show_metrics() {
    echo -e "${BLUE}Recent Validator Metrics:${NC}"
    if [[ -f "$METRICS_FILE" ]]; then
        tail -20 "$METRICS_FILE" | column -t -s ','
    else
        echo "No metrics file found"
    fi
}

# Show recent alerts
show_alerts() {
    echo -e "${YELLOW}Recent Validator Alerts:${NC}"
    if [[ -f "$ALERT_FILE" ]]; then
        tail -20 "$ALERT_FILE"
    else
        echo "No alerts file found"
    fi
}

# Quick health check
quick_health_check() {
    echo -e "${BLUE}Quick Validator Health Check:${NC}"
    
    # Check if rippled is running
    if pgrep -f rippled > /dev/null; then
        echo -e "  ${GREEN}✓${NC} rippled process is running"
    else
        echo -e "  ${RED}✗${NC} rippled process is not running"
        return 1
    fi
    
    # Check RPC connectivity
    local server_info=$(rippled_rpc "server_info" 2>/dev/null)
    if [[ -n "$server_info" ]] && [[ "$server_info" != "{}" ]]; then
        echo -e "  ${GREEN}✓${NC} RPC connection successful"
        
        local server_state=$(echo "$server_info" | jq -r '.result.info.server_state // "unknown"')
        case "$server_state" in
            "full"|"validating"|"proposing")
                echo -e "  ${GREEN}✓${NC} Server state: $server_state"
                ;;
            *)
                echo -e "  ${YELLOW}⚠${NC} Server state: $server_state"
                ;;
        esac
    else
        echo -e "  ${RED}✗${NC} RPC connection failed"
        return 1
    fi
    
    echo -e "  ${GREEN}✓${NC} Basic health check passed"
    return 0
}

# Main execution
main() {
    case "${1:-monitor}" in
        "monitor"|"run")
            run_monitoring
            ;;
        "status")
            generate_status_report
            ;;
        "report")
            generate_status_report
            ;;
        "metrics")
            show_metrics
            ;;
        "alerts")
            show_alerts
            ;;
        "health")
            quick_health_check
            ;;
        "-h"|"--help"|"help")
            show_usage
            ;;
        "-v"|"--version"|"version")
            echo "XRPL Validator Monitor v$VERSION"
            ;;
        *)
            echo "Unknown command: $1"
            show_usage
            exit 1
            ;;
    esac
}

# Ensure log directory exists
mkdir -p "$(dirname "$LOG_FILE")"

# Run main function
main "$@"
