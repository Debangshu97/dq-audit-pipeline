import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import yaml
from sqlalchemy import text

from db import get_engine

batch_date = sys.argv[1] if len(sys.argv) > 1 else None
params = {"batch_date": batch_date}

RULES = Path(__file__).resolve().parents[1] / "config" / "rules.yaml"

DDL = """
CREATE SCHEMA IF NOT EXISTS audit;
CREATE TABLE IF NOT EXISTS audit.check_results (
  run_id       text,
  run_ts       timestamp,
  rule_id      text,
  table_name   text,
  dimension    text,
  severity     text,
  rows_checked bigint,
  rows_failed  bigint,
  pass_rate    numeric(7,4),
  status       text,
  duration_s   numeric(8,2),
  batch_date   date
);
CREATE TABLE IF NOT EXISTS audit.failed_samples (
  run_id     text,
  rule_id    text,
  sample_row jsonb
);
"""


def main():
    rules = yaml.safe_load(RULES.read_text())["rules"]
    engine = get_engine()
    run_id, run_ts = uuid.uuid4().hex[:8], datetime.now()
    with engine.begin() as conn:
        conn.execute(text(DDL))
        for r in rules:
            start = time.time()
            where = f" WHERE {r['where']}" if r.get("where") else ""
            checked_sql = f"SELECT count(*) FROM {r['table']}{where}"
            checked = conn.execute(text(checked_sql), params).scalar()
            failed = conn.execute(
                text(f"SELECT count(*) FROM ({r['sql']}) f"), params
            ).scalar()
            rate = 1 - failed / checked if checked else 1
            status = "pass" if failed == 0 else r["severity"]
            conn.execute(
                text("""
                    INSERT INTO audit.check_results
                  (run_id, run_ts, rule_id, table_name, dimension, severity,
                   rows_checked, rows_failed, pass_rate, status, duration_s, batch_date)
                VALUES
                  (:run_id, :run_ts, :rule_id, :table_name, :dimension, :severity,
                   :rows_checked, :rows_failed, :pass_rate, :status, :duration_s,
                   CAST(:batch_date AS date))
                """),
                {
                    **params,
                    "run_id": run_id,
                    "run_ts": run_ts,
                    "rule_id": r["id"],
                    "table_name": r["table"],
                    "dimension": r["dimension"],
                    "severity": r["severity"],
                    "rows_checked": checked,
                    "rows_failed": failed,
                    "pass_rate": rate,
                    "status": status,
                    "duration_s": time.time() - start,
                },
            )
            if failed:
                conn.execute(
                    text(f"""
                        INSERT INTO audit.failed_samples
                        SELECT :run_id, :rule_id, to_jsonb(f)
                        FROM ({r["sql"]}) f LIMIT 20
                    """),
                    {**params, "run_id": run_id, "rule_id": r["id"]},
                )
            print(f"{status:5s} {r['id']:40s} {failed:>6,} / {checked:,}")
    print(f"run {run_id} done")


if __name__ == "__main__":
    main()
