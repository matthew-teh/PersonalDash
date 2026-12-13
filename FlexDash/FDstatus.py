import socket
import time
import redis
import os
import typesense
import ntplib
from dotenv import load_dotenv 

load_dotenv()
ENV = os.getenv("ENV")



def tcp_check(host: str, port: int):
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=2.0):
            ms = round((time.perf_counter() - start) * 1000, 1)
            return "UP", ms
    except:
        ms = round((time.perf_counter() - start) * 1000, 1)
        return "DOWN", ms

def get_services():
    # CHECK REDIS 
    start, db0, db1 = time.perf_counter(), 0, 0
    try:
        r = redis.Redis(
            host = 'localhost' if ENV == 'DEV' else 'dragonfly_db',
            port = 65515 if ENV == 'DEV' else 6379,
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
                "host" : "localhost" if ENV == "DEV" else "typesense",
                "port" : "65517" if ENV == "DEV" else "8108",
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
            host = 'localhost' if ENV == "DEV" else "NTP",
            port= '65516' if ENV == "DEV" else '123',
            version= 3,
            timeout=1
        )
        ms = round((time.perf_counter() - start) * 1000, 1)
        ntp0, ntp1 = "UP", ms
    except:
        ntp0, ntp1 = "DOWN", 2000

    # CHECK BINANCE
    binance0, binance1 = tcp_check("https://binance.com", 443)

    # CHECK WEATHER
    weather0, weather1 = tcp_check("https://open-meteo.com", 443)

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