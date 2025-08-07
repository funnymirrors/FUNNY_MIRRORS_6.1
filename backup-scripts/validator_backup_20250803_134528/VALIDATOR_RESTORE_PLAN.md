# 🛡️ FUNNY MIRRORS VALIDATOR RESTORE PLAN

## In Case of Emergency - Validator Recovery

### 🚨 If Validator Goes Down:

1. **Stop all other services immediately**
   ```bash
   pkill -f python3
   pkill -f node
   pkill -f gunicorn
   ```

2. **Check validator process**
   ```bash
   ps aux | grep rippled
   systemctl status rippled
   ```

3. **Restart validator if needed**
   ```bash
   systemctl stop rippled
   systemctl start rippled
   ```

4. **Restore configuration if corrupted**
   ```bash
   cp [BACKUP_DIR]/rippled.cfg /etc/opt/ripple/rippled.cfg
   systemctl restart rippled
   ```

5. **Verify validator is syncing**
   ```bash
   curl -X POST http://173.234.25.130:5005 -H "Content-Type: application/json" -d '{"method":"server_info"}'
   ```

### 🎯 Validator Performance Target
- **Agreement**: 99.59% or higher
- **Uptime**: 99.9% or higher
- **Sync Status**: "full" or "validating"

### 📞 Emergency Contacts
- **XRPL Community**: https://xrplf.org/
- **Validator Support**: validator-support@ripple.com

### 💾 Critical Files Backed Up
- Main config: rippled.cfg
- Custom config: xrpl_validator_configuration.cfg
- Performance data: server_info.json
- Process info: process_info.txt

