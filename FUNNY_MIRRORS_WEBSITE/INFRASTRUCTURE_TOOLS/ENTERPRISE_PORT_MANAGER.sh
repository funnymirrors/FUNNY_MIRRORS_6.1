#!/bin/bash

# 🌐 FUNNY MIRRORS ENTERPRISE PORT MANAGER
# Master Service Configuration & Deployment Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Server Configuration
SERVER_IP="173.234.25.130"
WORKSPACE_ROOT="/root"

echo -e "${BLUE}🌐 FUNNY MIRRORS ENTERPRISE PORT MANAGER${NC}"
echo "========================================"
echo "🎯 Professional Port Architecture Implementation"
echo ""

# Port Range Definitions
declare -A PORT_RANGES=(
    ["frontend"]="3000-3999"
    ["backend"]="4000-4999" 
    ["core"]="5000-5999"
    ["mcp"]="6000-6999"
    ["development"]="7000-7999"
    ["web"]="8000-8999"
    ["monitoring"]="9000-9999"
)

# Current Service Inventory
declare -A CURRENT_SERVICES=(
    ["5005"]="XRPL Validator"
    ["5006"]="XRPL WebSocket" 
    ["6100"]="Python Service"
    ["6101"]="Gunicorn Service"
    ["6103"]="Gunicorn Service"
    ["6105"]="MCP Data Dashboard"
    ["4000"]="Core API Service"
    ["8002"]="MCP Command Center"
    ["8100"]="Python Web Service"
)

# Function to check if port is available
check_port_available() {
    local port=$1
    if ss -tlnp | grep -q ":$port "; then
        return 1  # Port is in use
    else
        return 0  # Port is available
    fi
}

# Function to display current service status
show_current_services() {
    echo -e "${GREEN}✅ CURRENT ACTIVE SERVICES:${NC}"
    echo "================================"
    
    for port in "${!CURRENT_SERVICES[@]}"; do
        local service="${CURRENT_SERVICES[$port]}"
        if ss -tlnp | grep -q ":$port "; then
            echo -e "  Port $port: ${GREEN}✅ ONLINE${NC} - $service"
        else
            echo -e "  Port $port: ${RED}❌ OFFLINE${NC} - $service"
        fi
    done
    echo ""
}

# Function to show port ranges and their purposes
show_port_architecture() {
    echo -e "${BLUE}🏗️ PORT ARCHITECTURE OVERVIEW:${NC}"
    echo "==============================="
    
    echo -e "${YELLOW}📊 PORT RANGE ALLOCATION:${NC}"
    for category in "${!PORT_RANGES[@]}"; do
        local range="${PORT_RANGES[$category]}"
        echo "  📁 $(echo $category | tr '[:lower:]' '[:upper:]'): $range"
    done
    echo ""
    
    echo -e "${YELLOW}🎭 SERVICE CATEGORIES:${NC}"
    echo "  🎨 FRONTEND (3000-3999): Dashboards, UIs, Web Apps"
    echo "  🔧 BACKEND (4000-4999):  APIs, Data Processing"
    echo "  💎 CORE (5000-5999):     XRPL, Databases, Infrastructure"
    echo "  🤖 MCP (6000-6999):      AI Services, Automation"
    echo "  🛠️ DEV (7000-7999):      Testing, Staging, Development"
    echo "  🌐 WEB (8000-8999):      Web Servers, CDN, Static Files"
    echo "  📊 MONITOR (9000-9999):  Metrics, Logs, Health Checks"
    echo ""
}

# Function to suggest next available ports for service categories
suggest_ports() {
    local category=$1
    local count=${2:-5}
    
    case $category in
        "board")
            local start_port=3000
            echo -e "${YELLOW}🎭 THE BOARD - Suggested Ports:${NC}"
            echo "  Frontend: 3000-3005 (Board Dashboards)"
            echo "  Backend:  4010-4014 (Board APIs)"
            ;;
        "ai")
            echo -e "${YELLOW}🤖 AI WORKFORCE - Suggested Ports:${NC}"
            echo "  Frontend: 3100-3131 (AI Dashboards)"
            echo "  Backend:  4100-4131 (AI APIs)"
            ;;
        "gitkraken")
            echo -e "${YELLOW}🐙 GITKRAKEN MCP - Suggested Ports:${NC}"
            echo "  Frontend: 3200-3204 (Dev Dashboards)"
            echo "  Backend:  4200-4204 (Dev APIs)"
            ;;
        "revenue")
            echo -e "${YELLOW}💰 REVENUE SERVICES - Suggested Ports:${NC}"
            echo "  Frontend: 3300-3304 (Customer Portals)"
            echo "  Backend:  4300-4304 (Revenue APIs)"
            ;;
        "hosting")
            echo -e "${YELLOW}🌐 WEB HOSTING - Suggested Ports:${NC}"
            echo "  Frontend: 3400-3404 (Hosting Panels)"
            echo "  Web:      8000-8004 (Web Servers)"
            ;;
        "monitoring")
            echo -e "${YELLOW}📊 MONITORING - Suggested Ports:${NC}"
            echo "  Frontend: 9000-9004 (Admin Dashboards)"
            echo "  Backend:  9010-9014 (Monitoring APIs)"
            ;;
        *)
            echo "Available categories: board, ai, gitkraken, revenue, hosting, monitoring"
            ;;
    esac
    echo ""
}

# Function to check port conflicts and suggest alternatives
check_port_conflicts() {
    echo -e "${BLUE}🔍 PORT CONFLICT ANALYSIS:${NC}"
    echo "=========================="
    
    local conflicts=0
    
    # Check THE BOARD suggested ports
    echo "🎭 THE BOARD (3000-3005, 4010-4014):"
    for port in {3000..3005} {4010..4014}; do
        if ! check_port_available $port; then
            echo -e "  ⚠️  Port $port: ${RED}CONFLICT${NC}"
            ((conflicts++))
        else
            echo -e "  ✅ Port $port: ${GREEN}AVAILABLE${NC}"
        fi
    done
    
    # Check AI WORKFORCE suggested ports  
    echo "🤖 AI WORKFORCE (3100-3104, 4100-4104):"
    for port in {3100..3104} {4100..4104}; do
        if ! check_port_available $port; then
            echo -e "  ⚠️  Port $port: ${RED}CONFLICT${NC}"
            ((conflicts++))
        else
            echo -e "  ✅ Port $port: ${GREEN}AVAILABLE${NC}"
        fi
    done
    
    echo ""
    if [ $conflicts -eq 0 ]; then
        echo -e "${GREEN}🎉 NO CONFLICTS DETECTED - READY FOR DEPLOYMENT!${NC}"
    else
        echo -e "${YELLOW}⚠️  $conflicts PORT CONFLICTS DETECTED${NC}"
    fi
    echo ""
}

# Function to generate service startup scripts
generate_startup_script() {
    local service_name=$1
    local port=$2
    local service_type=$3
    
    local script_path="/root/FUNNY_MIRRORS-5/start_${service_name}_${port}.sh"
    
    cat > "$script_path" << EOF
#!/bin/bash
# Auto-generated startup script for $service_name on port $port

SERVER_IP="173.234.25.130"
SERVICE_NAME="$service_name"
PORT="$port"
SERVICE_TYPE="$service_type"

echo "🚀 Starting \$SERVICE_NAME on \$SERVER_IP:\$PORT"

case \$SERVICE_TYPE in
    "python")
        cd /root/FUNNY_MIRRORS-5
        python3 -c "
import flask
app = flask.Flask('$service_name')

@app.route('/')
def index():
    return {
        'service': '$service_name',
        'port': $port,
        'status': 'online',
        'type': '$service_type',
        'timestamp': '$(date)'
    }

@app.route('/health')
def health():
    return {'status': 'healthy', 'service': '$service_name'}

if __name__ == '__main__':
    app.run(host='\$SERVER_IP', port=\$PORT, debug=False)
"
        ;;
    "node")
        cd /root/Funny-Mirrors-4.2.0
        node -e "
const express = require('express');
const app = express();

app.get('/', (req, res) => {
    res.json({
        service: '$service_name',
        port: $port,
        status: 'online',
        type: '$service_type',
        timestamp: new Date()
    });
});

app.get('/health', (req, res) => {
    res.json({ status: 'healthy', service: '$service_name' });
});

app.listen(\$PORT, '\$SERVER_IP', () => {
    console.log(\`🚀 \$SERVICE_NAME running on \$SERVER_IP:\$PORT\`);
});
"
        ;;
    *)
        echo "Unknown service type: $service_type"
        exit 1
        ;;
esac
EOF

    chmod +x "$script_path"
    echo "✅ Created startup script: $script_path"
}

# Function to create THE BOARD services
deploy_board_services() {
    echo -e "${BLUE}🎭 DEPLOYING THE BOARD SERVICES:${NC}"
    echo "==============================="
    
    # Frontend Services
    echo "📱 Creating Frontend Services (3000-3005):"
    generate_startup_script "board_main_dashboard" 3000 "python"
    generate_startup_script "alpha_bot_dashboard" 3001 "python"
    generate_startup_script "board_analytics" 3002 "python"
    generate_startup_script "human_approval" 3003 "python"
    generate_startup_script "board_history" 3004 "python"
    generate_startup_script "emergency_controls" 3005 "python"
    
    # Backend APIs
    echo "🔧 Creating Backend APIs (4010-4014):"
    generate_startup_script "board_api" 4010 "python"
    generate_startup_script "alpha_bot_api" 4011 "python"
    generate_startup_script "xrpl_voting_api" 4012 "python"
    generate_startup_script "board_analytics_api" 4013 "python"
    generate_startup_script "notification_api" 4014 "python"
    
    echo -e "${GREEN}✅ THE BOARD services configured!${NC}"
    echo ""
}

# Function to create AI Workforce services
deploy_ai_workforce() {
    echo -e "${BLUE}🤖 DEPLOYING AI WORKFORCE SERVICES:${NC}"
    echo "==================================="
    
    # Core AI Dashboards
    echo "📱 Creating AI Dashboards (3100-3104):"
    generate_startup_script "workforce_overview" 3100 "python"
    generate_startup_script "strategy_ai_dashboard" 3101 "python"
    generate_startup_script "finance_ai_dashboard" 3102 "python"
    generate_startup_script "security_ai_dashboard" 3103 "python"
    generate_startup_script "operations_ai_dashboard" 3104 "python"
    
    # Core AI APIs
    echo "🔧 Creating AI APIs (4100-4104):"
    generate_startup_script "workforce_api" 4100 "python"
    generate_startup_script "strategy_ai_api" 4101 "python"
    generate_startup_script "finance_ai_api" 4102 "python"
    generate_startup_script "security_ai_api" 4103 "python"
    generate_startup_script "operations_ai_api" 4104 "python"
    
    echo -e "${GREEN}✅ AI WORKFORCE services configured!${NC}"
    echo ""
}

# Function to create GitKraken MCP services
deploy_gitkraken_services() {
    echo -e "${BLUE}🐙 DEPLOYING GITKRAKEN MCP SERVICES:${NC}"
    echo "===================================="
    
    # GitKraken Dashboards
    echo "📱 Creating GitKraken Dashboards (3200-3204):"
    generate_startup_script "gitkraken_main" 3200 "node"
    generate_startup_script "repository_manager" 3201 "node"
    generate_startup_script "cicd_pipeline" 3202 "node"
    generate_startup_script "code_review" 3203 "node"
    generate_startup_script "project_kanban" 3204 "node"
    
    # GitKraken APIs
    echo "🔧 Creating GitKraken APIs (4200-4204):"
    generate_startup_script "gitkraken_api" 4200 "node"
    generate_startup_script "git_operations_api" 4201 "node"
    generate_startup_script "cicd_api" 4202 "node"
    generate_startup_script "code_analysis_api" 4203 "node"
    generate_startup_script "project_api" 4204 "node"
    
    echo -e "${GREEN}✅ GITKRAKEN MCP services configured!${NC}"
    echo ""
}

# Function to create master startup script
create_master_startup() {
    local master_script="/root/FUNNY_MIRRORS-5/START_ENTERPRISE_SERVICES.sh"
    
    cat > "$master_script" << 'EOF'
#!/bin/bash
# 🚀 FUNNY MIRRORS ENTERPRISE - MASTER STARTUP SCRIPT

echo "🌐 FUNNY MIRRORS ENTERPRISE STARTUP"
echo "==================================="

# Start THE BOARD Services
echo "🎭 Starting THE BOARD services..."
/root/FUNNY_MIRRORS-5/start_board_main_dashboard_3000.sh &
/root/FUNNY_MIRRORS-5/start_alpha_bot_dashboard_3001.sh &
/root/FUNNY_MIRRORS-5/start_board_analytics_3002.sh &
/root/FUNNY_MIRRORS-5/start_board_api_4010.sh &
/root/FUNNY_MIRRORS-5/start_alpha_bot_api_4011.sh &

# Start AI Workforce Services
echo "🤖 Starting AI WORKFORCE services..."
/root/FUNNY_MIRRORS-5/start_workforce_overview_3100.sh &
/root/FUNNY_MIRRORS-5/start_strategy_ai_dashboard_3101.sh &
/root/FUNNY_MIRRORS-5/start_workforce_api_4100.sh &
/root/FUNNY_MIRRORS-5/start_strategy_ai_api_4101.sh &

# Start GitKraken Services
echo "🐙 Starting GITKRAKEN services..."
/root/FUNNY_MIRRORS-5/start_gitkraken_main_3200.sh &
/root/FUNNY_MIRRORS-5/start_gitkraken_api_4200.sh &

sleep 5

echo ""
echo "✅ ENTERPRISE SERVICES STARTED!"
echo "🌐 Access your services at: http://173.234.25.130:PORT"
echo ""
echo "🎭 THE BOARD:     http://173.234.25.130:3000"
echo "🤖 AI WORKFORCE:  http://173.234.25.130:3100" 
echo "🐙 GITKRAKEN:     http://173.234.25.130:3200"
EOF

    chmod +x "$master_script"
    echo "✅ Created master startup script: $master_script"
}

# Main menu function
show_menu() {
    echo -e "${YELLOW}🎯 PORT MANAGER MENU:${NC}"
    echo "===================="
    echo "1. Show Current Services"
    echo "2. Show Port Architecture" 
    echo "3. Check Port Conflicts"
    echo "4. Suggest Ports (board/ai/gitkraken/revenue/hosting/monitoring)"
    echo "5. Deploy THE BOARD Services"
    echo "6. Deploy AI Workforce Services"
    echo "7. Deploy GitKraken Services" 
    echo "8. Create Master Startup Script"
    echo "9. Exit"
    echo ""
}

# Main execution
case "${1:-menu}" in
    "status")
        show_current_services
        ;;
    "architecture")
        show_port_architecture
        ;;
    "conflicts")
        check_port_conflicts
        ;;
    "suggest")
        suggest_ports "$2"
        ;;
    "deploy-board")
        deploy_board_services
        ;;
    "deploy-ai")
        deploy_ai_workforce
        ;;
    "deploy-gitkraken")
        deploy_gitkraken_services
        ;;
    "master-startup")
        create_master_startup
        ;;
    "menu"|*)
        show_current_services
        show_port_architecture
        check_port_conflicts
        show_menu
        
        echo -n "Select option (1-9): "
        read choice
        case $choice in
            1) show_current_services ;;
            2) show_port_architecture ;;
            3) check_port_conflicts ;;
            4) 
                echo -n "Category (board/ai/gitkraken/revenue/hosting/monitoring): "
                read category
                suggest_ports "$category"
                ;;
            5) deploy_board_services ;;
            6) deploy_ai_workforce ;;
            7) deploy_gitkraken_services ;;
            8) create_master_startup ;;
            9) echo "Goodbye! 🎭" ;;
            *) echo "Invalid option" ;;
        esac
        ;;
esac

echo -e "${GREEN}🎯 Port management complete!${NC}"
