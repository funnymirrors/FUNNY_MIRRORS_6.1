#!/usr/bin/env python3

"""
Gunicorn Configuration for Clean THE BOARD API
🏛️ SECOND MCP REVIVAL: Strategic AI Directors API - Port 4010
Clean Architecture: No Flask string templates
Server: 173.234.25.130 (NO LOCALHOST POLICY)
"""

# Server socket
bind = "173.234.25.130:4010"
backlog = 2048

# Worker processes
workers = 3
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Restart workers
max_requests = 1000
max_requests_jitter = 50
preload_app = True

# Logging
accesslog = "/tmp/clean_board_access.log"
errorlog = "/tmp/clean_board_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "clean-board-api"

# Server mechanics
daemon = False
pidfile = "/tmp/clean_board_api.pid"
tmp_upload_dir = None

# SSL (none for internal API)
keyfile = None
certfile = None

# Custom log messages for MCP Revival
def when_ready(server):
    server.log.info("🏛️ Clean Board API Ready!")
    server.log.info("🔥 SECOND MCP REVIVAL - THE BOARD!")
    server.log.info("🍺 THE BOARD = WORKERS = ALL EQUALS!")

def worker_int(worker):
    worker.log.info("🏛️ Board Worker interrupted (pid: %s)", worker.pid)
    worker.log.info("🔥 Strategic AI Director restarting!")

def post_worker_init(worker):
    worker.log.info("🏛️ Board Worker initialized (pid: %s)", worker.pid)
    worker.log.info("✅ Strategic AI Director ready for governance!")

def post_fork(server, worker):
    server.log.info("🚀 Board Worker spawned (pid: [booting])")
    server.log.info("🏛️ Strategic governance system starting!")
