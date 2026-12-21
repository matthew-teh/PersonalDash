import time
import requests

URL = "https://v8.flexdasboard.xyz/"
HEADERS = {"Connection": "close"}

for i in range(20):
    t0 = time.perf_counter()
    try:
        r = requests.get(URL, headers=HEADERS, timeout=(3.0, 8.0))
        ms = round((time.perf_counter() - t0) * 1000, 1)
        print(f"#{i} -> {r.status_code} in {ms} ms")
    except Exception as e:
        ms = round((time.perf_counter() - t0) * 1000, 1)
        print(f"#{i} -> {type(e).__name__} after {ms} ms: {e}")
    time.sleep(1)

# Evaluating why Reflex cannot ping, but standalone python can. 
