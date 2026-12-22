import requests, ntplib
import os, typesense, ast, redis, json
from typing import cast
from zoneinfo import ZoneInfo
from datetime import datetime, timezone, timedelta, UTC
from pytz import timezone
from dotenv import load_dotenv

load_dotenv()
ENV = os.getenv("ENV")


ts = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517" if ENV == "DEV" else "60017",
        "protocol" : "http"
    }], # type:ignore
    "api_key" : 'xyz'
}) 
r = redis.Redis(
    host='localhost',
    port=65515 if ENV == 'DEV' else 60015,
    decode_responses= True,
    db=1
)

ntp = ntplib.NTPClient()


def crypto_get_price(symbol="BTCUSDT", window="1m"):
    URL = "https://api.binance.com/api/v3/klines"
    sym = symbol.upper()
    params = {
        "symbol": sym,
        "interval": window,
        "limit": 24 
    }

    try:
        if r.exists(f"crypto:{sym}"):
            return json.loads(cast(str, r.hget(f"crypto:{sym}", "data")))
        else:
            response = requests.get(URL, params=params, timeout=3)
            response.raise_for_status()
            candles = response.json()
            print("Crypto: Served by Cache")
            r.hset(f"crypto:{sym}", mapping={
                "data" : json.dumps([{"price": str(round(float(c[4]),2))} for c in candles])
            })
            r.expire(f"crypto:{sym}", 300)
            print("Crypto: Served by Binance")
            return [{"price": str(round(float(c[4]),2))} for c in candles]
    except Exception as e:
        print(e)
        return [{}]
        

def weather_get_name(name: str):
    if name == "":
        return ""
    para = {
        "q" : name,
        'query_by' : 'city',
        "exact_match_string_fields": "city"
    }
    try:
        result = str(ts.collections["worldcities"].documents.search(para)["hits"][-1]["document"]["city"]) #type: ignore
        return str(result.split('/')[0])
    except:
        return ''


def weather_desc_img(wetcode: str):
    print(f"Receivedx: {wetcode}")
    para = {
        'q': str(int(wetcode)),
        'query_by' : 'code'
    }
    x = ""
    try:
        x = str(ts.collections["weathercodes"].documents.search(para)["hits"][-1]["document"]["info"]) #type:ignore
    except Exception as e:
        print(e)
    print(f"Receivedx: {x}")
    desc, image = x.split("|")

    return desc, image

def weather_get_data(name: str):
    if name == "":
        return "", [{}]
    
    para  = {
        'q': name,
        'query_by': 'city'
    } 
    try:
        result = ast.literal_eval(str(ts.collections["worldcities"].documents.search(para)["hits"][0]["document"]["info"])) #type: ignore
        lat, lng = result["lat"], result["lng"]
    except:
        lat, lng = "", ""

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "current": [
            "relative_humidity_2m",
            "precipitation",
            "weather_code",
            "temperature_2m",
            "wind_speed_10m",
            "apparent_temperature",
            "cloud_cover",
        ],
        "timezone": "auto",
    }

    try:
        if r.exists(f"weather:{name}"):
            response = json.loads(cast(str, r.hget(f"weather:{name}", "data")))
        else:    
            response = requests.get(url, params=params).json()
            r.hset(f"weather:{name}", mapping = {
                "data" : json.dumps(response)
            })
            r.expire(f"weather:{name}", 21600)
    except Exception as e:
        print(e)
        response = {}

    current = response["current"]
    wetcode = current["weather_code"] #type:ignore

    desc, image = weather_desc_img(str(wetcode))
    result = [{
        "lat": response["latitude"],
        "lng": response["longitude"],
        "relative_humid": current["relative_humidity_2m"], 
        "precip": current["precipitation"],
        "wetcode": desc, 
        "temp": round(current["temperature_2m"]), 
        "windspd": current["wind_speed_10m"], 
        "feeltemp": round(current["apparent_temperature"]), 
        "useimg": f"/weather_icons/{image}",
        "cloudcvr" : current["cloud_cover"],
    }]
    
    return name, result


def worldclock_get_timezone(term: str = ""):
    term = term.strip().replace(' ', '_') # Remove spaces " "
    if term == "":
        return ""
    params = {
        'q' : term,
        'query_by' : 'city'
    }
    try:
        result = ts.collections["timezones"].documents.search(params)["hits"][-1]["document"]["city"] # type:ignore
    except:
        return ""
    
    if result:
        return str(result)
    else:
        return ""
        
def worldclock_get_time(term: str = ""):
    timezone_id = worldclock_get_timezone(term)
    if timezone_id == "":
        return [{}]

    response = ntp.request(
        host='localhost',
        port='65516' if ENV == "DEV" else '60016',
        version=3,
        timeout=1
    )
    dt_utc = datetime.fromtimestamp(response.tx_time, tz=UTC)
    zoneinfo = ZoneInfo(timezone_id)
    dt_local = dt_utc.astimezone(zoneinfo)
    dst = dt_local.dst() != timedelta(0)

    date, timex, dst =f"{dt_local.strftime('%Y-%m-%d %H:%M:%S')} {dst}".split(' ')
    return [{"timezone": timezone_id.replace("/", ", ").replace("_", " "), "tz": dt_local.strftime('%z'), "date": date, "time": timex, "dst": str(dst)}]

def terracd_get_countdown(formatted=True):
    unix = ntp.request(
        host='localhost',
        port='65516' if ENV == "DEV" else '60016',
        version=3,
        timeout=1
    ).tx_time

    ny_tz = timezone("America/New_York")

    ny_now = datetime.fromtimestamp(unix, ny_tz)

    d_sunday = (0 - ny_now.weekday()) % 7
    if d_sunday == 0: d_sunday = 7

    t_date = ny_now.date() + timedelta(days=d_sunday)

    t_ny = ny_tz.localize(datetime(
        t_date.year, t_date.month, t_date.day, 0, 0, 0
    ))

    t_unix = t_ny.timestamp()
    
    diff = int(t_unix - unix)
    if formatted: 
        hours = diff // 3600
        minutes = (diff % 3600) // 60
        seconds = diff % 60

        if len(str(hours)) == 1:
            hours = f"0{hours}"
        
        if len(str(minutes)) == 1:
            minutes = f"0{minutes}"

        if len(str(seconds)) == 1:
            seconds = f"0{seconds}"
            
        countdown = f"{hours}:{minutes}:{seconds}"

        return countdown
    else:
        days = round(diff / 86400)
        hours = (diff % 86400) // 3600
        minutes = (diff % 3600) // 60
        seconds = diff % 60
        return f"{days}|{hours}|{minutes}|{seconds}"


def weather_v2_data(area):
    if area == "":
        return ""

    para  = {
        'q': area,
        'query_by': 'city'
    } 

    lat, lng = "", ""
    try:    
        result = ast.literal_eval(str(ts.collections["worldcities"].documents.search(para)["hits"][0]["document"]["info"])) #type: ignore
        lat, lng = result["lat"], result["lng"]
    except Exception as e:
        print(e)
    print(f"Got LAT: {lat}, LNG: {lng}")
    # GET WEATHER DATA AND PARSE TO it.

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "daily": ["temperature_2m_max", "temperature_2m_min", "weather_code"], # USED as forecast, use index starting 1
        "current": ["temperature_2m", "relative_humidity_2m", "apparent_temperature", "weather_code"], 
        "timezone": "auto",
    }

    response = {}
    try:
        if r.exists(f"weather_v2:{area}"):
            response = json.loads(cast(str, r.hget(f"weather_v2:{area}", "data")))
        else:    
            response = requests.get(url, params=params).json()
            r.hset(f"weather_v2:{area}", mapping = {
                "data" : json.dumps(response)
            })
            r.expire(f"weather:{area}", 21600)
    except Exception as e:
        print(e)
        response = {}

    print(f"Received: {response["current"]}")

    Cdesc, Cimage = weather_desc_img(response["current"]["weather_code"])
    result = [
        {
            "C_TEMP": f"{round(response["current"]["temperature_2m"])}°",
            "C_TEXT": Cdesc,
            "C_MAX": f"{round(response["daily"]["temperature_2m_max"][-1])}°",
            "C_MIN": f"{round(response["daily"]["temperature_2m_min"][-1])}°",
            "C_FEELS": f"{round(response["current"]["apparent_temperature"])}°",
            "C_HUMID": f"{response["current"]["relative_humidity_2m"]}%",
            "C_IMG" : Cimage
        },
        {
            "F1_DAY": "MON",
            "F1_TEMP": "",
            "F1_FEELS": "",
            "F1_HUMID": "",
            "F1_IMG": "/weather_icons/cloudy-1-day.svg",
        }
    ]

    print(result)