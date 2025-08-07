#!/usr/bin/env python3

"""
Gunicorn Configuration for GROK AI Integration Service
🤖 SPECIAL AI GUEST: Strategic AI consultation - Port 4050
Knowledge Database & MCP Workforce Integration
Server: 173.234.25.130 (NO LOCALHOST POLICY)
"""

# Server socket
bind = "173.234.25.130:4050"
backlog = 2048

# Worker processes
workers = 2
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Restart workers
max_requests = 1000
max_requests_jitter = 50
preload_app = True

# Logging
accesslog = "/tmp/grok_access.log"
errorlog = "/tmp/grok_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "grok-ai-guest"

# Server mechanics
daemon = False
pidfile = "/tmp/grok_ai.pid"
tmp_upload_dir = None

# SSL (none for internal API)
keyfile = None
certfile = None

# Custom log messages for GROK integration
def when_ready(server):
    server.log.info("🤖 GROK AI Integration Service Ready!")
    server.log.info("🚀 SPECIAL AI GUEST - Strategic consultation active!")
    server.log.info("🍺 Special guest brew ready for knowledge sharing!")

def worker_int(worker):
    worker.log.info("🤖 GROK Worker interrupted (pid: %s)", worker.pid)
    worker.log.info("🚀 Special AI guest service restarting!")

def post_worker_init(worker):
    worker.log.info("🤖 GROK Worker initialized (pid: %s)", worker.pid)
    worker.log.info("✅ Special AI guest ready for consultation!")

def post_fork(server, worker):
    server.log.info("🚀 GROK Worker spawned (pid: [booting])")
    server.log.info("🤖 Strategic AI consultation system starting!")
