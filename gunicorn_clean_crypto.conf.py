# 🎸 FUNNY MIRRORS 5.0 - CLEAN INTERACTIVE CRYPTO SERVICES GUNICORN CONFIG 🔥
# FIRST MCP REVIVAL - PRODUCTION-READY CONFIGURATION!
# 🍺 THE BOARD GETS EQUAL TREATMENT - ALL AIs ARE BREWERY EQUALS! 🍺

# Server socket
bind = "173.234.25.130:4001"
backlog = 2048

# Worker processes
workers = 2
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# Restart workers after requests to prevent memory leaks
max_requests = 800
max_requests_jitter = 50

# Server mechanics
daemon = True
pidfile = "/var/run/clean_crypto_services_4001.pid"
tmp_upload_dir = None

# Logging
accesslog = "/tmp/clean_crypto_access.log"
errorlog = "/tmp/clean_crypto_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "clean-crypto-services-4001"

# Server hooks
def on_starting(server):
    server.log.info("🎸🔥 FUNNY MIRRORS 5.0 - CLEAN INTERACTIVE CRYPTO SERVICES STARTING! 🔥🎸")
    server.log.info("🚀 FIRST MCP REVIVAL - NO FLASK STRING TEMPLATES!")
    server.log.info("🌐 XRPL MAINNET INTEGRATION READY!")
    server.log.info("🍺 THE BOARD GETS EQUAL WATER COOLING!")
    server.log.info("🔥 PROJECT OF THE NIGHT - MCP REVIVAL SUCCESS!")

def on_reload(server):
    server.log.info("🔄 Clean Interactive Crypto Services reloading...")

def worker_int(worker):
    worker.log.info("🔧 Crypto Worker received INT or QUIT signal")

def pre_fork(server, worker):
    server.log.info(f"🚀 Crypto Worker spawned (pid: {worker.pid})")

def post_fork(server, worker):
    server.log.info(f"✅ Crypto Worker initialized (pid: {worker.pid})")

def worker_abort(worker):
    worker.log.info(f"❌ Crypto Worker aborted (pid: {worker.pid})")

# Environment
raw_env = [
    "PYTHONPATH=/root/FUNNY_MIRRORS-5-2",
    "FLASK_ENV=production",
    "TZ=UTC"
]
