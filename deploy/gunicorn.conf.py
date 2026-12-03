"""Reference Gunicorn settings for the Watucore API.

Run from backend/:  gunicorn -c ../deploy/gunicorn.conf.py wsgi:app
wsgi.py always loads the production configuration, which refuses to start
with unsafe settings (see app/core/production_checks.py).
Hosted platforms (render.yaml) set GUNICORN_BIND=0.0.0.0:$PORT and a fixed
GUNICORN_WORKERS: the CPU-based default can exceed a small instance's memory.
"""

import multiprocessing
import os

# Localhost by default: nginx (deploy/nginx.conf.example) is the single public entry
# point. On a platform whose own proxy is the entry point, bind to its $PORT instead.
bind = os.getenv("GUNICORN_BIND", "127.0.0.1:8000")

# Sync workers suit this request/response API; 2 x CPU + 1 is Gunicorn's starting
# point. Each worker is a separate process, which is why in-memory rate limits are
# not used: limits live in nginx (and Redis in Stage 5B).
workers = int(os.getenv("GUNICORN_WORKERS", multiprocessing.cpu_count() * 2 + 1))
worker_class = "sync"
timeout = 60            # matches nginx proxy_read_timeout
graceful_timeout = 30
keepalive = 5
max_requests = 1000     # recycle workers periodically to bound memory growth
max_requests_jitter = 100

# Only the local proxy may set X-Forwarded-* (scheme/host). Client IPs are taken
# from nginx's overwritten X-Forwarded-For by the app's ProxyFix (PROXY_FIX_COUNT=1).
forwarded_allow_ips = "127.0.0.1"

# Logs to stdout/stderr for the process manager (systemd/journald, Docker) to collect.
# The access log records method, path, status and timing; tokens never travel in URLs
# (Authorization header and httpOnly cookie only), and headers are not logged.
accesslog = "-"
errorlog = "-"
loglevel = os.getenv("GUNICORN_LOG_LEVEL", "info")
access_log_format = '%(h)s "%(m)s %(U)s" %(s)s %(b)s %(M)sms'

# Never in production: code reloading and debug belong to local development only.
reload = False
