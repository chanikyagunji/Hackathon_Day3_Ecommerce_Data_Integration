# ShopSphere Unified E-Commerce Data Integration Platform

Integrates website orders, mobile app orders, customers, products, payments and deliveries into
MySQL, then produces business reports, an order reconciliation report and a management dashboard.

> **The data is synthetic.** The brief lists columns but ships no files, so `src/generate_data.py`
> creates them with planted problems. To use real data, replace `data/raw/*.csv` (same columns) and
> `data/reference/product_mapping.csv`, then run without `--generate`. The acceptance tests expect the synthetic data.

## Run it

Needs Python 3.10+ and MySQL 8.0.19+.

```bash
pip install -r requirements.txt
sudo mysql < sql/00_create_user.sql        # once: creates the demo database user
python run_pipeline.py --reset             # --reset DROPS ShopSphere_Ecommerce_DB first
```

Incremental load (run it twice: the second run changes nothing):

```bash
python m3_load_mysql.py data/incremental/batch_01
python -m src.reports && python -m src.dashboard
```

Backend API (details in `docs/member3_database_api.md`):

```bash
python -m web.app
```

Tests (use a separate database):

```bash
DB_NAME=ShopSphere_Test python -m pytest -q
```

On Windows PowerShell: `$env:DB_NAME="ShopSphere_Test"; python -m pytest -q`.
The two dashboard tests need LibreOffice (`soffice`) and are skipped without it.

Connection settings: `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.

## Folders and deliverables

| Deliverable | Location |
|---|---|
| Source profiling report | `reports/01_source_profiling_report.md` |
| Data mapping document | `docs/data_mapping.md` |
| Python cleaning scripts | `src/` |
| Unified Orders Dataset | `data/processed/unified_orders.csv` |
| Data quality summary | `reports/02_data_quality_summary.md` |
| MySQL schema, views, dump | `sql/` |
| Business queries and report | `sql/03_business_queries.sql`, `reports/03_business_report.md` |
| Reconciliation engine and report | `sql/02_views.sql`, `reports/04_reconciliation_report.md` |
| Dashboard | `dashboard/ShopSphere_Dashboard.xlsx` |
| Database loader and backend API (Member 3) | `m3_load_mysql.py`, `web/app.py`, `config/db_config.py`, `docs/member3_database_api.md` |
| Documentation, demo script, contributions | `docs/` |

## Results on the synthetic data (before the incremental batch)

520 orders, revenue ₹1,116,685 (website ₹612,299, app ₹504,386), 117 reconciliation issues.

## Screenshots

![Dashboard](screenshots/dashboard.png)
![Pipeline run](screenshots/pipeline_run.png)
![Tests](screenshots/tests.png)
![MySQL](screenshots/mysql.png)
