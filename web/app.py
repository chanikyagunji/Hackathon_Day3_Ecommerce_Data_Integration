"""Member 3: backend REST API over ShopSphere_Ecommerce_DB.

Run:  python -m web.app          (http://127.0.0.1:5000)
Loading data through the API needs the API_KEY environment variable to be set.
"""
import hmac
import os
import threading
from datetime import date
from decimal import Decimal

from flask import Flask, abort, jsonify, request
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException

import m3_load_mysql
from config.db_config import connect
from src.common import INCREMENTAL, SQL, query
from src.reports import named_queries


class JSONProvider(DefaultJSONProvider):
    sort_keys = False

    @staticmethod
    def default(value):
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, date):
            return value.isoformat()
        return DefaultJSONProvider.default(value)


app = Flask(__name__)
app.json = JSONProvider(app)
load_lock = threading.Lock()


def rows(sql, params=None):
    conn = connect()
    try:
        return query(conn, sql, params).to_dict("records")
    finally:
        conn.close()


def whole_number(name, default, maximum):
    text = request.args.get(name, str(default))
    if not (text.isascii() and text.isdigit()) or not 1 <= int(text) <= maximum:
        abort(400, f"{name} must be a whole number from 1 to {maximum}")
    return int(text)


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify(error=error.description), error.code


@app.get("/")
def index():
    return jsonify(endpoints=sorted(f"{'/'.join(sorted(r.methods - {'HEAD', 'OPTIONS'}))} {r.rule}"
                                    for r in app.url_map.iter_rules() if r.endpoint != "static"))


@app.get("/api/health")
def health():
    rows("SELECT 1 AS ok")
    return jsonify(status="ok")


@app.get("/api/summary")
def summary():
    totals = rows("""SELECT COUNT(*) AS total_orders,
                            COALESCE(SUM(CASE WHEN is_revenue = 1 THEN order_amount END), 0) AS total_revenue
                     FROM v_order_summary""")[0]
    totals["by_source"] = rows("""SELECT source_system, COUNT(*) AS orders,
                                         SUM(CASE WHEN is_revenue = 1 THEN order_amount END) AS revenue
                                  FROM v_order_summary GROUP BY source_system""")
    totals["reconciliation_issues"] = rows("SELECT COUNT(*) AS n FROM v_reconciliation")[0]["n"]
    return jsonify(totals)


@app.get("/api/orders")
def orders():
    """One row per order line. Filters: source, status, city, category, date_from, date_to."""
    where, params = ["1=1"], []
    for name, clause in [("source", "source_system = %s"), ("status", "order_status = %s"), ("city", "city = %s"),
                         ("category", "category = %s"), ("date_from", "order_date >= %s"),
                         ("date_to", "order_date <= %s")]:
        value = request.args.get(name)
        if not value:
            continue
        if name.startswith("date_"):
            try:
                value = date.fromisoformat(value)
            except ValueError:
                abort(400, f"{name} must be YYYY-MM-DD")
        where.append(clause)
        params.append(value)
    page, per_page = whole_number("page", 1, 100000), whole_number("per_page", 20, 100)
    condition = " AND ".join(where)  # fixed clauses only; user values are bound parameters
    total = rows(f"SELECT COUNT(*) AS n FROM v_unified_orders WHERE {condition}", params)[0]["n"]
    data = rows(f"SELECT * FROM v_unified_orders WHERE {condition} "
                "ORDER BY order_date DESC, order_id, source_code LIMIT %s OFFSET %s",
                [*params, per_page, (page - 1) * per_page])
    return jsonify(page=page, per_page=per_page, total_lines=total, data=data)


@app.get("/api/orders/<order_id>")
def order_detail(order_id):
    found = rows("SELECT * FROM v_order_summary WHERE order_id = %s", [order_id])
    if not found:
        abort(404, "order not found")
    order = found[0]
    for key, table in [("items", "Order_Items"), ("payments", "Payments"), ("deliveries", "Deliveries")]:
        order[key] = rows(f"SELECT * FROM {table} WHERE order_id = %s", [order_id])
    order["issues"] = rows("SELECT issue_type, severity, detail FROM v_reconciliation WHERE order_id = %s",
                           [order_id])
    return jsonify(order)


@app.get("/api/customers/<customer_id>")
def customer_detail(customer_id):
    """Accepts a central or a duplicate source customer id."""
    found = rows("""SELECT c.* FROM Customer_Alias a JOIN Customers c ON c.customer_id = a.customer_id
                    WHERE a.source_customer_id = %s""", [customer_id])
    if not found:
        abort(404, "customer not found")
    customer = found[0]
    customer["orders"] = rows("""SELECT order_id, source_system, order_date, order_status, order_amount
                                 FROM v_order_summary WHERE customer_id = %s ORDER BY order_date DESC""",
                              [customer["customer_id"]])
    return jsonify(customer)


@app.get("/api/products")
def products():
    return jsonify(rows("SELECT * FROM Products WHERE product_id <> 'UNKNOWN' ORDER BY product_id"))


@app.get("/api/reports")
def report_list():
    return jsonify([name for name, _ in named_queries(SQL / "03_business_queries.sql")])


@app.get("/api/reports/<name>")
def report(name):
    queries = dict(named_queries(SQL / "03_business_queries.sql"))
    if name not in queries:
        abort(404, "unknown report, see /api/reports")
    return jsonify(rows(queries[name]))


@app.get("/api/reconciliation")
def reconciliation():
    where, params = ["1=1"], []
    for name, column in [("type", "issue_type"), ("severity", "severity")]:
        if request.args.get(name):
            where.append(f"{column} = %s")
            params.append(request.args[name])
    data = rows(f"SELECT * FROM v_reconciliation WHERE {' AND '.join(where)} ORDER BY issue_type, reference", params)
    return jsonify(count=len(data), data=data)


@app.post("/api/load/<batch>")
def load_batch(batch):
    """Incremental load of data/incremental/<batch>. Send the key in the X-API-Key header."""
    key = os.getenv("API_KEY")
    if not key:
        abort(403, "loading is disabled until API_KEY is set on the server")
    if not hmac.compare_digest(request.headers.get("X-API-Key", "").encode(), key.encode()):
        abort(401, "invalid API key")
    folders = {p.name: p for p in INCREMENTAL.iterdir() if p.is_dir()}  # never build a path from input
    if batch not in folders:
        abort(404, "batch folder not found")
    with load_lock:
        log = m3_load_mysql.load(folders[batch])
    return jsonify(batch=batch, result=log.to_dict("records"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
