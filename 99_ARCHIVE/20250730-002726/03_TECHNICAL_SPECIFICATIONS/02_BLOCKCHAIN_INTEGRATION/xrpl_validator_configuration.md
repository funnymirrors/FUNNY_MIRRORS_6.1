# XRPL Validator Configuration Specification
## Funny Mirrors 5.0 Elite Validator Setup

**Document Version**: 1.0  
**Date**: July 30, 2025  
**Validator ID**: `n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav`  
**Target Performance**: >99.9% agreement (maintain elite status)  

---

## 🎯 VALIDATOR SPECIFICATIONS

### **Hardware Configuration**
```
Server: xrpl-empire.funnymirrors.org
IP Address: 173.234.25.130
CPU: Dual Intel Xeon Gold 6140 @ 2.30GHz (36 cores, 72 threads)
RAM: 256GB DDR4 ECC
Storage: 4TB NVMe SSD (enterprise grade)
Network: 1Gbps dedicated connection
OS: Ubuntu 24.04 LTS (security hardened)
```

### **Port Configuration**
```
51235/tcp - XRPL Peer Protocol (PUBLIC)
5005/tcp  - RPC Admin Interface (LOCALHOST ONLY)
6006/tcp  - WebSocket Admin (LOCALHOST ONLY)
22/tcp    - SSH (KEY-BASED AUTH ONLY)
```

### **Critical File Locations**
```
/opt/validator/rippled              - Main binary
/opt/validator/etc/rippled.cfg      - Main configuration
/opt/validator/etc/validators.txt   - Validator list
/opt/validator/var/lib/rippled/db/  - Blockchain database
/opt/validator/var/log/rippled/     - Log files
```

---

## 🔧 PRODUCTION CONFIGURATION

### **rippled.cfg (Production Optimized)**
```ini
[server]
port_rpc_admin_local
port_peer
port_ws_admin_local

[port_rpc_admin_local]
port = 5005
ip = 127.0.0.1
admin = 127.0.0.1
protocol = http

[port_peer]
port = 51235
ip = 0.0.0.0
protocol = peer

[port_ws_admin_local]
port = 6006
ip = 127.0.0.1
admin = 127.0.0.1
protocol = ws

# Performance optimizations for enterprise hardware
[node_size]
huge

[node_db]
type=NuDB
path=/opt/validator/var/lib/rippled/db/nudb
advisory_delete=0
online_delete=2000
cache_mb=32768

[shard_db]
path=/opt/validator/var/lib/rippled/shards/nudb
max_historical_shards=50

[database_path]
/opt/validator/var/lib/rippled/db

[debug_logfile]
/opt/validator/var/log/rippled/debug.log

[rpc_startup]
{ "command": "log_level", "severity": "info" }

# Network settings for elite performance
[peer_private]
0

[peers_max]
200

# SSL verification for security
[ssl_verify]
1

# Validator configuration
[validators_file]
/opt/validator/etc/validators.txt

[validation_seed]
# EXISTING SEED - PRESERVE FROM CURRENT VALIDATOR
# CRITICAL: Never regenerate this value

# Fee settings
[voting]
reference_fee = 10
account_reserve = 10000000
owner_reserve = 2000000
```

### **SystemD Service Configuration**
```ini
[Unit]
Description=Rippled (XRPL Validator - Funny Mirrors Elite)
Documentation=https://xrpl.org/
After=network.target
Wants=network.target

[Service]
Type=simple
User=validator
Group=validator
WorkingDirectory=/opt/validator
ExecStart=/opt/validator/rippled --conf /opt/validator/etc/rippled.cfg
ExecReload=/bin/kill -USR1 $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=rippled

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/validator/var

# Resource limits for stability
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
```

---

## 🛡️ SECURITY CONFIGURATION

### **Firewall Rules (UFW)**
```bash
# Default policies
ufw default deny incoming
ufw default allow outgoing

# Essential services
ufw allow 22/tcp comment 'SSH'
ufw allow 51235/tcp comment 'XRPL Peer Protocol'

# Rate limiting for SSH
ufw limit ssh comment 'SSH rate limiting'

# Logging
ufw logging on
```

### **SSH Hardening**
```bash
# /etc/ssh/sshd_config security settings
PasswordAuthentication no
PubkeyAuthentication yes
PermitRootLogin no
Protocol 2
ClientAliveInterval 300
ClientAliveCountMax 2
MaxAuthTries 3
MaxSessions 2
```

### **Fail2Ban Configuration**
```ini
# /etc/fail2ban/jail.local
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log

[rippled]
enabled = true
port = 51235
filter = rippled
logpath = /opt/validator/var/log/rippled/debug.log
```

---

## 📊 MONITORING CONFIGURATION

### **Performance Metrics Collection**
```python
# /opt/monitoring/validator_metrics.py
CRITICAL_METRICS = {
    'validation_quorum': '>99.5%',    # Agreement percentage
    'peers': '>15',                   # Connected peers
    'server_state': 'full',           # Sync status
    'uptime': 'continuous',           # Uptime tracking
    'ledger_time': '<5s',            # Ledger close time
    'validation_streams': 'active'    # Validation participation
}

ALERT_THRESHOLDS = {
    'agreement_warning': 99.0,        # Yellow alert
    'agreement_critical': 98.0,       # Red alert
    'peer_count_min': 10,            # Minimum peers
    'memory_usage_max': 80,          # RAM usage %
    'disk_usage_max': 85,            # Disk usage %
}
```

### **Health Check Script**
```bash
#!/bin/bash
# /opt/monitoring/validator_health.sh

VALIDATOR_RPC="http://localhost:5005"
LOG_FILE="/var/log/validator_health.log"

# Function to check validator status
check_validator() {
    local response=$(curl -s -X POST $VALIDATOR_RPC \
        -H "Content-Type: application/json" \
        -d '{"method":"server_info","params":[{}]}')
    
    echo "$response" | jq '.result.info' > /tmp/validator_status.json
    
    # Extract key metrics
    local agreement=$(jq -r '.validation_quorum // "unknown"' /tmp/validator_status.json)
    local peers=$(jq -r '.peers // 0' /tmp/validator_status.json)
    local state=$(jq -r '.server_state // "unknown"' /tmp/validator_status.json)
    
    # Log metrics
    echo "$(date): Agreement: $agreement%, Peers: $peers, State: $state" >> $LOG_FILE
    
    # Alert conditions
    if (( $(echo "$agreement < 99.0" | bc -l) )); then
        echo "CRITICAL: Validator agreement below 99%: $agreement%" | \
            mail -s "Validator Alert" admin@funnymirrors.org
    fi
}

# Run check
check_validator
```

---

## 🔬 PERFORMANCE OPTIMIZATION

### **Database Tuning**
```ini
# NuDB optimization for enterprise SSD
[node_db]
type=NuDB
path=/opt/validator/var/lib/rippled/db/nudb
cache_mb=32768                    # 32GB cache (12.5% of RAM)
advisory_delete=0
online_delete=2000
filter_bits=12
```

### **Network Optimization**
```bash
# /etc/sysctl.d/99-rippled.conf
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728
net.ipv4.tcp_rmem = 4096 131072 134217728
net.ipv4.tcp_wmem = 4096 65536 134217728
net.core.netdev_max_backlog = 5000
net.ipv4.tcp_congestion_control = bbr
```

### **Resource Limits**
```bash
# /etc/security/limits.d/rippled.conf
validator soft nofile 65536
validator hard nofile 65536
validator soft nproc 4096
validator hard nproc 4096
```

---

## 📋 MAINTENANCE PROCEDURES

### **Daily Health Checks**
1. **Validator Status**: Check agreement percentage and peer count
2. **System Resources**: Monitor CPU, RAM, and disk usage
3. **Log Analysis**: Review debug logs for errors or warnings
4. **Network Connectivity**: Verify peer connections and latency
5. **Backup Verification**: Ensure configuration backups are current

### **Weekly Maintenance**
1. **Security Updates**: Apply OS and package updates during low-activity periods
2. **Log Rotation**: Archive and compress old log files
3. **Performance Analysis**: Review weekly performance trends
4. **Capacity Planning**: Monitor storage and network usage growth
5. **Documentation Updates**: Update configuration changes and procedures

### **Emergency Procedures**
1. **Validator Failure**: Rollback procedures and emergency contacts
2. **Security Incident**: Isolation and forensic procedures
3. **Performance Degradation**: Troubleshooting and optimization steps
4. **Network Issues**: Connectivity testing and failover procedures
5. **Data Recovery**: Backup restoration and database repair procedures

---

## 📈 SUCCESS METRICS

### **Elite Performance Targets**
- **Agreement Percentage**: >99.59% (maintain current elite status)
- **Uptime**: >99.95% (maximum 4.3 hours downtime per year)
- **Peer Connections**: 15-50 stable peers
- **Ledger Sync**: <5 second lag from network consensus
- **Validation Participation**: >99% of validation rounds

### **Resource Utilization Targets**
- **CPU Usage**: <30% average, <70% peak
- **Memory Usage**: <60% of 256GB (approximately 150GB)
- **Disk I/O**: <80% capacity utilization
- **Network Bandwidth**: <50% of 1Gbps capacity
- **Storage Growth**: <100GB per month

---

**Document Status**: Ready for Implementation  
**Next Review**: Post-deployment validation (August 3, 2025)  
**Owner**: Funny Mirrors LLC Technical Team  

*"Elite validator performance through enterprise-grade configuration and monitoring."* 🚀🎓
