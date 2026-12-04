SELECT date_trunc('month', tpep_pickup_datetime) AS month,
       round(avg(trip_distance), 2) AS avg_distance
FROM trips
GROUP BY 1
ORDER BY 1
