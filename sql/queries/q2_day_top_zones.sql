SELECT pulocationid, count(*) AS trips
FROM trips
WHERE tpep_pickup_datetime >= TIMESTAMP '2024-03-15 00:00:00'
  AND tpep_pickup_datetime < TIMESTAMP '2024-03-16 00:00:00'
GROUP BY 1
ORDER BY 2 DESC
LIMIT 10
