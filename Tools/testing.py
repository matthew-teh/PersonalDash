import typesense

api = 'xyz'
ts = typesense.Client({
    "nodes" : [{
        "host" : "localhost",
        "port" : "60017",
        "protocol" : "http"
    }], # type:ignore
    'api_key' : api
})

para = {
    "q" : "Kuala",
    'query_by' : 'city',
    "exact_match_string_fields": "city"
}
    
result = ts.collections["worldcities"].documents.search(para)["hits"][:5] #[-1]["document"]["city"]) #type: ignore


for r in result:
    print(str(r["document"]["city"]).split("/")[0])