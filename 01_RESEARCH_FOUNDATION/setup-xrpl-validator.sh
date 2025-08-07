#!/bin/bash
#
# FUNNY MIRRORS 5.0 - Elite XRPL Validator Setup Script
# Production-Grade Validator Deployment
# Target: 99.59% Agreement Performance
# Generated: January 21, 2025
#

set -euo pipefail

# Script configuration
SCRIPT_NAME="setup-xrpl-validator.sh"
VERSION="5.0.0"
LOG_FILE="/opt/validator/logs/setup.log"
VALIDATOR_ID="n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Banner
print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════════════════════╗"
    echo "║                          FUNNY MIRRORS 5.0                                  ║"
    echo "║                     Elite XRPL Validator Setup                              ║"
    echo "║                                                                              ║"
    echo "║  Target Performance: 99.59% Agreement                                       ║"
    echo "║  Validator ID: n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav        ║"
    echo "║  Hardware: Dual Xeon Gold 6140, 256GB RAM, 4TB SSD                         ║"
    echo "║                                                                              ║"
    echo "╚══════════════════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "This script must be run as root"
        exit 1
    fi
}

# Create directory structure
create_directories() {
    log_info "Creating validator directory structure..."
    
    local directories=(
        "/opt/validator"
        "/opt/validator/config"
        "/opt/validator/data"
        "/opt/validator/data/rocksdb"
        "/opt/validator/data/sqlite"
        "/opt/validator/logs"
        "/opt/validator/backup"
        "/opt/validator/ssl"
        "/opt/validator/scripts"
        "/opt/validator/monitoring"
    )
    
    for dir in "${directories[@]}"; do
        mkdir -p "$dir"
        log_info "Created directory: $dir"
    done
    
    log_success "Directory structure created successfully"
}

# Install system dependencies
install_dependencies() {
    log_info "Installing system dependencies..."
    
    # Update package lists
    apt-get update
    
    # Install essential packages
    apt-get install -y \
        wget \
        curl \
        gnupg \
        software-properties-common \
        apt-transport-https \
        ca-certificates \
        build-essential \
        cmake \
        git \
        python3 \
        python3-pip \
        htop \
        iotop \
        netstat-nat \
        tcpdump \
        ufw \
        fail2ban \
        logrotate \
        cron
    
    log_success "System dependencies installed"
}

# Install rippled
install_rippled() {
    log_info "Installing rippled..."
    
    # Add Ripple repository
    wget -q -O - https://repos.ripple.com/repos/api/gpg/key/public | apt-key add -
    echo "deb https://repos.ripple.com/repos/rippled-release/ stable contrib" | tee /etc/apt/sources.list.d/ripple.list
    
    # Update and install
    apt-get update
    apt-get install -y rippled
    
    # Stop default service
    systemctl stop rippled
    systemctl disable rippled
    
    log_success "rippled installed successfully"
}

# Create rippled user and group
create_user() {
    log_info "Creating rippled user and group..."
    
    # Create rippled group if it doesn't exist
    if ! getent group rippled > /dev/null 2>&1; then
        groupadd rippled
        log_info "Created rippled group"
    fi
    
    # Create rippled user if it doesn't exist
    if ! getent passwd rippled > /dev/null 2>&1; then
        useradd -r -g rippled -d /opt/validator -s /bin/bash rippled
        log_info "Created rippled user"
    fi
    
    # Set ownership
    chown -R rippled:rippled /opt/validator
    
    log_success "User and group configuration completed"
}

# Generate validator keys
generate_validator_keys() {
    log_info "Setting up validator key generation..."
    
    cat > /opt/validator/scripts/generate-keys.sh << 'EOF'
#!/bin/bash
# Validator key generation script
# Run this manually after setup to generate your validator keys

echo "XRPL Validator Key Generation"
echo "============================="
echo ""
echo "IMPORTANT: Store these keys securely!"
echo "The validation_seed is your validator's private key."
echo ""

# Generate validation keys
/opt/rippled/bin/rippled validation_create

echo ""
echo "Add the validation_seed to your rippled.cfg file:"
echo "[validation_seed]"
echo "your_generated_seed_here"
echo ""
echo "Submit the validation_public_key to XRPL Foundation for UNL inclusion."
EOF

    chmod +x /opt/validator/scripts/generate-keys.sh
    chown rippled:rippled /opt/validator/scripts/generate-keys.sh
    
    log_success "Key generation script created at /opt/validator/scripts/generate-keys.sh"
}

# Install configuration files
install_config() {
    log_info "Installing validator configuration files..."
    
    # Copy rippled.cfg
    if [[ -f "/root/FUNNY_MIRRORS-5/01_RESEARCH_FOUNDATION/xrpl_validator_configuration.cfg" ]]; then
        cp "/root/FUNNY_MIRRORS-5/01_RESEARCH_FOUNDATION/xrpl_validator_configuration.cfg" "/opt/validator/config/rippled.cfg"
        log_info "Copied rippled.cfg"
    else
        log_warn "Configuration file not found, creating basic template"
        # Create basic template if source not found
        cat > /opt/validator/config/rippled.cfg << 'EOF'
# Basic XRPL Validator Configuration
# Please customize this file for your validator

[server]
port_rpc_admin_local
port_peer

[port_rpc_admin_local]
port = 5005
ip = 127.0.0.1
admin = 127.0.0.1
protocol = https

[port_peer]
port = 51235
ip = 0.0.0.0
protocol = peer

[validation_seed]
# INSERT_YOUR_VALIDATION_SEED_HERE

[validator_list_sites]
https://vl.ripple.com
https://unl.xrplf.org

[validator_list_keys]
ED2677ABFFD1B33AC6FBC3062B71F1E8397C1505E1C42C64D11AD1B28FF73F4734
ED42AEC58B701EEBB77356FFFEC26F83C1F0407263530F068C7C73D392C7E06FD1

[node_db]
type=RocksDB
path=/opt/validator/data/rocksdb

[database_path]
/opt/validator/data

[debug_logfile]
/opt/validator/logs/debug.log
EOF
    fi
    
    # Copy validators.txt
    if [[ -f "/root/FUNNY_MIRRORS-5/01_RESEARCH_FOUNDATION/validators.txt" ]]; then
        cp "/root/FUNNY_MIRRORS-5/01_RESEARCH_FOUNDATION/validators.txt" "/opt/validator/config/validators.txt"
        log_info "Copied validators.txt"
    fi
    
    # Set ownership
    chown -R rippled:rippled /opt/validator/config/
    chmod 600 /opt/validator/config/rippled.cfg
    
    log_success "Configuration files installed"
}

# Create systemd service
create_systemd_service() {
    log_info "Creating systemd service..."
    
    cat > /etc/systemd/system/xrpl-validator.service << EOF
[Unit]
Description=XRPL Validator (rippled)
After=network.target
Wants=network.target

[Service]
Type=notify
User=rippled
Group=rippled
WorkingDirectory=/opt/validator
ExecStart=/usr/bin/rippled --conf /opt/validator/config/rippled.cfg
Restart=always
RestartSec=10
LimitNOFILE=65536
TimeoutStartSec=300
TimeoutStopSec=300

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/validator

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    systemctl enable xrpl-validator
    
    log_success "Systemd service created and enabled"
}

# Configure firewall
configure_firewall() {
    log_info "Configuring firewall..."
    
    # Enable UFW
    ufw --force enable
    
    # Default policies
    ufw default deny incoming
    ufw default allow outgoing
    
    # Allow SSH
    ufw allow ssh
    
    # Allow XRPL peer port
    ufw allow 51235/tcp
    
    # Allow RPC admin (local only)
    ufw allow from 127.0.0.1 to any port 5005
    
    # Allow WebSocket admin (local only)
    ufw allow from 127.0.0.1 to any port 6006
    
    log_success "Firewall configured"
}

# Setup monitoring
setup_monitoring() {
    log_info "Setting up monitoring scripts..."
    
    # Validator health check script
    cat > /opt/validator/scripts/health-check.sh << 'EOF'
#!/bin/bash
# XRPL Validator Health Check Script

LOG_FILE="/opt/validator/logs/health-check.log"
CONFIG_FILE="/opt/validator/config/rippled.cfg"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG_FILE"
}

# Check if rippled is running
if ! pgrep -f rippled > /dev/null; then
    log "ERROR: rippled is not running"
    systemctl restart xrpl-validator
    exit 1
fi

# Check validator info
VALIDATOR_INFO=$(curl -s -X POST http://127.0.0.1:5005 \
    -H "Content-Type: application/json" \
    -d '{"method":"server_info","params":[{}]}' | jq -r '.result.info.validation_public_key // "none"')

if [[ "$VALIDATOR_INFO" == "none" ]]; then
    log "WARNING: Validator not properly configured"
    exit 1
fi

log "INFO: Validator health check passed - Key: $VALIDATOR_INFO"
EOF

    chmod +x /opt/validator/scripts/health-check.sh
    
    # Create cron job for health checks
    cat > /etc/cron.d/xrpl-validator << EOF
# XRPL Validator monitoring
*/5 * * * * rippled /opt/validator/scripts/health-check.sh
0 */6 * * * rippled find /opt/validator/logs -name "*.log" -mtime +7 -delete
EOF

    log_success "Monitoring setup completed"
}

# Setup log rotation
setup_log_rotation() {
    log_info "Setting up log rotation..."
    
    cat > /etc/logrotate.d/xrpl-validator << EOF
/opt/validator/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 rippled rippled
    postrotate
        systemctl reload xrpl-validator > /dev/null 2>&1 || true
    endscript
}
EOF

    log_success "Log rotation configured"
}

# Performance tuning
tune_performance() {
    log_info "Applying performance tuning..."
    
    # Kernel parameters for high-performance networking
    cat >> /etc/sysctl.conf << EOF

# XRPL Validator Performance Tuning
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728
net.ipv4.tcp_rmem = 4096 87380 134217728
net.ipv4.tcp_wmem = 4096 65536 134217728
net.core.netdev_max_backlog = 5000
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_slow_start_after_idle = 0
vm.swappiness = 1
EOF

    # Apply immediately
    sysctl -p
    
    # Set file descriptor limits
    cat >> /etc/security/limits.conf << EOF

# XRPL Validator limits
rippled soft nofile 65536
rippled hard nofile 65536
rippled soft nproc 65536
rippled hard nproc 65536
EOF

    log_success "Performance tuning applied"
}

# Create backup script
create_backup_script() {
    log_info "Creating backup script..."
    
    cat > /opt/validator/scripts/backup.sh << 'EOF'
#!/bin/bash
# XRPL Validator Backup Script

BACKUP_DIR="/opt/validator/backup"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="validator_backup_$DATE.tar.gz"

echo "Creating validator backup..."

# Stop validator
systemctl stop xrpl-validator

# Create backup
tar -czf "$BACKUP_DIR/$BACKUP_FILE" \
    -C /opt/validator \
    config/ \
    --exclude=data/rocksdb \
    --exclude=logs

# Restart validator
systemctl start xrpl-validator

# Keep only last 10 backups
cd "$BACKUP_DIR"
ls -t validator_backup_*.tar.gz | tail -n +11 | xargs -r rm

echo "Backup completed: $BACKUP_FILE"
EOF

    chmod +x /opt/validator/scripts/backup.sh
    chown rippled:rippled /opt/validator/scripts/backup.sh
    
    # Schedule weekly backups
    echo "0 2 * * 0 rippled /opt/validator/scripts/backup.sh" >> /etc/cron.d/xrpl-validator
    
    log_success "Backup script created and scheduled"
}

# Final setup instructions
print_final_instructions() {
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════════════════════════════════════╗"
    echo "║                    XRPL VALIDATOR SETUP COMPLETED                           ║"
    echo "╚══════════════════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo -e "${YELLOW}NEXT STEPS:${NC}"
    echo ""
    echo "1. Generate validator keys:"
    echo "   sudo -u rippled /opt/validator/scripts/generate-keys.sh"
    echo ""
    echo "2. Edit configuration file:"
    echo "   nano /opt/validator/config/rippled.cfg"
    echo "   - Add your validation_seed"
    echo "   - Customize network settings"
    echo ""
    echo "3. Start the validator:"
    echo "   systemctl start xrpl-validator"
    echo ""
    echo "4. Check status:"
    echo "   systemctl status xrpl-validator"
    echo "   journalctl -fu xrpl-validator"
    echo ""
    echo "5. Monitor validator info:"
    echo "   curl -s -X POST http://127.0.0.1:5005 \\"
    echo "     -H 'Content-Type: application/json' \\"
    echo "     -d '{\"method\":\"server_info\",\"params\":[{}]}' | jq"
    echo ""
    echo -e "${GREEN}Configuration files:${NC}"
    echo "  - Main config: /opt/validator/config/rippled.cfg"
    echo "  - Validators:  /opt/validator/config/validators.txt"
    echo "  - Logs:       /opt/validator/logs/"
    echo "  - Scripts:    /opt/validator/scripts/"
    echo ""
    echo -e "${RED}SECURITY REMINDER:${NC}"
    echo "  - Keep your validation_seed secure and backed up"
    echo "  - Only allow necessary network access"
    echo "  - Monitor validator performance regularly"
    echo "  - Register your validator with XRPL Foundation for UNL inclusion"
    echo ""
}

# Main execution
main() {
    print_banner
    
    log_info "Starting XRPL validator setup..."
    
    check_root
    create_directories
    install_dependencies
    install_rippled
    create_user
    generate_validator_keys
    install_config
    create_systemd_service
    configure_firewall
    setup_monitoring
    setup_log_rotation
    tune_performance
    create_backup_script
    
    log_success "XRPL validator setup completed successfully!"
    
    print_final_instructions
}

# Run main function
main "$@"
