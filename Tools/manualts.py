# This file make cache for cryptos querying .
import typesense
from pathlib import Path

api = 'xyz'
client = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517",
        "protocol" : "http"
    }], # type:ignore
    'api_key' : api
})

folder = Path("assets/crypto_icons")

try:
    client.collections.create({
        "name" : "cryptocurrency",
        "fields" : [
            {"name" : "currency", "type" : "string"}
        ]
    })

except Exception as e :
    print(e)

batch = []

for item in folder.iterdir():
    if item.is_file():
        doc = {
            "currency" : str(item.name.replace(".png", ""))
        }
        batch.append(doc)


client.collections["cryptocurrency"].documents.import_(batch, {"action": "upsert"})


# CANCELLED, NEED TO CHANGE ACHITECTURE OF WIDGETDATA BEFORE DOING THIS.