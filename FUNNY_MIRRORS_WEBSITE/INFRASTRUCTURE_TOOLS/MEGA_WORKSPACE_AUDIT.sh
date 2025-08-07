#!/bin/bash
# 🔍 FUNNY MIRRORS MEGA WORKSPACE AUDIT
# Find EVERYTHING - all services, all dashboards, all MCPs scattered everywhere!

echo "🔍 FUNNY MIRRORS MEGA WORKSPACE AUDIT"
echo "======================================"
echo "🎯 Goal: Find ALL services scattered across the massive workspace"
echo ""

echo "📁 WORKSPACE STRUCTURE ANALYSIS:"
echo "================================="
echo ""

echo "📋 MAIN DIRECTORIES:"
find /root -maxdepth 2 -type d -name "*FUNNY*" -o -name "*Mirrors*" -o -name "*MCP*" -o -name "*board*" 2>/dev/null | head -20

echo ""
echo "🐍 ALL PYTHON SERVICES (Everywhere):"
echo "===================================="
find /root -name "*.py" -type f | grep -E "(dashboard|mcp|brewery|crypto|board|api)" | head -30

echo ""
echo "🌐 ALL WEB/SERVER FILES:"
echo "========================"
find /root -name "*.js" -o -name "*.html" -o -name "*.php" | grep -v node_modules | head -20

echo ""
echo "🔧 ALL EXECUTABLE SCRIPTS:"
echo "=========================="
find /root -name "*.sh" -type f -executable | head -20

echo ""
echo "📊 CURRENT RUNNING PROCESSES (All):"
echo "=================================="
ps aux | grep -E "(python|node|nginx|gunicorn)" | grep -v grep | head -20

echo ""
echo "🔍 LOCALHOST SERVICES DETECTION:"
echo "================================"
echo "Services that might be running on localhost but not visible from outside:"

# Check for any localhost-bound services
netstat -tlnp | grep "127.0.0.1" | while read line; do
    PORT=$(echo $line | awk '{print $4}' | cut -d: -f2)
    PID=$(echo $line | awk '{print $7}' | cut -d/ -f1)
    PROCESS=$(echo $line | awk '{print $7}' | cut -d/ -f2)
    echo "   👻 Port $PORT: $PROCESS (PID: $PID) - LOCALHOST ONLY!"
done

echo ""
echo "📋 BOARD/MCP SPECIFIC FILES:"
echo "============================"
echo "THE BOARD files:"
find /root -name "*board*" -type f | head -10
echo ""
echo "GitKraken MCP files:"
find /root -name "*gitkraken*" -o -name "*git*mcp*" -type f | head -10
echo ""
echo "All MCP files:"
find /root -name "*mcp*" -type f | grep -v "__pycache__" | head -20

echo ""
echo "🎯 MISSING SERVICES ANALYSIS:"
echo "============================="
echo "Based on your dashboard showing 32 AIs + THE BOARD, we should have:"
echo "- THE BOARD dashboard (AI Board of Directors)"
echo "- GitKraken MCP services"
echo "- 32 individual AI services"
echo "- Multiple dashboards for different functions"
echo ""
echo "🔍 Let's find where they're hiding..."

echo ""
echo "📊 PORT USAGE vs EXPECTED SERVICES:"
echo "==================================="
CURRENT_PYTHON_SERVICES=$(netstat -tlnp | grep python | wc -l)
echo "Currently running Python services: $CURRENT_PYTHON_SERVICES"
echo "Expected based on dashboard: 32+ services"
echo "Gap: Approximately $((32 - CURRENT_PYTHON_SERVICES)) services missing"

echo ""
echo "💡 RECOMMENDATIONS:"
echo "==================="
echo "1. Consolidate workspace into organized structure"
echo "2. Create service inventory and startup scripts"
echo "3. Move localhost services to server IP binding"
echo "4. Create master dashboard showing all service status"
echo "5. Implement proper service discovery and management"

echo ""
echo "🚀 NEXT STEPS:"
echo "=============="
echo "A) Create organized folder structure"
echo "B) Move all services to proper locations"
echo "C) Create startup scripts for missing services"
echo "D) Test all services work from external access"
echo "E) Create monitoring for service health"
