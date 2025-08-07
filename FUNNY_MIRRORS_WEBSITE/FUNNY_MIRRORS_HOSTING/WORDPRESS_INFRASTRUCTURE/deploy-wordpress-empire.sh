#!/bin/bash
# WordPress Empire Deployment Script
# Deploy complete WordPress hosting infrastructure on Funny Mirrors server

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SERVER_IP="173.234.25.130"
MYSQL_ROOT_PASSWORD=$(openssl rand -base64 32)
NGINX_SITES_DIR="/etc/nginx/sites-available"
NGINX_ENABLED_DIR="/etc/nginx/sites-enabled"
WEB_ROOT="/var/www"
LOG_FILE="/var/log/wordpress-empire-deployment.log"

# Logging function
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
    exit 1
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "$LOG_FILE"
}

info() {
    echo -e "${BLUE}[INFO]${NC} $1" | tee -a "$LOG_FILE"
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This script must be run as root (use sudo)"
    fi
}

# Create deployment banner
show_banner() {
    echo -e "${BLUE}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🏰 FUNNY MIRRORS HOSTING EMPIRE DEPLOYMENT"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Server: $SERVER_IP"
    echo "Mission: Transform from BlueHost customer to hosting provider"
    echo "Target: $5,000-$25,000/month hosting revenue"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "${NC}"
}

# Update system packages
update_system() {
    log "🔄 Updating system packages..."
    apt update && apt upgrade -y
    apt install -y curl wget unzip software-properties-common apt-transport-https ca-certificates
}

# Install MySQL Server
install_mysql() {
    log "🗄️ Installing MySQL Server..."
    
    # Set MySQL root password
    debconf-set-selections <<< "mysql-server mysql-server/root_password password $MYSQL_ROOT_PASSWORD"
    debconf-set-selections <<< "mysql-server mysql-server/root_password_again password $MYSQL_ROOT_PASSWORD"
    
    apt install -y mysql-server
    
    # Secure MySQL installation
    mysql -u root -p"$MYSQL_ROOT_PASSWORD" <<EOF
DELETE FROM mysql.user WHERE User='';
DELETE FROM mysql.user WHERE User='root' AND Host NOT IN ('localhost', '127.0.0.1', '::1');
DROP DATABASE IF EXISTS test;
DELETE FROM mysql.db WHERE Db='test' OR Db='test\\_%';
FLUSH PRIVILEGES;
EOF

    # Configure MySQL for WordPress hosting
    cat > /etc/mysql/mysql.conf.d/wordpress-optimization.cnf <<EOF
[mysqld]
# WordPress hosting optimizations
max_connections = 200
innodb_buffer_pool_size = 1G
innodb_log_file_size = 256M
innodb_log_buffer_size = 64M
innodb_flush_log_at_trx_commit = 2
query_cache_type = 1
query_cache_size = 256M
tmp_table_size = 128M
max_heap_table_size = 128M
slow_query_log = 1
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 2
EOF

    systemctl restart mysql
    systemctl enable mysql
    
    log "✅ MySQL installed and configured"
    info "MySQL root password: $MYSQL_ROOT_PASSWORD (saved to credentials file)"
    echo "$MYSQL_ROOT_PASSWORD" > /root/mysql_root_password.txt
    chmod 600 /root/mysql_root_password.txt
}

# Install PHP 8.1 with WordPress optimizations
install_php() {
    log "🐘 Installing PHP 8.1 with WordPress optimizations..."
    
    # Add PHP repository
    add-apt-repository -y ppa:ondrej/php
    apt update
    
    # Install PHP and extensions
    apt install -y php8.1 php8.1-fpm php8.1-mysql php8.1-curl php8.1-gd php8.1-mbstring \
                   php8.1-xml php8.1-xmlrpc php8.1-soap php8.1-intl php8.1-zip php8.1-cli \
                   php8.1-bcmath php8.1-imagick php8.1-redis php8.1-opcache
    
    # Configure PHP for WordPress
    cat > /etc/php/8.1/fpm/pool.d/wordpress.conf <<EOF
[wordpress]
user = www-data
group = www-data
listen = /run/php/php8.1-fpm-wordpress.sock
listen.owner = www-data
listen.group = www-data
pm = dynamic
pm.max_children = 50
pm.start_servers = 10
pm.min_spare_servers = 5
pm.max_spare_servers = 20
pm.max_requests = 1000
php_admin_value[memory_limit] = 512M
php_admin_value[upload_max_filesize] = 100M
php_admin_value[post_max_size] = 100M
php_admin_value[max_execution_time] = 300
php_admin_value[max_input_vars] = 3000
EOF

    # Optimize PHP configuration
    sed -i 's/memory_limit = .*/memory_limit = 512M/' /etc/php/8.1/fpm/php.ini
    sed -i 's/upload_max_filesize = .*/upload_max_filesize = 100M/' /etc/php/8.1/fpm/php.ini
    sed -i 's/post_max_size = .*/post_max_size = 100M/' /etc/php/8.1/fpm/php.ini
    sed -i 's/max_execution_time = .*/max_execution_time = 300/' /etc/php/8.1/fpm/php.ini
    sed -i 's/max_input_vars = .*/max_input_vars = 3000/' /etc/php/8.1/fpm/php.ini
    
    # Enable OPcache
    cat >> /etc/php/8.1/fpm/php.ini <<EOF

; WordPress OPcache optimization
opcache.enable=1
opcache.memory_consumption=256
opcache.interned_strings_buffer=16
opcache.max_accelerated_files=10000
opcache.revalidate_freq=2
opcache.save_comments=1
opcache.enable_file_override=1
EOF

    systemctl restart php8.1-fpm
    systemctl enable php8.1-fpm
    
    log "✅ PHP 8.1 installed and optimized for WordPress"
}

# Configure NGINX for WordPress hosting
configure_nginx() {
    log "🌐 Configuring NGINX for WordPress hosting..."
    
    # Create NGINX configuration for WordPress
    cat > /etc/nginx/nginx.conf <<EOF
user www-data;
worker_processes auto;
pid /run/nginx.pid;
include /etc/nginx/modules-enabled/*.conf;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    server_tokens off;
    
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
    
    # FastCGI cache
    fastcgi_cache_path /var/cache/nginx levels=1:2 keys_zone=WORDPRESS:100m inactive=60m;
    fastcgi_cache_key "\$scheme\$request_method\$host\$request_uri";
    
    # Logging
    log_format main '\$remote_addr - \$remote_user [\$time_local] "\$request" '
                   '\$status \$body_bytes_sent "\$http_referer" '
                   '"\$http_user_agent" "\$http_x_forwarded_for"';
    
    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log;
    
    # Include site configurations
    include /etc/nginx/conf.d/*.conf;
    include /etc/nginx/sites-enabled/*;
}
EOF

    # Create default WordPress site template
    cat > "$NGINX_SITES_DIR/wordpress-template" <<'EOF'
server {
    listen 80;
    server_name DOMAIN_NAME;
    root /var/www/DOMAIN_NAME/public_html;
    index index.php index.html index.htm;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    
    # WordPress specific configurations
    location / {
        try_files $uri $uri/ /index.php?$args;
    }
    
    location ~ \.php$ {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.1-fpm-wordpress.sock;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
        fastcgi_param PATH_INFO $fastcgi_path_info;
        
        # FastCGI cache
        fastcgi_cache WORDPRESS;
        fastcgi_cache_valid 200 60m;
        fastcgi_cache_bypass $skip_cache;
        fastcgi_no_cache $skip_cache;
        add_header X-FastCGI-Cache $upstream_cache_status;
    }
    
    # Cache static files
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|woff|woff2|ttf|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # WordPress security
    location ~ /\. {
        deny all;
    }
    
    location ~* /(?:uploads|files)/.*\.php$ {
        deny all;
    }
    
    location ~ ^/(wp-admin|wp-login\.php) {
        # Additional security for admin area
        limit_req zone=login burst=5 nodelay;
    }
    
    # Logging
    access_log /var/www/DOMAIN_NAME/logs/access.log;
    error_log /var/www/DOMAIN_NAME/logs/error.log;
}
EOF

    # Create rate limiting for login attempts
    cat > /etc/nginx/conf.d/rate-limit.conf <<EOF
# Rate limiting for WordPress login
limit_req_zone \$binary_remote_addr zone=login:10m rate=5r/m;
EOF

    # Create cache directory
    mkdir -p /var/cache/nginx
    chown www-data:www-data /var/cache/nginx
    
    # Test NGINX configuration
    nginx -t
    systemctl reload nginx
    
    log "✅ NGINX configured for WordPress hosting"
}

# Install WordPress CLI
install_wp_cli() {
    log "📱 Installing WordPress CLI..."
    
    curl -O https://raw.githubusercontent.com/wp-cli/wp-cli/gh-pages/installer/wp-cli.phar
    chmod +x wp-cli.phar
    mv wp-cli.phar /usr/local/bin/wp
    
    # Verify installation
    wp --info
    
    log "✅ WordPress CLI installed"
}

# Install SSL certificate automation (Let's Encrypt)
install_ssl_automation() {
    log "🔒 Installing SSL certificate automation..."
    
    # Install Certbot
    apt install -y certbot python3-certbot-nginx
    
    # Create SSL automation script
    cat > /usr/local/bin/ssl-auto-setup.sh <<'EOF'
#!/bin/bash
# Automatic SSL certificate setup for new domains

DOMAIN=$1
EMAIL="admin@funnymirrors.org"

if [ -z "$DOMAIN" ]; then
    echo "Usage: ssl-auto-setup.sh domain.com"
    exit 1
fi

# Generate SSL certificate
certbot --nginx -d "$DOMAIN" --email "$EMAIL" --agree-tos --no-eff-email --redirect

# Add to renewal cron if not already present
if ! crontab -l | grep -q "certbot renew"; then
    (crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet") | crontab -
fi

echo "SSL certificate installed for $DOMAIN"
EOF

    chmod +x /usr/local/bin/ssl-auto-setup.sh
    
    log "✅ SSL automation installed"
}

# Install Redis for object caching
install_redis() {
    log "⚡ Installing Redis for object caching..."
    
    apt install -y redis-server
    
    # Configure Redis for WordPress object caching
    sed -i 's/# maxmemory <bytes>/maxmemory 256mb/' /etc/redis/redis.conf
    sed -i 's/# maxmemory-policy noeviction/maxmemory-policy allkeys-lru/' /etc/redis/redis.conf
    
    systemctl restart redis-server
    systemctl enable redis-server
    
    log "✅ Redis installed and configured"
}

# Create WordPress provisioning script
create_provisioning_script() {
    log "🚀 Creating customer provisioning script..."
    
    cat > /usr/local/bin/provision-wordpress-customer.sh <<'EOF'
#!/bin/bash
# Provision new WordPress hosting customer

set -e

DOMAIN=$1
CUSTOMER_NAME=$2
PACKAGE=$3
EMAIL=$4

if [ $# -ne 4 ]; then
    echo "Usage: provision-wordpress-customer.sh domain.com 'Customer Name' package customer@email.com"
    echo "Packages: starter, business, enterprise, crypto-native"
    exit 1
fi

# Configuration
MYSQL_ROOT_PASSWORD=$(cat /root/mysql_root_password.txt)
WEB_ROOT="/var/www"
CUSTOMER_DIR="$WEB_ROOT/$DOMAIN"

echo "🎯 Provisioning WordPress hosting for $DOMAIN..."

# Create customer directory structure
mkdir -p "$CUSTOMER_DIR"/{public_html,logs,backups,staging}
chown -R www-data:www-data "$CUSTOMER_DIR"

# Create database and user
DB_NAME="wp_$(echo $DOMAIN | sed 's/[^a-zA-Z0-9]//g' | cut -c1-20)"
DB_USER="wp_$(echo $DOMAIN | sed 's/[^a-zA-Z0-9]//g' | cut -c1-16)"
DB_PASSWORD=$(openssl rand -base64 16)

mysql -u root -p"$MYSQL_ROOT_PASSWORD" <<MYSQL_EOF
CREATE DATABASE IF NOT EXISTS $DB_NAME;
CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON $DB_NAME.* TO '$DB_USER'@'localhost';
FLUSH PRIVILEGES;
MYSQL_EOF

# Create NGINX virtual host
sed "s/DOMAIN_NAME/$DOMAIN/g" /etc/nginx/sites-available/wordpress-template > /etc/nginx/sites-available/"$DOMAIN"
ln -sf /etc/nginx/sites-available/"$DOMAIN" /etc/nginx/sites-enabled/"$DOMAIN"

# Download and configure WordPress
cd "$CUSTOMER_DIR/public_html"
wp core download --allow-root
wp config create --dbname="$DB_NAME" --dbuser="$DB_USER" --dbpass="$DB_PASSWORD" --allow-root

# Generate WordPress salts
wp config shuffle-salts --allow-root

# Set up WordPress with customer details
wp core install --url="http://$DOMAIN" --title="$CUSTOMER_NAME Website" --admin_user="admin" --admin_password="$(openssl rand -base64 12)" --admin_email="$EMAIL" --allow-root

# Install essential plugins based on package
case $PACKAGE in
    "business"|"enterprise"|"crypto-native")
        wp plugin install wordfence redis-cache wp-rocket --activate --allow-root
        ;;
    "starter")
        wp plugin install wordfence --activate --allow-root
        ;;
esac

# Set proper permissions
chown -R www-data:www-data "$CUSTOMER_DIR"
find "$CUSTOMER_DIR" -type d -exec chmod 755 {} \;
find "$CUSTOMER_DIR" -type f -exec chmod 644 {} \;

# Test NGINX configuration and reload
nginx -t && systemctl reload nginx

# Generate SSL certificate
/usr/local/bin/ssl-auto-setup.sh "$DOMAIN"

echo "✅ WordPress hosting provisioned for $DOMAIN"
echo "Database: $DB_NAME"
echo "DB User: $DB_USER"
echo "DB Password: $DB_PASSWORD"
echo "WordPress Admin: admin"
echo "Site URL: https://$DOMAIN"

# Save customer info
cat > "$CUSTOMER_DIR/customer-info.txt" <<INFO_EOF
Customer: $CUSTOMER_NAME
Domain: $DOMAIN
Email: $EMAIL
Package: $PACKAGE
Database: $DB_NAME
DB User: $DB_USER
DB Password: $DB_PASSWORD
Provisioned: $(date)
INFO_EOF

chmod 600 "$CUSTOMER_DIR/customer-info.txt"
EOF

    chmod +x /usr/local/bin/provision-wordpress-customer.sh
    
    log "✅ Customer provisioning script created"
}

# Set up monitoring and backup systems
setup_monitoring() {
    log "📊 Setting up monitoring and backup systems..."
    
    # Install monitoring tools
    apt install -y htop iotop nethogs
    
    # Create backup script
    cat > /usr/local/bin/backup-wordpress-sites.sh <<'EOF'
#!/bin/bash
# Backup all WordPress sites

BACKUP_DIR="/var/backups/wordpress"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR"

for site_dir in /var/www/*/; do
    if [ -d "$site_dir" ] && [ -f "$site_dir/customer-info.txt" ]; then
        DOMAIN=$(basename "$site_dir")
        
        echo "Backing up $DOMAIN..."
        
        # Create site backup directory
        SITE_BACKUP_DIR="$BACKUP_DIR/$DOMAIN/$DATE"
        mkdir -p "$SITE_BACKUP_DIR"
        
        # Backup files
        tar -czf "$SITE_BACKUP_DIR/files.tar.gz" -C "$site_dir" .
        
        # Backup database
        DB_NAME=$(grep "Database:" "$site_dir/customer-info.txt" | cut -d' ' -f2)
        mysqldump --single-transaction "$DB_NAME" > "$SITE_BACKUP_DIR/database.sql"
        gzip "$SITE_BACKUP_DIR/database.sql"
        
        # Keep only last 30 days of backups
        find "$BACKUP_DIR/$DOMAIN" -type d -mtime +30 -exec rm -rf {} \; 2>/dev/null || true
        
        echo "✅ Backup completed for $DOMAIN"
    fi
done
EOF

    chmod +x /usr/local/bin/backup-wordpress-sites.sh
    
    # Set up daily backup cron job
    (crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/backup-wordpress-sites.sh") | crontab -
    
    log "✅ Monitoring and backup systems configured"
}

# Create hosting management dashboard data
create_dashboard_data() {
    log "📊 Creating hosting management dashboard data..."
    
    mkdir -p /var/www/hosting-dashboard/data
    
    # Create initial dashboard data file
    cat > /var/www/hosting-dashboard/data/hosting-stats.json <<EOF
{
    "deployment_info": {
        "server_ip": "$SERVER_IP",
        "deployment_date": "$(date -I)",
        "deployment_time": "$(date)",
        "mysql_root_password_file": "/root/mysql_root_password.txt",
        "status": "deployed"
    },
    "infrastructure": {
        "web_server": "NGINX",
        "php_version": "8.1",
        "database": "MySQL",
        "caching": "Redis + FastCGI",
        "ssl": "Let's Encrypt",
        "backup_system": "Daily automated"
    },
    "hosting_packages": {
        "starter": {
            "price": 65,
            "features": ["1 website", "10GB storage", "SSL", "daily backups"]
        },
        "business": {
            "price": 275,
            "features": ["5 websites", "50GB storage", "e-commerce", "priority support"]
        },
        "enterprise": {
            "price": 1000,
            "features": ["unlimited websites", "200GB storage", "VIP support", "API access"]
        },
        "crypto_native": {
            "price": 550,
            "features": ["XRPL integration", "NFT features", "crypto payments"]
        }
    },
    "customers": [],
    "revenue_projections": {
        "month_1": "7600-33000",
        "year_1": "25000-72500"
    }
}
EOF

    chown -R www-data:www-data /var/www/hosting-dashboard
    
    log "✅ Dashboard data created"
}

# Main deployment function
main() {
    show_banner
    check_root
    
    log "🚀 Starting WordPress Empire deployment..."
    
    update_system
    install_mysql
    install_php
    configure_nginx
    install_wp_cli
    install_ssl_automation
    install_redis
    create_provisioning_script
    setup_monitoring
    create_dashboard_data
    
    log "🎉 WordPress Empire deployment completed successfully!"
    
    echo -e "${GREEN}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🏰 WORDPRESS HOSTING EMPIRE - DEPLOYMENT COMPLETE!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ MySQL Database Server: INSTALLED"
    echo "✅ PHP 8.1 with Optimization: INSTALLED"
    echo "✅ NGINX with WordPress Config: CONFIGURED"
    echo "✅ SSL Certificate Automation: READY"
    echo "✅ Redis Object Caching: INSTALLED"
    echo "✅ Customer Provisioning: AUTOMATED"
    echo "✅ Backup System: CONFIGURED"
    echo "✅ Monitoring Tools: INSTALLED"
    echo ""
    echo "🎯 READY FOR CUSTOMERS!"
    echo ""
    echo "📋 NEXT STEPS:"
    echo "1. Provision first customer: provision-wordpress-customer.sh domain.com 'Customer Name' package email@domain.com"
    echo "2. Test WordPress installation and performance"
    echo "3. Launch customer acquisition campaigns"
    echo "4. Start earning $5,000-$25,000/month from hosting!"
    echo ""
    echo "📁 Important Files:"
    echo "- MySQL root password: /root/mysql_root_password.txt"
    echo "- Provisioning script: /usr/local/bin/provision-wordpress-customer.sh"
    echo "- SSL setup script: /usr/local/bin/ssl-auto-setup.sh"
    echo "- Backup script: /usr/local/bin/backup-wordpress-sites.sh"
    echo ""
    echo "🚀 Your hosting empire is ready to launch!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "${NC}"
}

# Run the deployment
main "$@"
