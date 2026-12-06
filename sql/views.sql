-- create a view to get the latest check results for each batch date
CREATE OR REPLACE VIEW audit.v_latest_check_results AS
SELECT cr.*
FROM audit.check_results cr
JOIN (
    SELECT DISTINCT ON (batch_date) batch_date, run_id
    FROM audit.check_results
    WHERE batch_date IS NOT NULL
    ORDER BY batch_date, run_ts DESC
) latest USING (batch_date, run_id);


-- to check the number of rules and fails for each batch date
SELECT batch_date, count(*) AS rules, count(*) FILTER (WHERE status = 'fail') AS fails
FROM audit.v_latest_check_results
GROUP BY batch_date ORDER BY batch_date;