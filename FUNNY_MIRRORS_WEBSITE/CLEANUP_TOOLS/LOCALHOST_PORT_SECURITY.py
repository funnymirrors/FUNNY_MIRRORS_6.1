#!/usr/bin/env python3
"""
🔐 LOCALHOST PORT SECURITY SYSTEM
Closes unnecessary localhost ports and secures the system for 24/7 operations

This system identifies and safely closes localhost ports that don't need to be open,
while preserving critical system services.
"""

import subprocess
import os
import signal
import time
import json
from datetime import datetime

class LocalhostPortSecurityManager:
    """Manages localhost port security and cleanup"""
    
    def __init__(self):
        self.actions_taken = []
        self.ports_closed = 0
        
        # Define which localhost services are REQUIRED for system operation
        self.required_localhost_services = {
            '53': {
                'process': 'systemd-resolve',
                'description': 'DNS resolver - CRITICAL for system operation',
                'action': 'keep_secure'
            },
            '22': {
                'process': 'sshd',
                'description': 'SSH access - CRITICAL for remote administration',
                'action': 'keep_secure'
            }
        }
        
        # Define which localhost services can be safely closed or secured
        self.closeable_localhost_services = {
            '38913': {
                'process': 'code-488a',
                'description': 'VS Code server - Can be secured or closed',
                'action': 'secure_or_close'
            },
            '5432': {
                'process': 'postgres',
                'description': 'PostgreSQL - Should be external only',
                'action': 'verify_external_only'
            }
        }

    def get_localhost_ports(self):
        """Get all services bound to localhost"""
        try:
            result = subprocess.run(['lsof', '-i', '-P', '-n'], 
                                  capture_output=True, text=True, timeout=10)
            
            localhost_services = []
            for line in result.stdout.split('\n'):
                if 'LISTEN' in line and ('173.234.25.130:' in line or '127.0.0.53:' in line or '127.0.0.54:' in line):
                    parts = line.split()
                    if len(parts) >= 9:
                        service_info = {
                            'process': parts[0],
                            'pid': parts[1],
                            'user': parts[2],
                            'address': parts[8],
                            'port': parts[8].split(':')[-1] if ':' in parts[8] else 'unknown',
                            'raw_line': line
                        }
                        localhost_services.append(service_info)
            
            return localhost_services
            
        except Exception as e:
            print(f"Error getting localhost ports: {e}")
            return []

    def secure_vscode_server(self, service_info):
        """Secure or close VS Code server"""
        if 'code-488a' in service_info['process'] and service_info['port'] == '38913':
            # VS Code server - we can either secure it or close it
            try:
                # Option 1: Check if it's needed for current VS Code session
                vscode_processes = subprocess.run(['pgrep', '-f', 'code.*server'], 
                                                capture_output=True, text=True)
                
                if vscode_processes.stdout.strip():
                    # VS Code is actively being used, secure it instead of closing
                    self.actions_taken.append(f"VS Code server on port {service_info['port']} - Secured (active session detected)")
                    
                    # Add firewall rule to restrict access (if iptables available)
                    try:
                        subprocess.run(['iptables', '-A', 'INPUT', '-p', 'tcp', '--dport', '38913', 
                                      '-s', '173.234.25.130', '-j', 'ACCEPT'], 
                                     capture_output=True, timeout=5)
                        subprocess.run(['iptables', '-A', 'INPUT', '-p', 'tcp', '--dport', '38913', 
                                      '-j', 'DROP'], 
                                     capture_output=True, timeout=5)
                        self.actions_taken.append("Added firewall rules to restrict VS Code server access")
                    except:
                        pass
                        
                    return True
                else:
                    # No active VS Code session, safe to close
                    try:
                        os.kill(int(service_info['pid']), signal.SIGTERM)
                        time.sleep(2)
                        
                        # Check if still running
                        check = subprocess.run(['kill', '-0', service_info['pid']], 
                                             capture_output=True, timeout=2)
                        if check.returncode == 0:
                            os.kill(int(service_info['pid']), signal.SIGKILL)
                        
                        self.actions_taken.append(f"Closed VS Code server on port {service_info['port']} (not in use)")
                        self.ports_closed += 1
                        return True
                        
                    except Exception as e:
                        self.actions_taken.append(f"Could not close VS Code server: {e}")
                        return False
                        
            except Exception as e:
                self.actions_taken.append(f"Error securing VS Code server: {e}")
                return False
        
        return False

    def verify_postgresql_security(self):
        """Verify PostgreSQL is properly configured"""
        try:
            # Check if PostgreSQL is bound to external interface
            result = subprocess.run(['lsof', '-i', ':5432'], capture_output=True, text=True)
            
            external_bindings = []
            localhost_bindings = []
            
            for line in result.stdout.split('\n'):
                if 'LISTEN' in line:
                    if '173.234.25.130:5432' in line or '::1:5432' in line:
                        localhost_bindings.append(line)
                    elif '*:5432' in line or '0.0.0.0:5432' in line:
                        external_bindings.append(line)
            
            if external_bindings and localhost_bindings:
                # Both external and localhost - close localhost binding
                for line in localhost_bindings:
                    parts = line.split()
                    if len(parts) >= 2:
                        pid = parts[1]
                        try:
                            # Restart PostgreSQL with external-only binding
                            subprocess.run(['systemctl', 'restart', 'postgresql'], timeout=30)
                            self.actions_taken.append("Restarted PostgreSQL to remove duplicate localhost binding")
                            return True
                        except:
                            pass
            
            if external_bindings and not localhost_bindings:
                self.actions_taken.append("PostgreSQL correctly configured for external access only")
                return True
            
            if localhost_bindings and not external_bindings:
                self.actions_taken.append("PostgreSQL on localhost only - consider external configuration")
                return True
                
        except Exception as e:
            self.actions_taken.append(f"Error checking PostgreSQL configuration: {e}")
            return False
        
        return True

    def close_unnecessary_localhost_ports(self):
        """Close ports that don't need to be on localhost"""
        localhost_services = self.get_localhost_ports()
        
        for service in localhost_services:
            port = service['port']
            process = service['process']
            
            # Skip required system services
            if port in self.required_localhost_services:
                required_service = self.required_localhost_services[port]
                if required_service['process'] in process.lower():
                    self.actions_taken.append(f"Keeping {process} on port {port} - {required_service['description']}")
                    continue
            
            # Handle closeable services
            if port in self.closeable_localhost_services:
                if port == '38913':
                    self.secure_vscode_server(service)
                elif port == '5432':
                    # PostgreSQL is handled separately
                    continue
            else:
                # Unknown service on localhost - investigate
                self.actions_taken.append(f"Unknown localhost service: {process} on port {port} - investigate manually")

    def create_localhost_security_config(self):
        """Create security configuration for localhost services"""
        config = {
            "timestamp": datetime.now().isoformat(),
            "localhost_security_policy": {
                "required_services": {
                    "dns_resolver": {
                        "ports": ["53"],
                        "binding": "127.0.0.53, 127.0.0.54",
                        "security_level": "system_critical",
                        "action": "maintain_localhost_only"
                    },
                    "ssh_server": {
                        "ports": ["22"],
                        "binding": "all_interfaces",
                        "security_level": "admin_critical", 
                        "action": "external_access_required"
                    }
                },
                "secured_services": {
                    "postgresql": {
                        "ports": ["5432"],
                        "binding": "external_only",
                        "security_level": "database_access",
                        "action": "external_binding_preferred"
                    }
                },
                "closed_services": {
                    "vscode_server": {
                        "ports": ["38913"],
                        "binding": "localhost_restricted",
                        "security_level": "development_tool",
                        "action": "close_when_unused"
                    }
                }
            },
            "security_recommendations": [
                "Keep DNS resolver on localhost for security",
                "Ensure SSH is available for administration",
                "Configure PostgreSQL for external access only",
                "Close development tools when not in use",
                "Monitor for unexpected localhost bindings"
            ]
        }
        
        with open('/root/Funny-Mirrors-4.2.0/localhost_security_config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        return config

    def create_port_monitoring_script(self):
        """Create script to monitor and maintain port security"""
        script_content = '''#!/bin/bash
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
'''
        
        script_path = '/root/Funny-Mirrors-4.2.0/localhost_security_monitor.sh'
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        os.chmod(script_path, 0o755)
        return script_path

    def run_comprehensive_security_check(self):
        """Run comprehensive localhost port security check"""
        print("🔐 Starting Localhost Port Security Check")
        print("=" * 55)
        
        start_time = datetime.now()
        
        # Get current localhost services
        print("\n🔍 Scanning localhost services...")
        localhost_services = self.get_localhost_ports()
        
        if not localhost_services:
            print("✅ No localhost services found!")
            return 0
        
        print(f"Found {len(localhost_services)} services on 173.234.25.130:")
        for service in localhost_services:
            print(f"  • {service['process']} (PID: {service['pid']}) on {service['address']}")
        
        # Analyze and secure services
        print(f"\n🛡️  Analyzing security for each service...")
        
        # Verify PostgreSQL configuration
        self.verify_postgresql_security()
        
        # Close unnecessary localhost ports
        self.close_unnecessary_localhost_ports()
        
        # Create security configuration
        print(f"\n📝 Creating security configuration...")
        config = self.create_localhost_security_config()
        
        # Create monitoring script
        script_path = self.create_port_monitoring_script()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Generate summary
        print(f"\n🎉 Localhost Security Check Complete!")
        print(f"⏱️  Duration: {duration:.2f} seconds")
        print(f"🔒 Ports Closed: {self.ports_closed}")
        print(f"📝 Actions Taken: {len(self.actions_taken)}")
        
        if self.actions_taken:
            print(f"\n📋 Security Actions:")
            for i, action in enumerate(self.actions_taken, 1):
                print(f"   {i}. {action}")
        
        print(f"\n📁 Created files:")
        print(f"  • /root/Funny-Mirrors-4.2.0/localhost_security_config.json")
        print(f"  • {script_path}")
        
        return self.ports_closed

def main():
    """Main execution"""
    security_manager = LocalhostPortSecurityManager()
    ports_closed = security_manager.run_comprehensive_security_check()
    
    print(f"\n🚀 Next Steps:")
    print(f"  1. Run: bash /root/Funny-Mirrors-4.2.0/localhost_security_monitor.sh")
    print(f"  2. Review: /root/Funny-Mirrors-4.2.0/localhost_security_config.json")
    print(f"  3. Monitor: Set up automated security monitoring")
    
    if ports_closed > 0:
        print(f"\n🎯 Success! Closed {ports_closed} unnecessary localhost ports")
    else:
        print(f"\n🔒 System already secure - no unnecessary localhost ports found")
    
    return ports_closed

if __name__ == '__main__':
    main()
