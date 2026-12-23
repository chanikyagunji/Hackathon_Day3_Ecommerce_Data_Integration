# Member 3 (Chanu): MySQL Database and Backend API (Stage 04)

| File | What it does |
|---|---|
| `config/db_config.py` | connection settings and `connect()` |
| `m3_load_mysql.py` | creates the database, full load, incremental load |
| `web/app.py` | REST API over the database |
| `sql/01_schema.sql`, `sql/02_views.sql` | tables, keys, indexes, views |

## Schema

```
Customers 1--* Customer_Alias
Customers 1--* Orders 1--* Order_Items *--1 Products 1--* Product_Mapping
                 Orders 1--* Payments
                 Orders 1--* Deliveries
```
`Etl_Row_Hash`, `Etl_Load_Log` and `Data_Quality_Issues` support loading.
`Payments.order_id` and `Deliveries.order_id` may be NULL, so unmatched records are kept and reported.

## Data loading
1. Read each CSV as text.
2. Skip rows whose hash is unchanged for that business key.
3. Clean, then `INSERT ... ON DUPLICATE KEY UPDATE`.
4. The whole folder is one transaction: any error rolls all of it back.
5. Link payments and deliveries that arrived before their order.

A full load is an incremental load into an empty database, so there is one code path.

## API

```bash
python -m web.app          # http://127.0.0.1:5000
```

| Method and path | Returns |
|---|---|
| GET `/api/health`, `/api/summary` | status; totals by source |
| GET `/api/orders` | order lines; `source, status, city, category, date_from, date_to, page, per_page` |
| GET `/api/orders/WEB:WEB1001` | order with items, payments, deliveries, issues |
| GET `/api/customers/CUST0001` | customer and order history |
| GET `/api/products`, `/api/reports`, `/api/reports/<name>` | products; business reports |
| GET `/api/reconciliation` | issues; `type, severity` |
| POST `/api/load/batch_01` | incremental load; needs header `X-API-Key` |

To enable loading, set `API_KEY` before starting (`export API_KEY=choose-a-key`, or
`$env:API_KEY="choose-a-key"` in PowerShell), then
`curl -X POST -H "X-API-Key: choose-a-key" http://127.0.0.1:5000/api/load/batch_01`.

The GET endpoints have no login and return customer details, so the server listens on this computer only.

## Questions you may be asked
- **Why an alias table?** Duplicate customer ids map to one customer without losing the original id.
- **Why `Order_Items`?** One order can hold several products.
- **How are duplicate inserts prevented?** Unique (source_system, source_order_id) plus upsert.
- **How does incremental loading work?** A SHA-256 hash is stored per business key; only new or changed rows are written.
- **How is SQL injection avoided?** User values are passed as query parameters, never joined into SQL.
