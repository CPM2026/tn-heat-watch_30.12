-- TN-HEAT WATCH PostgreSQL + PostGIS Schema (LGD Aligned for Stage 2 Govt Integration)
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE tn_districts (
    district_id SERIAL PRIMARY KEY,
    lgd_district_code VARCHAR(10) UNIQUE NOT NULL,
    district_name_en VARCHAR(100) NOT NULL,
    district_name_ta VARCHAR(150),
    is_coastal BOOLEAN DEFAULT FALSE,
    centroid_lat DOUBLE PRECISION NOT NULL,
    centroid_lon DOUBLE PRECISION NOT NULL,
    geom GEOMETRY(MultiPolygon, 4326)
);

CREATE TABLE weather_observations_forecasts (
    record_id BIGSERIAL PRIMARY KEY,
    district_id INT REFERENCES tn_districts(district_id),
    source_name VARCHAR(50) NOT NULL,
    target_timestamp TIMESTAMPTZ NOT NULL,
    temp_max_c NUMERIC(5,2),
    temp_min_c NUMERIC(5,2),
    relative_humidity_pct NUMERIC(5,2),
    heat_index_c NUMERIC(5,2),
    tn_hap_alert_level VARCHAR(15)
);

CREATE TABLE syndromic_daily_counts (
    report_id BIGSERIAL PRIMARY KEY,
    district_id INT REFERENCES tn_districts(district_id) NOT NULL,
    report_date DATE NOT NULL,
    data_source VARCHAR(30),
    suspected_heat_exhaustion INT DEFAULT 0,
    confirmed_heatstroke INT DEFAULT 0,
    heat_related_deaths INT DEFAULT 0
);
