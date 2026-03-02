web: gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:$PORT app.main:app
gpt_worker: python3 -m app.workers.gpt_worker
send_worker: python3 -m app.workers.send_worker
failed_worker: python3 -m app.workers.failed_worker
