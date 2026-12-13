-- Headline numbers per city, over active listings (booked in the last 12 months).
WITH host_rev AS (
    SELECT city, host_id, sum(revenue_365) AS revenue
    FROM active GROUP BY city, host_id
),
ranked AS (
    SELECT *, percent_rank() OVER (PARTITION BY city ORDER BY revenue DESC) AS pr
    FROM host_rev
),
top_hosts AS (
    SELECT city, sum(revenue) FILTER (WHERE pr < 0.10) / sum(revenue) AS top10_host_revenue_share
    FROM ranked GROUP BY city
)
SELECT
    a.city,
    count(*)                                                        AS active_listings,
    count(DISTINCT host_id)                                         AS hosts,
    avg((room_type = 'Entire home/apt')::INT)                       AS entire_home_share,
    avg((host_listings >= 10)::INT)                                 AS pro_host_listing_share,
    sum(revenue_365) FILTER (WHERE host_listings >= 10) / sum(revenue_365) AS pro_host_revenue_share,
    any_value(t.top10_host_revenue_share)                           AS top10_host_revenue_share,
    median(price) FILTER (WHERE room_type = 'Entire home/apt')      AS median_price_entire_home,
    median(occupancy_nights)                                        AS median_booked_nights,
    avg((license IS NOT NULL)::INT)                                 AS licensed_share,
    avg((minimum_nights >= 31)::INT)                                AS monthly_minimum_share
FROM active a JOIN top_hosts t USING (city)
GROUP BY a.city
ORDER BY a.city;
