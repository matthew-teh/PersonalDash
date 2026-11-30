# This file is used to migrate RocksDB key:value to TypeSense, also for testing if it works.

from rocksdict import Rdict
from dotenv import load_dotenv
import typesense
load_dotenv()

api = 'xyz'
db = Rdict("assets/databases/timezones.db")

client = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517",
        "protocol" : "http"
    }], # type:ignore
    'api_key' : api
}) # type:ignore

'''
print("Connected.")
try:
    client.collections["timezones"].delete()
    client.collections.create({
        "name" : "timezones",
        "fields" : [
            {"name" : "timezone", "type": "string"},
            {"name" : "offset", "type" : "string"}
        ],
        "token_separators": ["/", "_"]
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
        batch = []'''
#importings

params = {
    'q': 'Kuala',
    'query_by' : 'timezone',
}

results = client.collections["timezones"].documents.search(params) # type:ignore

for hits in results["hits"]:
    print(hits["document"])
