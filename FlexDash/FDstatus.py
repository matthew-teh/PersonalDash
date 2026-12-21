import subprocess
import time
import redis
import os
import typesense
import ntplib
from dotenv import load_dotenv 

load_dotenv()
ENV = os.getenv("ENV")
# New architecture: Trying to get frm REDIS data. 
def http_check(url: str) -> tuple[str, float]:
    start = time.perf_counter()
    cmd = [
        "curl",
        "-sS",
        "-L",
        "--max-time",
        "8",
        "-o",
        "/dev/null",
        "-w",
        "%{http_code}",
        url,
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10,
        )
        ms = round((time.perf_counter() - start) * 1000, 1)
        if result.returncode != 0:
            print(f"Failed to ping: {url}, Exception : {result.stderr.strip()}")
            return "DOWN", ms

        code = int(result.stdout.strip() or 0)
        return ("UP" if 200 <= code < 400 else "DOWN"), ms
    except Exception as e:
        ms = round((time.perf_counter() - start) * 1000, 1)
        print(f"Failed to ping: {url}, Exception : {e}")
        return "DOWN", ms
    
def get_services():
    # CHECK REDIS 
    start, db0, db1 = time.perf_counter(), 0, 0
    try:
        r = redis.Redis(
            host = 'localhost' ,
            port = 65515 if ENV == 'DEV' else 60015,
            decode_responses= True,
            db=0
        )
        r.set("test:PING", "TEST")
        r.delete("test:PING")
        ms = round((time.perf_counter() - start) * 1000, 1)
        db0, db1 = "UP", ms
    except:
        db0, db1 = "DOWN", 2000
        
    # CHECK TYPESENSE
    start, ts0, ts1 = time.perf_counter(), "DOWN", 2000
    try:
        ts = typesense.Client({
            "nodes" : [{
                "host" : "localhost",
                "port" : "65517" if ENV == "DEV" else "60017",
                "protocol" : "http"
            }], #type:ignore
            "api_key" : 'xyz'
        })
        para = {
            'q' : 'London',
            'query_by' : 'city',
            'exact_match_string_fields' : 'city'
        }
        ts.collections["worldcities"].documents.search(para)["hits"][-1]["document"]["city"] # type:ignore 
        ms = round((time.perf_counter() - start) * 1000, 1)
        ts0, ts1 = "UP", ms
    except:
        ts0, ts1 = "DOWN", 2000

    # CHECK NTP
    start, ntp0, ntp1 = time.perf_counter(), 0, 0
    try:
        ntp = ntplib.NTPClient()
        resonse = ntp.request(
            host = 'localhost',
            port= '65516' if ENV == "DEV" else '60016',
            version= 3,
            timeout=1
        )
        ms = round((time.perf_counter() - start) * 1000, 1)
        ntp0, ntp1 = "UP", ms
    except:
        ntp0, ntp1 = "DOWN", 2000

    # CHECK BINANCE
    binance0, binance1 = http_check("https://binance.com")

    # CHECK WEATHER
    weather0, weather1 = http_check("https://open-meteo.com")

    return [
        {
            "name": "DragonflyDB", 
            "status" : db0, 
            "ms" : db1
        },
        {
            "name": "Typesense", 
            "status": ts0, 
            "ms" : ts1
        },
        {
            "name": "Network Time Protocol", 
            "status": ntp0, 
            "ms" : ntp1
        },
        {
            "name": "Binance API",
            "status": binance0, 
            "ms" : binance1
        },
        {
            "name": "Open-Meteo API",
            "status": weather0,
            "ms": weather1
        }
    ]

def get_flexdashes():
    fd  = http_check("http://localhost:3000")
    fd8 = http_check("http://127.0.0.1:60005")
    return [
        {
            "name" : "FlexDash Development",
            "status": fd[0],
            "ms": fd[1]
        },
        {
            "name" : "FlexDash V8",
            "status" : fd8[0],
            "ms" : fd8[1],
        }
    ]
    