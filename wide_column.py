import pandas as pd

# Store the attributes into variables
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

end = pd.to_datetime('02-29-2020')
start = pd.to_datetime('01-01-2020')

print(start)
print(end)

df['trip_id'] = df.index + 1
df['trip_month'] = df.tpep_pickup_datetime.dt.strftime("%Y-%m")
df['trip_date'] = df.tpep_pickup_datetime.dt.date

print(df.head())