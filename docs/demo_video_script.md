# Demo script (about 5 minutes)

| Time | Show | Say |
|---|---|---|
| 0:00 | `data/raw/` | Six disconnected sources; different ids, date formats and statuses |
| 0:40 | `python run_pipeline.py --reset` | One command profiles, cleans, loads and reports |
| 1:30 | `reports/02_data_quality_summary.md` | What was wrong and what was done about it |
| 2:00 | MySQL: `SHOW TABLES;` and one order with its items, payment and delivery | One central record |
| 2:40 | `python m3_load_mysql.py data/incremental/batch_01`, then run it again | Only changes load; the rerun loads nothing |
| 3:20 | `reports/04_reconciliation_report.md` | Money at risk: cancelled but paid, mismatches |
| 4:00 | Excel dashboard, change the filters | One view for management |
