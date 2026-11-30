# This file serves as converting .sqlite3 files to rocksDB. Also for testing if it works.

import sqlite3
from rocksdict import Rdict, AccessType
from collections import defaultdict
'''
db = Rdict("assets/databases/timezones.db")


with sqlite3.connect("assets/databases/timezones.sqlite3") as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM timezones")

    for row in cursor:
        db[row[0]] = row[1]


db.close()''' # FOR timezones.sqlite3

'''db = Rdict("assets/databases/worldcities.db")

cities_grouped = defaultdict(list)

with sqlite3.connect("assets/databases/worldcities.sqlite3") as conn:
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cities")
    
    for row in cursor:
        db[f"{row[0]}/{row[1]}"] = {
            'lat' : row[1],
            'lng' : row[2],
        }

    print(f"Done")''' # For worldcities.sqlite3

tz_db = Rdict("assets/databases/timezones.db")
cities_db = Rdict("assets/databases/worldcities.db")


print("Timezone:", tz_db["Pacific/Tarawa"])

