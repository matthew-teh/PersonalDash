# This files uploads all rdict to typesense server.
from rocksdict import Rdict
from dotenv import load_dotenv
import typesense

api = 'xyz'
dbs = [
    {
        "name" : "assets/databases/timezones.db",
        "collections_name" : "timezones",
        "name01" : "city",
        "name02" : "offset",
        "separators" : ["/", "_"]
    },
    {
        "name": "assets/databases/worldcities.db",
        "collections_name" : "worldcities",
        "name01" : "city",
        "name02" : "info",
        "separators" : ["/"] 
    }
]

client = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517",
        "protocol" : "http"
    }], # type:ignore
    'api_key' : api
}) # type:ignore

print("Connected")

for db in dbs:
    try:
        client.collections[db["collections_name"]].delete()
    except Exception as e:
        print(e)

    print(f"Processing {db["collections_name"]}")
    try:
        client.collections.create({
            "name" : db["collections_name"],
            "fields" : [
                {"name": db["name01"], "type": "string"},
                {"name": db["name02"], "type": "string"},
            ],
            "token_separators" : db["separators"]
        })
        rd = Rdict(db["name"])
        batch = []
        for key, value in rd.items():
            if "singapore" in str(key).lower():
                print("Found singapore")
                print(key)
            doc = {
                db["name01"]: str(key),
                db["name02"]: str(value)
            }
            batch.append(doc)

            if len(batch) >= 250:
                client.collections[db["collections_name"]].documents.import_(batch, {"action": "upsert"})
                batch= []

        if len(batch) > 0:
            print("Flshed remains.")
            client.collections[db["collections_name"]].documents.import_(batch, {"action" : "upsert"})
    except Exception as e:
        print(e)
        break


params = {
    'q' : 'Asia/Singapore',
    'query_by' : 'city'
}
print("Searching")
result = client.collections["timezones"].documents.search(params)["hits"] # type: ignore
