-- The 8 neighbourhoods with most active listings in each city.
SELECT city, neighbourhood, listings, median_price, pro_host_share
FROM (
    SELECT
        city,
        neighbourhood,
        count(*)                                                    AS listings,
        median(price) FILTER (WHERE room_type = 'Entire home/apt')  AS median_price,
        avg((host_listings >= 10)::INT)                             AS pro_host_share,
        row_number() OVER (PARTITION BY city ORDER BY count(*) DESC) AS rnk
    FROM active
    GROUP BY city, neighbourhood
)
WHERE rnk <= 8
ORDER BY city, listings DESC;
