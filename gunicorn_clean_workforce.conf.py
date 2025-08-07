# 🎸 FUNNY MIRRORS 5.0 - CLEAN AI WORKFORCE DASHBOARD GUNICORN CONFIG 🔥
# PRODUCTION-READY CONFIGURATION - THE PROJECT OF THE NIGHT!
# 🍺 THE BOARD GETS EQUAL TREATMENT - ALL AIs ARE BREWERY EQUALS! 🍺

# Server socket
bind = "173.234.25.130:3100"
backlog = 2048

# Worker processes
workers = 3
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# Restart workers after this many requests, to help prevent memory leaks
max_requests = 1000
max_requests_jitter = 100

# Server mechanics
daemon = True
pidfile = "/var/run/clean_workforce_dashboard_3100.pid"
tmp_upload_dir = None

# Logging
accesslog = "/tmp/clean_workforce_access.log"
errorlog = "/tmp/clean_workforce_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "clean-ai-workforce-dashboard-3100"

# Server hooks
def on_starting(server):
    server.log.info("🎸🔥 FUNNY MIRRORS 5.0 - CLEAN AI WORKFORCE DASHBOARD STARTING! 🔥🎸")
    server.log.info("🔧 PRODUCTION-READY - NO FLASK STRING TEMPLATES!")
    server.log.info("🍺 THE BOARD GETS EQUAL WATER COOLING!")
    server.log.info("🎸 PROJECT OF THE NIGHT - REAL DATA ONLY!")

def on_reload(server):
    server.log.info("🔄 Clean AI Workforce Dashboard reloading...")

def worker_int(worker):
    worker.log.info("🔧 Worker received INT or QUIT signal")

def pre_fork(server, worker):
    server.log.info(f"🚀 Worker spawned (pid: {worker.pid})")

def post_fork(server, worker):
    server.log.info(f"✅ Worker initialized (pid: {worker.pid})")

def worker_abort(worker):
    worker.log.info(f"❌ Worker aborted (pid: {worker.pid})")

# Environment
raw_env = [
    "PYTHONPATH=/root/FUNNY_MIRRORS-5-2",
    "FLASK_ENV=production",
    "TZ=UTC"
]
