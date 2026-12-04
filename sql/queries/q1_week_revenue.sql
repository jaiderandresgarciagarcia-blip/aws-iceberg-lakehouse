SELECT date_trunc('day', tpep_pickup_datetime) AS day,
       count(*) AS trips,
       round(sum(total_amount), 2) AS revenue
FROM trips
WHERE tpep_pickup_datetime >= TIMESTAMP '2024-02-01 00:00:00'
  AND tpep_pickup_datetime < TIMESTAMP '2024-02-08 00:00:00'
GROUP BY 1
ORDER BY 1
