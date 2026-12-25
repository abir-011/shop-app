import os
import random
import socket

from flask import Flask, render_template_string, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)

# Counts shop requests by result. Prometheus reads it from /metrics.
REQUESTS = Counter("shop_requests_total", "Shop requests", ["status"])
# Start both at 0, so "no errors yet" shows as 0 instead of missing.
REQUESTS.labels("200")
REQUESTS.labels("500")

VERSION = os.getenv("VERSION", "dev")
# Share of requests that fail on purpose, 0 to 1. Used later to demo a bad release.
FAIL_RATE = float(os.getenv("FAIL_RATE", "0"))

PRODUCTS = [("Keyboard", 999), ("Mouse", 499), ("Headphones", 1499)]

PAGE = """<!doctype html>
<title>Mini Shop</title>
<style>
  body { font-family: system-ui; max-width: 640px; margin: 48px auto; padding: 0 16px; }
  .version { font-size: 56px; font-weight: 700; }
  li { padding: 6px 0; }
</style>
<h1>Mini Shop</h1>
<div class="version">{{ version }}</div>
<p>Served by: <code>{{ host }}</code></p>
<ul>{% for name, price in products %}<li>{{ name }}: ₹{{ price }}</li>{% endfor %}</ul>
"""


@app.get("/")
def home():
    if random.random() < FAIL_RATE:
        return "Something broke", 500
    return render_template_string(
        PAGE, version=VERSION, host=socket.gethostname(), products=PRODUCTS
    )


@app.after_request
def count_request(response):
    # Skip automatic checks, so only real visits are counted.
    if request.path not in ("/healthz", "/metrics"):
        REQUESTS.labels(str(response.status_code)).inc()
    return response


@app.get("/healthz")
def healthz():
    return "ok"


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
