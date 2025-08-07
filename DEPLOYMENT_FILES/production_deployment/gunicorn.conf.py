#!/usr/bin/env python3
"""
🚀 FUNNY MIRRORS 5.0 - PRODUCTION GUNICORN CONFIGURATION
100% MAINNET REAL CRYPTO SERVICES - NO DEVELOPMENT SERVER
"""

# Server socket
bind = "0.0.0.0:5000"
backlog = 2048

# Worker processes
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# Restart workers after this many requests, with up to this much jitter
max_requests = 1000
max_requests_jitter = 100

# Logging
accesslog = "/var/log/funny_mirrors_crypto_access.log"
errorlog = "/var/log/funny_mirrors_crypto_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "funny-mirrors-crypto-mainnet"

# Server mechanics
daemon = False
pidfile = "/var/run/funny_mirrors_crypto.pid"
user = None
group = None
tmp_upload_dir = None

# SSL (for future HTTPS deployment)
# keyfile = "/etc/ssl/private/funnymirrors.key"
# certfile = "/etc/ssl/certs/funnymirrors.crt"

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

# Application
preload_app = True
sendfile = True

# Environment
raw_env = [
    'CRYPTO_SERVICE_ENV=production',
    'XRPL_NETWORK=mainnet',
    'ZERO_DEMO_DATA=true'
]

def on_starting(server):
    """Called just before the master process is initialized."""
    server.log.info("🚀 FUNNY MIRRORS CRYPTO - Starting PRODUCTION server")
    server.log.info("🔥 ZERO DEMO DATA - MAINNET ONLY")
    server.log.info("⚠️  All transactions use REAL XRP with actual value")

def on_reload(server):
    """Called to recycle workers during a reload via SIGHUP."""
    server.log.info("🔄 CRYPTO SERVICES - Reloading workers")

def worker_int(worker):
    """Called just after a worker has been killed by SIGINT."""
    worker.log.info("🛑 CRYPTO WORKER - Shutting down gracefully")

def on_exit(server):
    """Called just before exiting."""
    server.log.info("🔥 CRYPTO SERVICES - Production server shutdown complete")
