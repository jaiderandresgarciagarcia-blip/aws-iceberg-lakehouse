INSERT INTO trips
SELECT *
FROM raw_trips
WHERE tpep_pickup_datetime >= TIMESTAMP '2024-01-01 00:00:00'
  AND tpep_pickup_datetime < TIMESTAMP '2024-04-01 00:00:00'
