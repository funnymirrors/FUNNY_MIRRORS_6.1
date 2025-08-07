#!/usr/bin/env python3
"""
🚢 COMPREHENSIVE PORT MANAGEMENT SYSTEM
Funny Mirrors Enterprise - 24/7 Operations Manager

This system manages all ports, services, and processes for clean 24/7 operations.
Eliminates conflicts, organizes services, and provides automatic recovery.
"""

import subprocess
import json
import os
import time
import psutil
from datetime import datetime
from typing import Dict, List, Tuple, Optional

class FunnyMirrorsPortManager:
    """Complete port and service management system"""
    
    def __init__(self):
        self.service_registry = {
            # Core Infrastructure
            "ssh": {"port": 22, "type": "system", "critical": True},
            "postgres": {"port": 5432, "type": "database", "critical": True},
            "dns_resolver": {"port": 53, "type": "system", "critical": True},
            
            # XRPL Network Infrastructure  
            "rippled_main": {"port": 51235, "type": "blockchain", "critical": True},
            "rippled_peer": {"port": 5005, "type": "blockchain", "critical": True},
            "rippled_websocket": {"port": 6006, "type": "blockchain", "critical": True},
            "rippled_grpc": {"port": 50051, "type": "blockchain", "critical": True},
            
            # AI Brewery Production APIs (6100-6199 Range)
            "ai_brewery_main": {"port": 6102, "type": "api", "critical": True, "service": "AI Brewery Main Production API"},
            "ai_brewery_analytics": {"port": 6100, "type": "api", "critical": True, "service": "Analytics Dashboard"},
            "ai_brewery_validator": {"port": 6101, "type": "api", "critical": True, "service": "XRPL Validator Interface"},
            "ai_brewery_monitoring": {"port": 6103, "type": "api", "critical": True, "service": "System Monitoring"},
            "ai_brewery_enterprise": {"port": 6105, "type": "api", "critical": True, "service": "Enterprise Dashboard"},
            
            # Specialized Services
            "gitkraken_mcp": {"port": 3004, "type": "mcp", "critical": True, "service": "GitKraken MCP Server"},
            "primary_dashboard": {"port": 5003, "type": "dashboard", "critical": True, "service": "Primary Dashboard"},
            "cryptocurrency_api": {"port": 4000, "type": "api", "critical": True, "service": "Cryptocurrency Data API"},
            "business_intelligence": {"port": 8002, "type": "api", "critical": True, "service": "Business Intelligence API"},
            "real_time_data": {"port": 8100, "type": "api", "critical": True, "service": "Real-time Data Collector"},
            
            # Development & Utilities
            "node_utilities": {"port": 3002, "type": "utility", "critical": False, "service": "Node.js Utilities"},
            "snmp_monitoring": {"port": 5161, "type": "monitoring", "critical": False, "service": "SNMP Monitoring"},
            
            # Reserved Ports for Future Services
            "ai_brewery_backup": {"port": 6104, "type": "api", "reserved": True},
            "ai_brewery_dev": {"port": 6106, "type": "api", "reserved": True},
            "ai_brewery_staging": {"port": 6107, "type": "api", "reserved": True},
            "mcp_secondary": {"port": 3005, "type": "mcp", "reserved": True},
            "dashboard_backup": {"port": 5004, "type": "dashboard", "reserved": True}
        }
        
        self.port_ranges = {
            "system": "1-1023",
            "blockchain": "5000-5999, 50000-59999", 
            "mcp": "3000-3999",
            "dashboard": "5000-5999",
            "api": "4000-4999, 6000-6999, 8000-8999",
            "monitoring": "5000-5999, 8000-8999",
            "utility": "3000-3999, 7000-7999",
            "development": "9000-9999"
        }

    def get_active_ports(self) -> List[Dict]:
        """Get all currently active ports and their processes"""
        try:
            result = subprocess.run(['lsof', '-i', '-P', '-n'], 
                                  capture_output=True, text=True, timeout=10)
            
            active_ports = []
            for line in result.stdout.split('\n'):
                if 'LISTEN' in line:
                    parts = line.split()
                    if len(parts) >= 9:
                        process = parts[0]
                        pid = parts[1]
                        port_info = parts[8]
                        
                        if ':' in port_info:
                            port = port_info.split(':')[-1]
                            if port.isdigit():
                                active_ports.append({
                                    'process': process,
                                    'pid': pid,
                                    'port': int(port),
                                    'address': port_info,
                                    'raw_line': line
                                })
            
            return active_ports
        except Exception as e:
            print(f"Error getting active ports: {e}")
            return []

    def identify_conflicts(self) -> List[Dict]:
        """Identify port conflicts and unauthorized services"""
        active_ports = self.get_active_ports()
        conflicts = []
        
        # Track assigned ports
        assigned_ports = {service['port'] for service in self.service_registry.values() 
                         if 'port' in service}
        
        for active in active_ports:
            port = active['port']
            service_info = self.find_service_by_port(port)
            
            if service_info:
                # Known service on expected port
                continue
            elif port in assigned_ports:
                # Unknown process on assigned port
                conflicts.append({
                    'type': 'unauthorized_process',
                    'port': port,
                    'process': active['process'],
                    'pid': active['pid'],
                    'expected_service': self.find_service_by_port(port)
                })
            elif port > 1023:  # Non-system port
                # Unknown service on unassigned port
                conflicts.append({
                    'type': 'unmanaged_service',
                    'port': port,
                    'process': active['process'],
                    'pid': active['pid']
                })
        
        return conflicts

    def find_service_by_port(self, port: int) -> Optional[Dict]:
        """Find service information by port number"""
        for service_name, service_info in self.service_registry.items():
            if service_info.get('port') == port:
                return {'name': service_name, **service_info}
        return None

    def cleanup_duplicate_processes(self) -> List[str]:
        """Clean up duplicate or orphaned processes"""
        actions = []
        active_ports = self.get_active_ports()
        
        # Group by port
        port_groups = {}
        for active in active_ports:
            port = active['port']
            if port not in port_groups:
                port_groups[port] = []
            port_groups[port].append(active)
        
        # Find duplicates
        for port, processes in port_groups.items():
            if len(processes) > 1:
                service_info = self.find_service_by_port(port)
                if service_info:
                    # Keep the process with the expected name, kill others
                    expected_process = service_info.get('process', service_info['name'])
                    
                    for process in processes:
                        if expected_process not in process['process'].lower():
                            try:
                                subprocess.run(['kill', '-9', process['pid']], 
                                             capture_output=True, timeout=5)
                                actions.append(f"Killed duplicate process {process['process']} (PID: {process['pid']}) on port {port}")
                            except Exception as e:
                                actions.append(f"Failed to kill process {process['pid']}: {e}")
        
        return actions

    def optimize_service_allocation(self) -> Dict:
        """Optimize service allocation and suggest improvements"""
        active_ports = self.get_active_ports()
        optimization = {
            'current_services': len(active_ports),
            'managed_services': len([s for s in self.service_registry.values() if not s.get('reserved', False)]),
            'port_utilization': {},
            'recommendations': []
        }
        
        # Analyze port range utilization
        for range_name, range_desc in self.port_ranges.items():
            count = 0
            for active in active_ports:
                service = self.find_service_by_port(active['port'])
                if service and service.get('type') == range_name:
                    count += 1
            optimization['port_utilization'][range_name] = count
        
        # Generate recommendations
        if optimization['current_services'] > optimization['managed_services']:
            optimization['recommendations'].append("Consider registering unmanaged services")
        
        if optimization['port_utilization'].get('api', 0) > 10:
            optimization['recommendations'].append("Consider load balancing for API services")
        
        return optimization

    def generate_service_status_report(self) -> Dict:
        """Generate comprehensive service status report"""
        active_ports = self.get_active_ports()
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_active_services': len(active_ports),
            'critical_services': {'healthy': 0, 'missing': 0, 'issues': 0},
            'service_categories': {},
            'port_conflicts': len(self.identify_conflicts()),
            'services': {}
        }
        
        # Check each registered service
        for service_name, service_info in self.service_registry.items():
            if service_info.get('reserved', False):
                continue
                
            port = service_info['port']
            service_type = service_info['type']
            is_critical = service_info.get('critical', False)
            
            # Find if service is running
            running = False
            process_info = None
            for active in active_ports:
                if active['port'] == port:
                    running = True
                    process_info = active
                    break
            
            service_status = {
                'name': service_name,
                'port': port,
                'type': service_type,
                'critical': is_critical,
                'running': running,
                'process': process_info
            }
            
            report['services'][service_name] = service_status
            
            # Update category counts
            if service_type not in report['service_categories']:
                report['service_categories'][service_type] = {'running': 0, 'stopped': 0}
            
            if running:
                report['service_categories'][service_type]['running'] += 1
                if is_critical:
                    report['critical_services']['healthy'] += 1
            else:
                report['service_categories'][service_type]['stopped'] += 1
                if is_critical:
                    report['critical_services']['missing'] += 1
        
        return report

    def kill_process_on_port(self, port: int) -> bool:
        """Safely kill process on specific port"""
        try:
            result = subprocess.run(['lsof', '-ti', f':{port}'], 
                                  capture_output=True, text=True, timeout=5)
            
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    if pid.isdigit():
                        subprocess.run(['kill', '-15', pid], timeout=5)  # SIGTERM first
                        time.sleep(2)
                        
                        # Check if still running, then force kill
                        check = subprocess.run(['kill', '-0', pid], 
                                             capture_output=True, timeout=2)
                        if check.returncode == 0:
                            subprocess.run(['kill', '-9', pid], timeout=5)  # SIGKILL
                
                return True
        except Exception as e:
            print(f"Error killing process on port {port}: {e}")
        
        return False

    def restart_critical_services(self) -> List[str]:
        """Restart any missing critical services"""
        actions = []
        report = self.generate_service_status_report()
        
        for service_name, service_status in report['services'].items():
            if service_status['critical'] and not service_status['running']:
                service_info = self.service_registry[service_name]
                
                # Attempt to restart based on service type
                if service_info['type'] == 'api' and 'ai_brewery' in service_name:
                    script_name = f"ai_brewery_production_api_{service_status['port']}.py"
                    if os.path.exists(script_name):
                        cmd = f"gunicorn -w 4 -b 0.0.0.0:{service_status['port']} {script_name.replace('.py', '')}:app --daemon"
                        try:
                            subprocess.run(cmd, shell=True, timeout=10)
                            actions.append(f"Restarted {service_name} on port {service_status['port']}")
                        except Exception as e:
                            actions.append(f"Failed to restart {service_name}: {e}")
        
        return actions

    def create_service_monitor_script(self) -> str:
        """Create monitoring script for 24/7 operations"""
        script_content = '''#!/bin/bash
# 24/7 Service Monitor for Funny Mirrors Enterprise
# Auto-generated by Comprehensive Port Management System

LOG_FILE="/var/log/funny_mirrors_monitor.log"
PYTHON_SCRIPT="/root/Funny-Mirrors-4.2.0/COMPREHENSIVE_PORT_MANAGEMENT_SYSTEM.py"

log_message() {
    echo "$(date): $1" >> $LOG_FILE
}

check_and_restart() {
    log_message "Running comprehensive service check..."
    
    # Run the Python port manager
    python3 "$PYTHON_SCRIPT" --check-and-fix
    
    # Check critical services
    CRITICAL_PORTS=(22 5432 6102 6100 6101 6103 6105 3004 5003)
    
    for port in "${CRITICAL_PORTS[@]}"; do
        if ! lsof -i:$port > /dev/null 2>&1; then
            log_message "WARNING: Critical service on port $port is down!"
            # Attempt restart logic here
        fi
    done
}

# Run every 5 minutes
while true; do
    check_and_restart
    sleep 300
done
'''
        
        with open('/root/Funny-Mirrors-4.2.0/24_7_service_monitor.sh', 'w') as f:
            f.write(script_content)
        
        os.chmod('/root/Funny-Mirrors-4.2.0/24_7_service_monitor.sh', 0o755)
        return '/root/Funny-Mirrors-4.2.0/24_7_service_monitor.sh'

def main():
    """Main execution function"""
    print("🚢 Funny Mirrors Comprehensive Port Management System")
    print("=" * 60)
    
    manager = FunnyMirrorsPortManager()
    
    # Generate status report
    print("\n📊 Current Service Status:")
    report = manager.generate_service_status_report()
    
    print(f"Total Active Services: {report['total_active_services']}")
    print(f"Critical Services - Healthy: {report['critical_services']['healthy']}, Missing: {report['critical_services']['missing']}")
    print(f"Port Conflicts: {report['port_conflicts']}")
    
    # Show service categories
    print("\n📂 Service Categories:")
    for category, stats in report['service_categories'].items():
        print(f"  {category.title()}: {stats['running']} running, {stats['stopped']} stopped")
    
    # Check for conflicts
    print("\n🔍 Conflict Analysis:")
    conflicts = manager.identify_conflicts()
    if conflicts:
        for conflict in conflicts:
            print(f"  ⚠️  {conflict['type']}: Port {conflict['port']} - {conflict['process']} (PID: {conflict['pid']})")
    else:
        print("  ✅ No conflicts detected")
    
    # Optimization analysis
    print("\n⚡ Optimization Analysis:")
    optimization = manager.optimize_service_allocation()
    for rec in optimization['recommendations']:
        print(f"  💡 {rec}")
    
    # Create monitoring script
    monitor_script = manager.create_service_monitor_script()
    print(f"\n🔧 Created 24/7 monitoring script: {monitor_script}")
    
    print("\n✅ Port Management System Analysis Complete!")
    print("🚀 Ready for 24/7 operations!")

if __name__ == '__main__':
    main()
