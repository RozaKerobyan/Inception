bind = "0.0.0.0:5001"
backlog = 2048

workers = 2
worker_class = "sync"
timeout = 30
keepalive = 2

accesslog = "-"
errorlog = "-"
loglevel = "info"

proc_name = "my_cv_admin"
daemon = False
pidfile = None

