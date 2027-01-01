import requests, ntplib
import os, typesense, ast, redis, json, re
from typing import cast
from zoneinfo import ZoneInfo
from datetime import datetime, timezone, timedelta, UTC, date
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

def make_ntp_req():
    return ntp.request(
        host='localhost',
        port='65516' if ENV == "DEV" else '60016',
        version=3,
        timeout=1
    )
    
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
            r.hset(f"crypto:{sym}", mapping={
                "data" : json.dumps([{"price": str(round(float(c[4]),2))} for c in candles])
            })
            r.expire(f"crypto:{sym}", 300)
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

        print(result)
        return str(result.split('/')[0])
    except:
        return ''


def weather_desc_img(wetcode: str):
    para = {
        'q': str(int(wetcode)),
        'query_by' : 'code'
    }
    x = ""
    try:
        x = str(ts.collections["weathercodes"].documents.search(para)["hits"][-1]["document"]["info"]) #type:ignore
    except Exception as e:
        print(e)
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

    response = make_ntp_req()
    dt_utc = datetime.fromtimestamp(response.tx_time, tz=UTC)
    zoneinfo = ZoneInfo(timezone_id)
    dt_local = dt_utc.astimezone(zoneinfo)
    dst = dt_local.dst() != timedelta(0)

    date, timex, dst =f"{dt_local.strftime('%Y-%m-%d %H:%M:%S')} {dst}".split(' ')
    return [{"timezone": timezone_id.replace("/", ", ").replace("_", " "), "tz": dt_local.strftime('%z'), "date": date, "time": timex, "dst": str(dst)}]

def terracd_get_countdown(formatted=True):
    unix = make_ntp_req().tx_time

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


def weather_v2_data(area, timezone):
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
    # GET WEATHER DATA AND PARSE TO it.

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "daily": [
            "weather_code",
            "temperature_2m_mean",
            "apparent_temperature_mean",
            "relative_humidity_2m_mean",
            "temperature_2m_min", # For Current Use
            "temperature_2m_max", # For Current Use
        ],
        "timezone": "auto", # Bug fix for auto timezone.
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

    # Parse with format: {"info": "TEMP_HIGH_LOW_FEELS_HUMID_IMG_DESC"}, using split("_")
    # Parse with format: {"forecast01": "TEMP_FEELS_HUMID_DAY_IMG"}, # continue with forecast 01-06
    daily = response["daily"]
    Ddesc, Dimg = weather_desc_img(daily["weather_code"][0])
    result = [
        {"info": f"{round(daily["temperature_2m_mean"][0])}_{round(daily["temperature_2m_max"][0])}_{round(daily["temperature_2m_min"][0])}_{round(daily["apparent_temperature_mean"][0])}_{daily["relative_humidity_2m_mean"][0]}_{Ddesc}_{Dimg}"},
    ]
    # Preserved index 0 
    for i in range(1, 7):  # Total index: 6 + 1 ( start 1 ), 6 start 0
        fDesc, fImg = weather_desc_img(daily["weather_code"][i])
        day = datetime.fromisoformat(f"{daily["time"][i]}T00:00{timezone}").strftime("%a")
        result.append({
            f"forecast0{i}" : f"{round(daily["temperature_2m_mean"][i])}_{round(daily["apparent_temperature_mean"][i])}_{daily["relative_humidity_2m_mean"][i]}_{day}_{fImg}"
        })
    return result

def weather_v2_suggestions(area):
    if area == "":
        return ""
    para = {
        "q" : area,
        'query_by' : 'city',
        "sort_by": "_text_match:desc",
        "prioritize_exact_match": True, # Bug fix: Enter London but Set New London
    }
        
    response = ts.collections["worldcities"].documents.search(para)["hits"][:5] #type:ignore

    parts = []
    for r in response:
        first, second = r["document"]["city"].split("/", 1)
        first_clean = first.replace("_", " ")
        second_clean = second.replace("_", " ")
        parts.append(f"{first_clean}/{second_clean}")
    
    results = "_".join(parts)
    return results

def clock_v2_suggestions(area):
    if area == "":
        return ""

    para = {
        "q" : area,
        'query_by': 'city',
        "sort_by": "_text_match:desc",
        "prioritize_exact_match": True, 
    }
    response = []
    try :
        response = ts.collections["timezones"].documents.search(para)["hits"][:5] #type:ignore
    except Exception as e:
        print(e)
        return ""

    parts = []
    for r in response:
        region, city = r["document"]["city"].split("/", 1)
        city_clean = city.replace("_", " ")
        region_clean = region.replace("_", " ")
        parts.append(f"{city_clean}/{region_clean}")
    
    results = "_".join(parts)
    
    return results

def countdown_v2(target: str, name: str):
    try: 
        target_unix = datetime.strptime(target.strip(), "%Y-%m-%d %H:%M:%S %z").astimezone(UTC).timestamp()
        
        now = make_ntp_req()
    
        remaining = max(0, int(target_unix - now.tx_time))
    
        days = remaining // 86400
        hours = (remaining % 86400) // 3600
        minutes = (remaining % 3600) // 60
        seconds = remaining % 60

        passed = "True" if remaining <= 0 else "False"
        
        response = [{
            "target": target,
            "name": name
        },
        {
            "days" : str(days),
            "hours" : str(hours),
            "minutes" : str(minutes),
            "seconds": str(seconds),
            "passed": passed,
        }]
    
        return response
    except Exception as e:
        print(e)
        return [{"ERROR": "ERROR"}]

def validate_cd(field : list):
    date = (field[0] or "").strip()
    time = (field[1] or "").strip()
    tz = (field[2] or "").strip()

    # Date
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except Exception as e:
        return False, ""

    # Time
    try: 
        datetime.strptime(time, "%H:%M:%S")
    except Exception as e:
        return False, ""

    # Timezone
    t = re.compile(r"^[+-](?:0\d|1[0-4])[0-5]\d$")
    if not t.match(tz):
        return False, ""

    processed = f"{date} {time} {tz}"
    try:
        datetime.strptime(processed, "%Y-%m-%d %H:%M:%S %z")
    except Exception as e:
        print(e) # here shouldnt be any error
        return True, ""

    return True, processed

def get_daily_quote():
    datetoday = str(date.today()).strip()
    
    if r.exists("quote"):
        x =  json.loads(cast(str, r.get("quote")))
        if x[0]["date"] != datetoday:
            response = requests.get("https://zenquotes.io/api/today")
            response.raise_for_status()
            info = response.json()
            r.set("quote", json.dumps(info))
            x = info
    else:
        response = requests.get("https://zenquotes.io/api/today")
        response.raise_for_status()
        info = response.json()
        r.set("quote", json.dumps(info))
        x = info

    data = x[0]
    return [{
        "quote": data["q"],
        "author": data["a"],
        "date": data["date"],
    }]