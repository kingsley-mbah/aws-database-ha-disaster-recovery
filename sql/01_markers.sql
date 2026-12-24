\set ON_ERROR_STOP on
DO $guard$ BEGIN
  IF current_database() <> 'dr_lab' THEN RAISE EXCEPTION 'Only disposable dr_lab database'; END IF;
END; $guard$;
CREATE SCHEMA dr_demo;
CREATE TABLE dr_demo.marker (
  marker_id bigint PRIMARY KEY,
  recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
-- Run explicit marker transactions manually, e.g.:
-- BEGIN; INSERT INTO dr_demo.marker(marker_id) VALUES (1); COMMIT;
-- Record client acknowledgment UTC externally only after successful COMMIT.
