# FUNNY MIRRORS 5.0 - XRPL Validator Implementation Guide

**Elite XRPL Validator Configuration for 99.59% Agreement Performance**

---

## 🎯 Overview

This document provides a comprehensive guide for implementing a production-grade XRPL validator with a target performance of 99.59% agreement. The configuration is optimized for Fortune 500-grade infrastructure with enterprise-level monitoring and maintenance.

### Key Specifications

- **Target Performance**: 99.59% Agreement
- **Validator ID**: `n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav`
- **Hardware**: Dual Xeon Gold 6140 (36 cores, 72 threads), 256GB RAM, 4TB SSD
- **Network**: Multi-IP deployment (173.234.25.130-134)
- **Operating System**: Ubuntu 24.04 LTS

---

## 📁 Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| `xrpl_validator_configuration.cfg` | Main rippled configuration | `/opt/validator/config/rippled.cfg` |
| `validators.txt` | Trusted validator list | `/opt/validator/config/validators.txt` |
| `setup-xrpl-validator.sh` | Automated setup script | Executable script |
| `validator-monitor.sh` | Monitoring and maintenance | `/opt/validator/scripts/` |

---

## 🚀 Quick Start

### 1. Run the Setup Script

```bash
# Make the setup script executable
chmod +x setup-xrpl-validator.sh

# Run as root
sudo ./setup-xrpl-validator.sh
```

### 2. Generate Validator Keys

```bash
# Generate your validator keys
sudo -u rippled /opt/validator/scripts/generate-keys.sh
```

### 3. Configure Validator

```bash
# Edit the configuration file
sudo nano /opt/validator/config/rippled.cfg

# Add your validation_seed to the [validation_seed] section
```

### 4. Start the Validator

```bash
# Start the validator service
sudo systemctl start xrpl-validator

# Enable auto-start on boot
sudo systemctl enable xrpl-validator
```

### 5. Monitor Status

```bash
# Check service status
sudo systemctl status xrpl-validator

# Run monitoring script
sudo /opt/validator/scripts/validator-monitor.sh status
```

---

## ⚙️ Configuration Details

### Main Configuration (rippled.cfg)

The main configuration file includes:

#### Server Configuration
- **RPC Admin Port**: 5005 (localhost only)
- **Peer Port**: 51235 (public)
- **WebSocket Admin**: 6006 (localhost only)

#### Validator Settings
- **Validation Method**: Dynamic UNL (Unique Node List)
- **Trusted Publishers**: Ripple & XRPL Foundation
- **List Threshold**: 1 (for high availability)

#### Performance Optimization
- **Node Size**: Large
- **Database**: RocksDB with 4GB cache
- **Worker Threads**: 36 (optimized for hardware)
- **Ledger History**: 50,000 ledgers

#### Network Configuration
- **Peer Connections**: Up to 128 peers
- **Connection Timeouts**: 5 seconds
- **SSL Verification**: Enabled

### Validator List Configuration (validators.txt)

#### Trusted List Sources
- **Ripple**: `https://vl.ripple.com`
- **XRPL Foundation**: `https://unl.xrplf.org`

#### Publisher Keys
- **Ripple**: `ED2677ABFFD1B33AC6FBC3062B71F1E8397C1505E1C42C64D11AD1B28FF73F4734`
- **XRPLF**: `ED42AEC58B701EEBB77356FFFEC26F83C1F0407263530F068C7C73D392C7E06FD1`

---

## 🔧 Advanced Configuration

### Performance Tuning

The setup includes several performance optimizations:

#### Kernel Parameters
```bash
# Network buffer sizes
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728

# TCP settings
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_slow_start_after_idle = 0

# Memory management
vm.swappiness = 1
```

#### File Descriptor Limits
```bash
# For rippled user
rippled soft nofile 65536
rippled hard nofile 65536
```

#### Database Optimization
- **Type**: RocksDB
- **Cache**: 4GB
- **Open Files**: 512
- **File Size**: 64MB chunks

### Security Configuration

#### Firewall Rules
- **SSH**: Port 22 (admin access)
- **XRPL Peer**: Port 51235 (public)
- **RPC Admin**: Port 5005 (localhost only)
- **WebSocket**: Port 6006 (localhost only)

#### User Security
- **Service User**: `rippled`
- **Home Directory**: `/opt/validator`
- **Shell**: `/bin/bash`
- **Permissions**: Restricted access

---

## 📊 Monitoring & Maintenance

### Automated Monitoring

The monitoring script (`validator-monitor.sh`) provides:

#### Health Checks
- **Process Status**: rippled running
- **RPC Connectivity**: API responsive
- **Validator Status**: Keys configured
- **Network Sync**: Ledger current

#### Performance Metrics
- **Agreement Rate**: Target 99.59%
- **Peer Count**: Minimum 10 peers
- **Memory Usage**: Under 80%
- **Disk Usage**: Under 85%

#### Alert System
- **Critical**: Process down, sync lost
- **Warning**: Low peers, high resources
- **Info**: Status changes

### Usage Commands

```bash
# Full monitoring cycle
./validator-monitor.sh monitor

# Quick health check
./validator-monitor.sh health

# Detailed status report
./validator-monitor.sh status

# View recent metrics
./validator-monitor.sh metrics

# Check alerts
./validator-monitor.sh alerts
```

### Scheduled Tasks

The setup includes automated tasks:

#### Health Monitoring
```bash
# Every 5 minutes
*/5 * * * * rippled /opt/validator/scripts/health-check.sh
```

#### Log Cleanup
```bash
# Every 6 hours - remove logs older than 7 days
0 */6 * * * rippled find /opt/validator/logs -name "*.log" -mtime +7 -delete
```

#### Weekly Backup
```bash
# Every Sunday at 2 AM
0 2 * * 0 rippled /opt/validator/scripts/backup.sh
```

---

## 🔑 Key Management

### Validator Key Generation

The validator requires cryptographic keys for signing validations:

```bash
# Generate new validator keys
/opt/rippled/bin/rippled validation_create

# Example output:
# {
#    "validation_public_key" : "n94G5WjPmqto4LLpkDwHjnEHtJfWmqeuF2v8yoPmF2Rcvoz7Cbav",
#    "validation_seed" : "ssZkdwBCDXLHGfBDX1sLWnKo7qnRL",
#    "validation_key" : "ACME JANE WILL GLAD IRON LUNG YAP PLAY HILL MARS SNOW DATE"
# }
```

### Security Best Practices

#### Key Storage
- **Backup**: Store validation_seed securely offline
- **Access**: Limit access to configuration files
- **Rotation**: Plan for key rotation procedures

#### Configuration Security
```bash
# Secure configuration files
chmod 600 /opt/validator/config/rippled.cfg
chown rippled:rippled /opt/validator/config/rippled.cfg
```

---

## 🌐 Network Registration

### UNL Inclusion Process

To achieve optimal performance, register your validator:

#### 1. Validator Information
- **Public Key**: Your validation_public_key
- **Network ID**: Your server's network identifier
- **Operator**: Contact information
- **Infrastructure**: Hardware and hosting details

#### 2. Performance Metrics
- **Uptime**: Demonstrate 99.9%+ availability
- **Agreement**: Maintain 99%+ agreement rate
- **Stability**: Consistent validation timing

#### 3. Registration Channels
- **XRPL Foundation**: Submit via official channels
- **Community**: Engage with validator community
- **Documentation**: Maintain public validator info

---

## 🛠️ Troubleshooting

### Common Issues

#### Validator Not Syncing
```bash
# Check peer connectivity
curl -s -X POST http://127.0.0.1:5005 \
  -H "Content-Type: application/json" \
  -d '{"method":"peers","params":[{}]}' | jq '.result.peers | length'

# Check server state
curl -s -X POST http://127.0.0.1:5005 \
  -H "Content-Type: application/json" \
  -d '{"method":"server_info","params":[{}]}' | jq '.result.info.server_state'
```

#### High Memory Usage
```bash
# Check rippled memory usage
ps aux | grep rippled

# Monitor database cache
cat /opt/validator/config/rippled.cfg | grep cache_mb

# Consider reducing cache size if needed
```

#### Low Agreement Rate
```bash
# Check validator configuration
curl -s -X POST http://127.0.0.1:5005 \
  -H "Content-Type: application/json" \
  -d '{"method":"validators","params":[{}]}' | jq

# Verify validation key is active
# Check network connectivity
# Monitor timing consistency
```

### Log Analysis

#### Key Log Files
- **Debug Log**: `/opt/validator/logs/debug.log`
- **Monitor Log**: `/opt/validator/logs/monitor.log`
- **Metrics Log**: `/opt/validator/logs/metrics.log`
- **System Log**: `journalctl -fu xrpl-validator`

#### Log Monitoring Commands
```bash
# Real-time monitoring
tail -f /opt/validator/logs/debug.log

# Error search
grep -i error /opt/validator/logs/debug.log

# Performance analysis
grep -i validation /opt/validator/logs/debug.log
```

---

## 📈 Performance Optimization

### Target Metrics

#### Agreement Rate
- **Target**: 99.59%
- **Minimum**: 99.0%
- **Monitoring**: Continuous tracking

#### Response Times
- **Validation Latency**: < 1 second
- **Peer Response**: < 500ms
- **RPC Calls**: < 100ms

#### Resource Utilization
- **CPU**: < 70% average
- **Memory**: < 80% usage
- **Disk I/O**: < 1000 IOPS
- **Network**: < 100 Mbps

### Optimization Strategies

#### Hardware Optimization
- **CPU**: Use high-frequency cores
- **Memory**: 256GB for large cache
- **Storage**: NVMe SSD for database
- **Network**: 1Gbps+ connection

#### Software Tuning
- **Kernel**: Latest stable version
- **Database**: Optimized RocksDB settings
- **Network**: BBR congestion control
- **Process**: High priority scheduling

---

## 📋 Maintenance Schedule

### Daily Tasks
- ✅ Check validator health status
- ✅ Monitor agreement rate
- ✅ Verify peer connectivity
- ✅ Review system resources

### Weekly Tasks
- ✅ Run full performance analysis
- ✅ Check log files for errors
- ✅ Verify backup completion
- ✅ Update system packages

### Monthly Tasks
- ✅ Performance trend analysis
- ✅ Configuration review
- ✅ Security audit
- ✅ Capacity planning

### Quarterly Tasks
- ✅ Hardware health check
- ✅ Disaster recovery test
- ✅ Performance benchmarking
- ✅ Documentation updates

---

## 🔒 Security Considerations

### Network Security
- **Firewall**: Restrictive rules
- **DDoS Protection**: Rate limiting
- **Access Control**: SSH key-based
- **Monitoring**: Intrusion detection

### Operational Security
- **Key Management**: Secure storage
- **Access Logs**: Audit trails
- **Incident Response**: Procedures
- **Backup Security**: Encrypted storage

### Compliance
- **Logging**: Comprehensive audit trails
- **Documentation**: Security procedures
- **Training**: Staff awareness
- **Reviews**: Regular security audits

---

## 📞 Support & Resources

### Official Resources
- **XRPL Documentation**: https://xrpl.org/
- **Validator Guide**: https://xrpl.org/run-rippled-as-a-validator.html
- **Community Forum**: https://www.xrplchat.com/

### Monitoring Tools
- **XRPL Explorer**: https://livenet.xrpl.org/
- **Validator Registry**: https://validators.xrpl.org/
- **Network Stats**: https://xrplcharts.ripple.com/

### Emergency Contacts
- **Technical Issues**: Community forums
- **Security Issues**: XRPL security team
- **Network Issues**: Validator operators group

---

**Document Version**: FUNNY_MIRRORS_5.0  
**Last Updated**: January 21, 2025  
**Target Launch**: September 1, 2025
