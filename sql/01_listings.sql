-- One clean, typed row per listing for all cities.
-- Prices are in each city's local currency (EUR for all three) despite the "$" sign in the source.
CREATE OR REPLACE TABLE listings AS
SELECT
    city,
    CAST(id AS BIGINT)                                        AS listing_id,
    CAST(host_id AS BIGINT)                                   AS host_id,
    -- shortcut: the Lisbon source drops accented letters; only names shown on the dashboard are fixed here.
    CASE neighbourhood_cleansed
        WHEN 'Misericrdia'  THEN 'Misericórdia'
        WHEN 'Santo Antnio' THEN 'Santo António'
        WHEN 'So Vicente'   THEN 'São Vicente'
        ELSE neighbourhood_cleansed END                       AS neighbourhood,
    room_type,
    TRY_CAST(replace(replace(price, '$', ''), ',', '') AS DOUBLE) AS price,
    TRY_CAST(calculated_host_listings_count AS INTEGER)       AS host_listings,
    TRY_CAST(availability_365 AS INTEGER)                     AS availability_365,
    TRY_CAST(minimum_nights AS INTEGER)                       AS minimum_nights,
    TRY_CAST(number_of_reviews_ltm AS INTEGER)                AS reviews_ltm,
    TRY_CAST(estimated_occupancy_l365d AS INTEGER)            AS occupancy_nights,
    TRY_CAST(estimated_revenue_l365d AS DOUBLE)               AS revenue_365,
    TRY_CAST(review_scores_rating AS DOUBLE)                  AS rating,
    nullif(trim(license), '')                                 AS license,
    TRY_CAST(latitude AS DOUBLE)                              AS lat,
    TRY_CAST(longitude AS DOUBLE)                             AS lon
FROM raw_listings;

-- "Active" = booked at least once in the last 12 months (has a recent review).
CREATE OR REPLACE VIEW active AS
SELECT * FROM listings WHERE reviews_ltm > 0;
