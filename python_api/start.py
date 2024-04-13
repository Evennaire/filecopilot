import multiprocessing

bind = "127.0.0.1:5050"
workers = 2
timeout = 6000
worker_class = "geventwebsocket.gunicorn.workers.GeventWebSocketWorker"