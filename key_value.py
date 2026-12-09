import csv
import json

# Open csv file:
with open('data.csv') as file :
    reader = csv.DictReader(file)

    # Create dictirionary for codes:
    # Update entry with current row's values:
    codes = {
        0: "Missing",
        1: "Credit Card",
        2: "Cash",
        3: "No Charge",
        4: "Dispute",
        5: "Unknown",
        6: "Voided Trip"
    }
    
    # Create dictionary(map):
    myDictionary = {}

    # Go through row of csv:
    for row in reader:
        # Checks if payment 
        if row["payment_type"] == '':
            payment_type = 0
        else:
            payment_type = int(row['payment_type'])
        
        fare_amount = float(row['fare_amount'])
        tip_amount = float(row['tip_amount'])
        tolls_amount = float(row['tolls_amount'])
        total_amount = float(row['total_amount'])

        # Key that will be used to lookup:
        key = "payment:" + str(payment_type)

        # If the key is not in myDict, insert into
        # myDictionary
        if key not in myDictionary:
            myDictionary[key] = {"payment_method": codes[payment_type],
                           "transaction_count": 0,
                           "total_fare": 0,
                           "total_tips": 0,
                           "total_tolls": 0,
                           "total_revenue": 0
        }

        # Update the amounts
        myDictionary[key]["transaction_count"] += 1
        myDictionary[key]["total_fare"] += fare_amount
        myDictionary[key]["total_tips"] += tip_amount
        myDictionary[key]["total_tolls"] += tolls_amount
        myDictionary[key]["total_revenue"] += total_amount

    # Go through each entry in myDict and set round
    # their decimals by 2 places
    for entry in myDictionary.values():
        entry["total_fare"] = round(entry["total_fare"], 2)
        entry["total_tips"] = round(entry["total_tips"], 2)
        entry["total_tolls"] = round(entry["total_tolls"], 2)
        entry["total_revenue"] = round(entry["total_revenue"], 2)

    # Open the json file before printing out results
    with open("key_value_output.json", "w") as outfile:
        json.dump(myDictionary, outfile, indent=4)

    # "get" method gets key from dictionary passed through
    # Returns the data
    def get(dictKey):
        # Opens the json file and saves it as "results"
        with open("key_value_output.json", "r") as results:
            data = json.load(results)

        return data.get(dictKey)

    print(myDictionary)

# Test the get method by getting results for payment methods
# with codes 1, 2, and 3
print("\nTesting \"get\" method:")
print(get("payment:1"))
print(get("payment:2"))
print(get("payment:3"))

# Create new transaction:
update_key = "payment:1"
new_trip = {
    "fare_amount": 15.00,
    "tip_amount": 3.00,
    "tolls_amount": 0.00,
    "total_amount": 21.30
}

print("\n")

# Print how it looks before update:
print("Before update: ", get(update_key))

# Update entry:
myDictionary[update_key]["transaction_count"] += 1
myDictionary[update_key]["total_fare"] += new_trip["fare_amount"]
myDictionary[update_key]["total_tips"] += new_trip["tip_amount"]
myDictionary[update_key]["total_tolls"] += new_trip["tolls_amount"]
myDictionary[update_key]["total_revenue"] += new_trip["total_amount"]

# Round again:
for field in ["total_fare", "total_tips", "total_tolls", "total_revenue"]:
        myDictionary[update_key][field] = round(myDictionary[update_key][field], 2)

# Save updated data:
with open("key_value_output.json", "w") as outfile:
    json.dump(myDictionary, outfile, indent=4)

# After update results:
print("After Update: ", get(update_key))

# get totals for disputed trips: 
print(get("payment: 4"))

print(get("payment: 5"))