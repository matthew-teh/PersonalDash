# this file serve converting weathercodes.csv to typesense

import csv, typesense

with open('assets/databases/weathercodes.csv', mode='r', newline='') as file:
    reader = csv.reader(file)
    header = next(reader)

    # ['0', 'Clear sky', 'clear-day.svg']
    # FORMAT

api = 'xyz'
client = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "65517",
        "protocol" : "http"
    }], # type:ignore
    'api_key' : api
}) # type:ignore

try:
    client.collections["weathercodes"].delete()
except Exception as e:
    print(e)

try:
    client.collections.create({
        "name" : "weathercodes",
        "fields" : [
            {"name" : "code", "type" : "string"},
            {"name" : "info", "type" : "string"},
        ]
    })
    batch = []
    with open('assets/databases/weathercodes.csv', mode='r', newline='') as file:
        reader = csv.reader(file)
        header = next(reader)

        for row in reader:
            doc = {
                "code" : str(row[0]),
                "info" : f"{str(row[1])}|{str(row[2])}"
            }
            print(doc)
            batch.append(doc)
            if len(batch) > 5:
                client.collections["weathercodes"].documents.import_(batch, {"action": "upsert"})
        if len(batch) > 0:
            client.collections["weathercodes"].documents.import_(batch, {"action": "upsert"})
except Exception as e:
    print(e)


params = {
    'q' : '99',
    'query_by' : 'code'
}
x = client.collections["weathercodes"].documents.search(params)["hits"] # type: ignore
print(x[-1])