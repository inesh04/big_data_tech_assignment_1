#DB document-based 
#Ines Hoxha 
#Fall 2026
import csv 
import json 
from datetime import datetime
CSV_PATH = "data.csv"
MAX_ROWS = 100_000          
PAYMENT_NAMES = {1: "Credit card", 2: "Cash", 3: "No charge", 4: "Dispute", 5: "Unknown", 6: "Voided trip"}
DATE_FORMATS = ["%Y-%m-%d %H:%M:%S", "%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M"]

def parse_dt(text):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            pass
    raise ValueError(f"Unrecognized date format: {text!r}")

def num(value, cast=float):
    value = (value or "").strip()
    return cast(float(value)) if value else cast(0)   # blank cells -> 0

documents = []
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for i, raw in enumerate(reader, start=1):
        if i > MAX_ROWS:
            break
        row = {k.strip().lower(): v for k, v in raw.items()}   # lowercase headers
        pickup, dropoff = parse_dt(row["tpep_pickup_datetime"]), parse_dt(row["tpep_dropoff_datetime"])
        ptype = num(row["payment_type"], int)
        documents.append({
            "_id": f"T{i:08d}",
            "VendorID": num(row["vendorid"], int),
            "TripDetails": {
                "PassengerCount": num(row["passenger_count"], int),
                "TripDistance": num(row["trip_distance"]),
                "TripDurationMin": round((dropoff - pickup).total_seconds() / 60, 2),
                "RatecodeID": num(row["ratecodeid"], int),
                "StoreAndFwdFlag": row["store_and_fwd_flag"],
            },
            "Pickup": {"Datetime": str(pickup), "LocationID": num(row["pulocationid"], int)},
            "Dropoff": {"Datetime": str(dropoff), "LocationID": num(row["dolocationid"], int)},
            "Payment": {"Type": ptype, "Method": PAYMENT_NAMES.get(ptype, "Other")},
            "FareDetails": {
                "Fare": num(row["fare_amount"]), "Extra": num(row["extra"]), "MTATax": num(row["mta_tax"]),
                "Tip": num(row["tip_amount"]), "Tolls": num(row["tolls_amount"]),
                "ImprovementSurcharge": num(row["improvement_surcharge"]),
                "CongestionSurcharge": num(row["congestion_surcharge"]), "Total": num(row["total_amount"]),
            },
        })

print(len(documents), "documents created")
for d in documents[:3]:
    print(json.dumps(d, indent=2))
with open("document_output.json", "w") as out:
    json.dump(documents[:3], out, indent=2)
#simulated MongoDB
class Collection:
    """Minimal stand-in for a Mongo DB collection for testing purposes."""
    def __init__(self, docs):
        self.docs = docs
        self.index = {d["_id"]: d for d in docs}  
    def find_one(self, query):
        if "_id" in query:                        
            return self.index.get(query["_id"])
        for d in self.docs:                       
            if self._match(d, query):
                return d
        return None

    @staticmethod
    def _match(doc, query):
        for path, value in query.items():         
            current = doc
            for part in path.split("."):
                current = current[part]
            if current != value:
                return False
        return True

trips = Collection(documents)

print("\n--- find_one by _id ---")
print(json.dumps(trips.find_one({"_id": "T00000002"}), indent=2))

print("\n--- find_one by nested field (first cash trip) ---")
print(json.dumps(trips.find_one({"Payment.Method": "Cash"}), indent=2))