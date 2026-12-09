-- create a view to get the latest check results for each batch date
CREATE OR REPLACE VIEW audit.v_latest_check_results AS
SELECT cr.*, cr.run_id::text || '|' || cr.rule_id AS result_key
FROM audit.check_results cr
JOIN (
    SELECT DISTINCT ON (batch_date) batch_date, run_id
    FROM audit.check_results
    WHERE batch_date IS NOT NULL
    ORDER BY batch_date, run_ts DESC
) latest USING (batch_date, run_id);

CREATE OR REPLACE VIEW audit.v_latest_failed_samples AS
SELECT fs.*, fs.run_id::text || '|' || fs.rule_id AS result_key
FROM audit.failed_samples fs
JOIN audit.v_latest_check_results v USING (run_id, rule_id);


-- to check the number of rules and fails for each batch date
SELECT rule_id, count(*) FROM audit.v_latest_failed_samples GROUP BY rule_id ORDER BY rule_id;