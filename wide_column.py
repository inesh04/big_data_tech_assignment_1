import pandas as pd
import hashlib

# Design A: Partition by Driver and Month
# Store the attributes into arrays
trip = [
    "passenger_count",
    "trip_distance",
    "VendorID",
    "PULocationID",
    "DOLocationID"
]

date = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
]

revenue = [
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "congestion_surcharge",
    "total_amount"
]

# Derived attributes stored in their own array due to
# not being part of original csv attributes
created = [
    "trip_id",
    "trip_month",
    "trip_date"
]

# Read and store csv file:
df = pd.read_csv('data.csv', usecols = trip + date + revenue, nrows = 1000000, parse_dates = date)

# Print initial data:
print("\n===== Convert source data =====")
print("Primary Key: PRIMARY KEY ((PULocationID, trip_month), tpep_pickup_datetime, trip_id)")
print("   Partition Key:       (PULocationID,, trip_month)")
print("   Clustering Columns:  tpep_pickup_datetime, trip_id")
print()

print(df.head())

# Check for null values:
print(df.isnull().sum())

print(min(df.tpep_pickup_datetime))
print(max(df.tpep_pickup_datetime))

# Format the created attributes:
df['trip_month'] = df.tpep_pickup_datetime.dt.strftime("%Y-%m")
df['trip_date'] = df.tpep_pickup_datetime.dt.date
df['trip_id'] = df.index + 1

# Sort the values and store them in df:
df = df.sort_values(['tpep_pickup_datetime', 'trip_id'])

# Print the new formatted data:
print(df.head())

# Store partition key:
partition_group = df.groupby(['PULocationID', 'trip_month'])

# Print number of paritions:
print(len(partition_group))

# Create empty dictionary:
partitions = {}

# Go through each partition keys into dictionary:
for i, j in partition_group:
    partitions[i] = j.to_dict("records") 

# Print the number of partitions
print(len(partitions))

# Print the key and rows:
largest = sorted(partitions.items(), key=lambda item: len(item[1]), reverse=True)[:10]
for key, rows in largest:
    print("Partition: ", key, " Trips: ", len(rows))

# Test by printing arbitrary dates:
print("\n")
selected = [(132, '2020-01'), (237, '2020-01'), (161, '2020-01')]


# Use key to print out aribitrary dates:
for key in selected:
    print('Partition:', key, " Trips:", len(partitions[key]))

    # Print 5 trips:
    for trip in partitions[key][:5]:
        print("  ", trip['tpep_pickup_datetime'], trip['trip_id'], trip['total_amount'])

# Creating a function to help retrieve trips:
def get_trips(location, month):
    key = (location, month)

    return partitions.get(key, [])

# Task 6: 
# Calling "get_trips" to return key:
print("\n")
result = get_trips(132, "2020-01")

# Print our key:
print("Zone", 132, " Month:", "2020-01", " Trips:", len(result))

# Print trip:
for trip in result[:5]:
    print("   ", trip['tpep_pickup_datetime'], trip['trip_id'], trip['total_amount'])

###############################################################################

# Design B: Partiion by Trip Date with Hash Bucketing
print("\n===== Design B:  Hash Bucketing =====")
print("Primary Key: PRIMARY KEY ((trip_date, bucket_id), trip_id)")
print("   Partition Key:    (trip_date, bucket_id)")
print("   Clustering Column: trip_id")
print()
# Create function:
def get_bucket(tripID):
    convertToText = str(tripID)
    bucket = convertToText.encode()

    hashed = hashlib.md5(bucket)

    return int(hashed.hexdigest(), 16) % 4

# Adding a bucket_id columnn to df:
df['bucket_id'] = df['trip_id'].apply(get_bucket)

# Printing results:
print(df.head())

# Counting trips per bucket:
print("Trips per bucket:", df['bucket_id'].value_counts())

# Making partition key:
bucket_group = df.groupby(['trip_date', 'bucket_id'])

# Create empty dictionary that will store primary key:
bucket_partitions = {}

# Looping over the groups:
for l, m in bucket_group:
    bucket_partitions[l] = m.sort_values('trip_id').to_dict("records")

# Print groups:
print(len(bucket_partitions))

# Print trips per day:
print("Trips per day:", df['trip_date'].value_counts())

# Select one busy day:
selected_day = pd.to_datetime("2020-01-03").date()

# Loop over the four buckets for that day:
for b in range(4):
    key = (selected_day, b)
    bucket_trips = bucket_partitions.get(key, [])

    print("Bucket: ", b, " Trips: ", len(bucket_trips))

    for trip in bucket_trips[:3]:
        print("trip_id: ", trip['trip_id'],
              "bucket_id: ", trip['bucket_id'],
              "pickup: ", trip['tpep_pickup_datetime'])

# Retrieivng selected day's records #
# Creating empty list to store day trips:
day_trips = []

# Loop over trips:
for b in range(4):
    key = (selected_day, b)
    trips = bucket_partitions.get(key, [])

    day_trips.extend(trips)

print("Total trips on 2020-01-03 (all 4 buckets): ", len(day_trips))

# Compare partition sizes with and without bucketing #

# Print results without bucketing:
print("Without bucketing: 1 partition, size: ", len(day_trips))

# Print results with bucketing.
# Create empty list to sotre bucket sizes:
bucket_sizes = []

# Loop through 
for c in range(4):
    key = (selected_day, c)
    results = bucket_partitions.get(key, [])
    
    print("With bucketing: partition", key, " size:", len(results))

    bucket_sizes.append(len(results))

# Print largest bucket
print("Largest partition with bucketing:", max(bucket_sizes))
