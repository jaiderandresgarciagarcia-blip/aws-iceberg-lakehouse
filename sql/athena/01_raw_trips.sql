CREATE EXTERNAL TABLE IF NOT EXISTS raw_trips (
  vendorid int,
  tpep_pickup_datetime timestamp,
  tpep_dropoff_datetime timestamp,
  passenger_count bigint,
  trip_distance double,
  pulocationid int,
  dolocationid int,
  payment_type bigint,
  fare_amount double,
  tip_amount double,
  total_amount double
)
STORED AS PARQUET
LOCATION 's3://${RAW_BUCKET}/yellow/'
