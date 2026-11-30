# This file is used to migrate RocksDB key:value to TypeSense, also for testing if it works.

from rocksdict import Rdict
from dotenv import load_dotenv
import typesense, osw
load_dotenv()

api = os.getenv("TYPESENSE_KEY")
db = Rdict("assets/databases/timezones.db")
print(api)
client = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517",
        "protocol" : "http"
    }],
    'api_key' : api
})  #type: ignore


'''print("Connected.")
try:
    client.collections['timezones'].delete()
    client.collections.create({
        "name" : "timezones",
        "fields" : [
            {"name" : "timezone", "type": "string"},
            {"name" : "offset", "type" : "string"}
        ]
    })
except:
    print("ERR")
batch = []
for key, value in db.items():
    doc = {
        "timezone" : str(key),
        "offset" : str(value)
    }
    batch.append(doc)

    if len(batch) >= 100:
        client.collections["timezones"].documents.import_(batch, {"action": "upsert"})
        print("Moved 100")'''
#importings 

params = {
    'q': 'New York',
    'query_by' : 'timezone',
}

results = client.collections["timezones"].documents.search(params)

for hits in results["hits"]:
    print(hits["document"])