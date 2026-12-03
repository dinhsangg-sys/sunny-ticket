import os
bind=os.environ.get('SUNNY_BIND','127.0.0.1:8000')
workers=2
worker_class='sync'
timeout=180
graceful_timeout=30
max_requests=1000
max_requests_jitter=100
accesslog='-'
errorlog='-'
forwarded_allow_ips=os.environ.get('SUNNY_TRUSTED_PROXY_IPS','127.0.0.1')
