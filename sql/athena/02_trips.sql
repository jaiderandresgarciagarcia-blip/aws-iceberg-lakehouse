CREATE TABLE IF NOT EXISTS trips (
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
PARTITIONED BY (day(tpep_pickup_datetime))
LOCATION 's3://${LAKE_BUCKET}/trips/'
TBLPROPERTIES (
  'table_type' = 'ICEBERG',
  'format' = 'parquet',
  'write_compression' = 'zstd'
)
