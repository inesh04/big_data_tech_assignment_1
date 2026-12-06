import pandas as pd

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

# Read and store csv file
df = pd.read_csv('data.csv', usecols = trip + date + revenue, nrows = 1000000, parse_dates = date)


print(df.head())

print(df.isnull().sum())

print(min(df.tpep_pickup_datetime))
print(max(df.tpep_pickup_datetime))


df['trip_month'] = df.tpep_pickup_datetime.dt.strftime("%Y-%m")
df['trip_date'] = df.tpep_pickup_datetime.dt.date
df['trip_id'] = df.index + 1



df.sort_values(trip_date + trip_id)

print(df.head())