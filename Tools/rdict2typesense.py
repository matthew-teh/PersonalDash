# This file is used to migrate RocksDB key:value to TypeSense, also for testing if it works.

from rocksdict import Rdict
from dotenv import load_dotenv
import typesense
load_dotenv()

api = 'xyz'
db = Rdict("assets/databases/worldcities.db")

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
    #client.collections["worldcities"].delete()
    client.collections.create({
        "name" : "worldcities",
        "fields" : [
            {"name" : "city", "type": "string"},
            {"name" : "info", "type" : "string"}
        ],
        "token_separators": ["/"]
    })

except Exception as e:
    raise Exception

batch = []

for key, value in db.items():
    doc = {
        "city" : str(key),
        "info" : str(value)
    }
    batch.append(doc)
    if len(batch) >= 100:
        client.collections["worldcities"].documents.import_(batch, {"action": "upsert"})
        
        batch = []
#importings'''

params = {
    'q': 'Kuala L',
    'query_by' : 'city',
}

results = client.collections["worldcities"].documents.search(params) # type:ignore

for hits in results["hits"]:
    print(hits["document"])
