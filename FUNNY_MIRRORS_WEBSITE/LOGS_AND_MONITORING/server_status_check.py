#!/usr/bin/env python3
"""
🚀 FUNNY MIRRORS SERVER STATUS CHECKER
Real-time server health and service monitoring
"""

import subprocess
import json
import psutil
import time
from datetime import datetime

class ServerStatusChecker:
    def __init__(self):
        # Critical services that should be running
        self.critical_services = {
            22: "SSH Server",
            5432: "PostgreSQL Database", 
            6102: "AI Brewery Main API",
            6100: "AI Brewery Analytics",
            6101: "AI Brewery Validator",
            6103: "AI Brewery Monitoring",
            6105: "AI Brewery Enterprise",
            3004: "GitKraken MCP Server",
            5003: "Primary Dashboard",
            4000: "Cryptocurrency API",
            8002: "Business Intelligence API",
            8100: "Real-time Data Collector"
        }
        
    def get_system_health(self):
        """Get overall system health metrics"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu_usage': cpu_percent,
            'memory_usage': memory.percent,
            'memory_available': f"{memory.available / (1024**3):.1f} GB",
            'disk_usage': disk.percent,
            'disk_free': f"{disk.free / (1024**3):.1f} GB",
            'uptime': self.get_uptime()
        }
    
    def get_uptime(self):
        """Get system uptime"""
        try:
            with open('/proc/uptime', 'r') as f:
                uptime_seconds = float(f.readline().split()[0])
                days = int(uptime_seconds // 86400)
                hours = int((uptime_seconds % 86400) // 3600)
                minutes = int((uptime_seconds % 3600) // 60)
                return f"{days}d {hours}h {minutes}m"
        except:
            return "Unknown"
    
    def check_port_status(self, port):
        """Check if a specific port is listening"""
        try:
            result = subprocess.run(
                ['lsof', '-i', f':{port}', '-t'], 
                capture_output=True, text=True, timeout=5
            )
            return len(result.stdout.strip()) > 0
        except:
            return False
    
    def get_port_details(self, port):
        """Get detailed information about what's running on a port"""
        try:
            result = subprocess.run(
                ['lsof', '-i', f':{port}'], 
                capture_output=True, text=True, timeout=5
            )
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    # Parse the first data line (skip header)
                    parts = lines[1].split()
                    if len(parts) >= 2:
                        return {
                            'process': parts[0],
                            'pid': parts[1],
                            'user': parts[2] if len(parts) > 2 else 'unknown'
                        }
        except:
            pass
        return None
    
    def get_all_listening_ports(self):
        """Get all listening ports"""
        try:
            result = subprocess.run(
                ['lsof', '-i', '-P', '-n'], 
                capture_output=True, text=True, timeout=10
            )
            
            ports = {}
            for line in result.stdout.split('\n'):
                if 'LISTEN' in line:
                    parts = line.split()
                    if len(parts) >= 9:
                        port_info = parts[8]
                        if ':' in port_info:
                            port = port_info.split(':')[-1]
                            if port.isdigit():
                                ports[int(port)] = {
                                    'process': parts[0],
                                    'pid': parts[1],
                                    'user': parts[2],
                                    'address': port_info
                                }
            return ports
        except:
            return {}
    
    def generate_status_report(self):
        """Generate comprehensive status report"""
        print("🚀 FUNNY MIRRORS SERVER STATUS REPORT")
        print("=" * 50)
        print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # System Health
        health = self.get_system_health()
        print("💻 SYSTEM HEALTH:")
        print(f"   CPU Usage: {health['cpu_usage']:.1f}%")
        print(f"   Memory Usage: {health['memory_usage']:.1f}% ({health['memory_available']} available)")
        print(f"   Disk Usage: {health['disk_usage']:.1f}% ({health['disk_free']} free)")
        print(f"   Uptime: {health['uptime']}")
        print()
        
        # Critical Services Status
        print("🔥 CRITICAL SERVICES STATUS:")
        healthy_services = 0
        total_critical = len(self.critical_services)
        
        for port, service_name in self.critical_services.items():
            is_running = self.check_port_status(port)
            status_icon = "✅" if is_running else "❌"
            status_text = "RUNNING" if is_running else "STOPPED"
            
            details = self.get_port_details(port) if is_running else None
            detail_text = f" (PID: {details['pid']})" if details else ""
            
            print(f"   {status_icon} Port {port}: {service_name} - {status_text}{detail_text}")
            
            if is_running:
                healthy_services += 1
        
        print()
        print(f"📊 HEALTH SUMMARY: {healthy_services}/{total_critical} critical services running")
        health_percentage = (healthy_services / total_critical) * 100
        print(f"🎯 Health Score: {health_percentage:.1f}%")
        print()
        
        # Additional Running Services
        all_ports = self.get_all_listening_ports()
        additional_services = {k: v for k, v in all_ports.items() if k not in self.critical_services}
        
        if additional_services:
            print(f"🔧 ADDITIONAL SERVICES ({len(additional_services)} running):")
            for port, details in sorted(additional_services.items()):
                print(f"   • Port {port}: {details['process']} (PID: {details['pid']})")
        
        print()
        
        # Quick Actions
        if healthy_services < total_critical:
            print("⚠️  ATTENTION NEEDED:")
            print("   Some critical services are not running!")
            print("   Consider running the service restart procedures.")
        else:
            print("✅ ALL SYSTEMS OPERATIONAL")
            print("   Server is healthy and all critical services are running!")
        
        print()
        return {
            'timestamp': datetime.now().isoformat(),
            'system_health': health,
            'critical_services': {
                'healthy': healthy_services,
                'total': total_critical,
                'percentage': health_percentage
            },
            'total_services': len(all_ports),
            'status': 'healthy' if healthy_services == total_critical else 'degraded'
        }

def main():
    """Main execution function"""
    checker = ServerStatusChecker()
    report = checker.generate_status_report()
    
    # Save report to file
    with open('/root/FUNNY_MIRRORS-5/latest_server_status.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("📄 Detailed report saved to: /root/FUNNY_MIRRORS-5/latest_server_status.json")
    print()
    print("🔄 To run this check again: python3 /root/FUNNY_MIRRORS-5/server_status_check.py")
    print("⏰ For continuous monitoring: /root/FUNNY_MIRRORS-5/24_7_service_monitor.sh")

if __name__ == '__main__':
    main()
