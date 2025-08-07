#!/bin/bash
# 🔍 COMPLETE PORT ANALYSIS - BACKEND vs FRONTEND
# Find and eliminate ALL localhost ghosts!

echo "🔍 FUNNY MIRRORS COMPLETE PORT ANALYSIS"
echo "========================================"
echo "🎯 Goal: Identify Backend vs Frontend & Kill Localhost Ghosts"
echo ""

echo "📊 CURRENT ACTIVE PORTS:"
echo "========================"
netstat -tlnp | grep LISTEN | sort

echo ""
echo "🐍 PYTHON SERVICES BREAKDOWN:"
echo "============================="

# Get all Python processes with ports
ps aux | grep python | grep -v grep | while read line; do
    PID=$(echo $line | awk '{print $2}')
    COMMAND=$(echo $line | awk '{for(i=11;i<=NF;i++) printf "%s ", $i; print ""}')
    
    # Get port for this PID
    PORT_INFO=$(netstat -tlnp 2>/dev/null | grep $PID | head -1)
    if [ ! -z "$PORT_INFO" ]; then
        PORT=$(echo $PORT_INFO | awk '{print $4}' | cut -d: -f2)
        BIND_IP=$(echo $PORT_INFO | awk '{print $4}' | cut -d: -f1)
        
        echo "🔧 PID: $PID | Port: $PORT | Bind: $BIND_IP"
        echo "   Command: $COMMAND"
        
        # Determine if localhost ghost
        if [[ "$BIND_IP" == "127.0.0.1" || "$BIND_IP" == "0.0.0.0" ]]; then
            echo "   ⚠️  LOCALHOST GHOST DETECTED!"
        else
            echo "   ✅ Server IP binding - GOOD"
        fi
        
        # Try to identify service type
        if [[ "$COMMAND" == *"crypto"* ]]; then
            echo "   🔗 Type: BACKEND - Crypto Services"
        elif [[ "$COMMAND" == *"brewery"* ]]; then
            echo "   🍺 Type: BACKEND - AI Brewery"
        elif [[ "$COMMAND" == *"dashboard"* ]]; then
            echo "   📊 Type: FRONTEND - Dashboard"
        elif [[ "$COMMAND" == *"api"* ]]; then
            echo "   🔌 Type: BACKEND - API Service"
        else
            echo "   ❓ Type: UNKNOWN - Needs Investigation"
        fi
        echo ""
    fi
done

echo ""
echo "🌐 WEB SERVERS:"
echo "==============="
# Check nginx
if pgrep nginx > /dev/null; then
    echo "✅ NGINX: Running (Port 80 - FRONTEND)"
    nginx -t 2>&1 | head -3
else
    echo "❌ NGINX: Not running"
fi

# Check Apache
if pgrep apache2 > /dev/null; then
    echo "✅ APACHE: Running"
else
    echo "❌ APACHE: Not running"
fi

echo ""
echo "🔍 LOCALHOST GHOST DETECTION:"
echo "============================="

echo "👻 Services binding to localhost/127.0.0.1:"
netstat -tlnp | grep "127.0.0.1" | while read line; do
    PORT=$(echo $line | awk '{print $4}' | cut -d: -f2)
    PID=$(echo $line | awk '{print $7}' | cut -d/ -f1)
    PROCESS=$(echo $line | awk '{print $7}' | cut -d/ -f2)
    echo "   ⚠️  Port $PORT: $PROCESS (PID: $PID) - LOCALHOST GHOST!"
done

echo ""
echo "👻 Services binding to 0.0.0.0 (could be localhost ghosts):"
netstat -tlnp | grep "0.0.0.0" | while read line; do
    PORT=$(echo $line | awk '{print $4}' | cut -d: -f2)
    PID=$(echo $line | awk '{print $7}' | cut -d/ -f1)
    PROCESS=$(echo $line | awk '{print $7}' | cut -d/ -f2)
    echo "   ⚠️  Port $PORT: $PROCESS (PID: $PID) - POTENTIAL GHOST"
done

echo ""
echo "✅ GOOD SERVICES (Server IP binding):"
echo "====================================="
netstat -tlnp | grep "173.234.25.130" | while read line; do
    PORT=$(echo $line | awk '{print $4}' | cut -d: -f2)
    PID=$(echo $line | awk '{print $7}' | cut -d/ -f1)
    PROCESS=$(echo $line | awk '{print $7}' | cut -d/ -f2)
    echo "   ✅ Port $PORT: $PROCESS (PID: $PID) - SERVER BOUND"
done

echo ""
echo "🎯 RECOMMENDATIONS:"
echo "==================="
echo "BACKEND Services should bind to: 173.234.25.130"
echo "FRONTEND Services can bind to: 0.0.0.0 (but check for localhost code)"
echo ""
echo "🔧 NEXT ACTIONS:"
echo "1. Kill localhost ghost processes"
echo "2. Restart services with proper server IP binding"
echo "3. Update configuration files to use 173.234.25.130"
echo "4. Test persistence after SSH disconnect"

echo ""
echo "📋 SERVICE CLASSIFICATION:"
echo "========================="
echo "BACKEND (API/Data):"
echo "  - Crypto services"
echo "  - AI Brewery API"
echo "  - Database APIs"
echo "  - MCP services"
echo ""
echo "FRONTEND (User Interface):"
echo "  - Web dashboards"
echo "  - Static websites"
echo "  - User interfaces"
echo "  - Admin panels"
