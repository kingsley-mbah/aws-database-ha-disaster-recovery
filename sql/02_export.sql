\set ON_ERROR_STOP on
-- Read-only export from approved recovery endpoint to private results directory.
\copy (SELECT marker_id FROM dr_demo.marker ORDER BY marker_id) TO 'results/recovered.csv' WITH (FORMAT csv, HEADER true)
