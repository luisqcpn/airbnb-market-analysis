-- How listings and estimated revenue split by host portfolio size.
WITH sized AS (
    SELECT
        city,
        revenue_365,
        CASE WHEN host_listings = 1 THEN '1'
             WHEN host_listings <= 4 THEN '2-4'
             WHEN host_listings <= 9 THEN '5-9'
             ELSE '10+' END AS host_size
    FROM active
)
SELECT
    city,
    host_size,
    count(*) / sum(count(*)) OVER (PARTITION BY city)                 AS listing_share,
    sum(revenue_365) / sum(sum(revenue_365)) OVER (PARTITION BY city) AS revenue_share
FROM sized
GROUP BY city, host_size
ORDER BY city, CASE host_size WHEN '1' THEN 1 WHEN '2-4' THEN 2 WHEN '5-9' THEN 3 ELSE 4 END;
