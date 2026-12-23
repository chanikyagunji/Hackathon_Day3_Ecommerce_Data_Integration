"""Member 3: create the MySQL database, then full or incremental load.

Usage:  python m3_load_mysql.py [folder] [--reset]


A full load is an incremental load into an empty database, so there is one code path:
  1. hash every raw row and skip rows unchanged since the last load (Etl_Row_Hash, per business key)
  2. clean the remaining rows
  3. upsert them on their business keys
"""
import argparse
import hashlib
from pathlib import Path

from src.common import (DB_NAME, DELIVERY_STATUS, KEYS, ORDER_STATUS, PAYMENT_STATUS, RAW, REFERENCE, SOURCES, SQL,
                        clean_amount, clean_date, clean_email, clean_id, clean_mobile, clean_quantity,
                        clean_text, connect, map_status, name_key, query, read_csv, row_hash, run_script)

UNKNOWN_PRODUCT = "UNKNOWN"


class Loader:
    def __init__(self, conn, folder):
        self.conn = conn
        self.folder = Path(folder)
        self.cur = conn.cursor()

    def issue(self, source, key, issue, detail=""):
        digest = hashlib.sha256(f"{source}|{key}|{issue}|{detail}".encode()).hexdigest()
        self.cur.execute("INSERT IGNORE INTO Data_Quality_Issues VALUES (%s,%s,%s,%s,%s)",
                         (digest, source, key or "(blank)", issue, str(detail)[:255]))

    def upsert(self, table, values):
        columns = ", ".join(values)
        marks = ", ".join(["%s"] * len(values))
        updates = ", ".join(f"{c}=new.{c}" for c in values)
        self.cur.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks}) AS new "
                         f"ON DUPLICATE KEY UPDATE {updates}", list(values.values()))

    def pending_rows(self, source):
        """Rows of this source that are new or changed since earlier loads."""
        path = self.folder / SOURCES[source]
        if not path.exists():
            return []
        rows = read_csv(path).to_dict("records")
        stored = dict(query(self.conn, "SELECT record_key, row_hash FROM Etl_Row_Hash WHERE source=%s",
                            (source,)).values.tolist())
        latest = {}  # business key -> (hash, row); the last row in the file wins
        for row in rows:
            digest = row_hash(source, row)
            parts = [clean_id(row[c]) for c in KEYS[source]]
            key = "|".join(parts) if all(parts) else digest
            if key in latest:
                same = latest[key][0] == digest
                self.issue(source, key, "EXACT_DUPLICATE_ROW_REMOVED" if same else "CONFLICTING_DUPLICATE_LAST_KEPT")
            latest[key] = (digest, row)
        pending = []
        for key, (digest, row) in latest.items():
            if stored.get(key) != digest:
                pending.append(row)
                self.upsert("Etl_Row_Hash", {"source": source, "record_key": key[:80], "row_hash": digest})
        self.cur.execute("INSERT INTO Etl_Load_Log (folder, source, rows_read, rows_new_or_changed) "
                         "VALUES (%s,%s,%s,%s)", (self.folder.name, source, len(rows), len(pending)))
        return pending

    # ---- master data -------------------------------------------------------
    def load_products(self):
        self.upsert("Products", {"product_id": UNKNOWN_PRODUCT, "product_name": "Unmapped product",
                                 "category": "Unmapped", "brand": None, "unit_price": None, "stock_quantity": None})
        for r in self.pending_rows("products"):
            self.upsert("Products", {
                "product_id": clean_id(r["product_id"]), "product_name": clean_text(r["product_name"]),
                "category": clean_text(r["category"]) or "Uncategorised", "brand": clean_text(r["brand"]),
                "unit_price": clean_amount(r["unit_price"]),
                "stock_quantity": int(r["stock_quantity"]) if r["stock_quantity"].strip().isdigit() else None})
        for r in read_csv(REFERENCE / "product_mapping.csv").to_dict("records"):
            self.upsert("Product_Mapping", {"item_code": clean_id(r["item_code"]),
                                            "product_id": clean_id(r["product_id"])})

    def load_customers(self):
        """Merge only on mobile/email PLUS a second matching attribute. Never on name alone."""
        known = query(self.conn, "SELECT * FROM Customers").to_dict("records")
        aliases = dict(query(self.conn, "SELECT source_customer_id, customer_id FROM Customer_Alias").values.tolist())
        for r in sorted(self.pending_rows("customers"), key=lambda x: clean_id(x["customer_id"])):
            source_id = clean_id(r["customer_id"])
            if not source_id:
                self.issue("customers", r["customer_name"], "MISSING_CUSTOMER_ID")
                continue
            new = {"customer_name": clean_text(r["customer_name"]).title(), "email": clean_email(r["email"]),
                   "mobile_number": clean_mobile(r["mobile_number"]), "city": clean_text(r["city"]).title(),
                   "registration_date": clean_date(r["registration_date"])}
            if not new["mobile_number"]:
                self.issue("customers", source_id, "INVALID_MOBILE", r["mobile_number"])
            target, rule = aliases.get(source_id), "UPDATE"
            if target is None:
                target, rule = source_id, "OWN_RECORD"
                for c in known:
                    same_mobile = new["mobile_number"] and new["mobile_number"] == c["mobile_number"]
                    same_email = new["email"] and new["email"] == c["email"]
                    same_name = name_key(new["customer_name"]) == name_key(c["customer_name"])
                    if same_mobile and same_email:
                        target, rule = c["customer_id"], "MOBILE_AND_EMAIL"
                    elif same_name and (same_mobile or same_email):
                        target, rule = c["customer_id"], "NAME_AND_CONTACT"
                    elif same_mobile or same_email:
                        self.issue("customers", source_id, "SHARED_CONTACT_NOT_MERGED", f"also {c['customer_id']}")
                        continue
                    else:
                        continue
                    break
            if target == source_id:
                self.upsert("Customers", {"customer_id": source_id, **new})
                known = [c for c in known if c["customer_id"] != source_id] + [{"customer_id": source_id, **new}]
                if rule == "UPDATE":
                    rule = "OWN_RECORD"
            else:
                self.issue("customers", source_id, "DUPLICATE_CUSTOMER_MERGED", f"into {target} ({rule})")
            aliases[source_id] = target
            self.upsert("Customer_Alias", {"source_customer_id": source_id, "customer_id": target, "match_rule": rule})

    # ---- orders ------------------------------------------------------------
    def load_orders(self, source):
        web = source == "website_orders"
        system, prefix = ("WEBSITE", "WEB") if web else ("MOBILE_APP", "APP")
        columns = (("website_order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price", "order_status")
                   if web else
                   ("mobile_order_id", "customer_mobile", "item_code", "purchase_date", "item_quantity", "selling_price", "status"))
        aliases = dict(query(self.conn, "SELECT source_customer_id, customer_id FROM Customer_Alias").values.tolist())
        mobiles = query(self.conn, "SELECT mobile_number, customer_id FROM Customers WHERE mobile_number IS NOT NULL")
        by_mobile = mobiles.groupby("mobile_number")["customer_id"].apply(list).to_dict()
        products = set(query(self.conn, "SELECT product_id FROM Products")["product_id"])
        mapping = dict(query(self.conn, "SELECT item_code, product_id FROM Product_Mapping").values.tolist())

        for r in self.pending_rows(source):
            ref, who, code, day, qty, price, status = (r[c] for c in columns)
            ref, code = clean_id(ref), clean_id(code)
            if not ref:
                self.issue(source, code, "MISSING_ORDER_ID_REJECTED")
                continue
            if web:
                who = clean_id(who)
                customer = aliases.get(who)
                product = code if code in products else UNKNOWN_PRODUCT
            else:
                who = clean_mobile(who) or clean_text(who)
                matches = by_mobile.get(who, [])
                customer = matches[0] if len(matches) == 1 else None
                if len(matches) > 1:
                    self.issue(source, ref, "AMBIGUOUS_MOBILE_NEEDS_REVIEW", who)
                product = mapping.get(code, UNKNOWN_PRODUCT)
            values = {"order_date": clean_date(day), "quantity": clean_quantity(qty), "unit_price": clean_amount(price)}
            state = map_status(status, ORDER_STATUS)
            checks = [(customer is None, "UNMATCHED_CUSTOMER", who), (product == UNKNOWN_PRODUCT, "INVALID_PRODUCT_REFERENCE", code),
                      (values["order_date"] is None, "INVALID_DATE", day), (values["quantity"] is None, "INVALID_QUANTITY", qty),
                      (values["unit_price"] is None, "INVALID_PRICE", price), (state == "UNKNOWN", "UNKNOWN_STATUS", status)]
            for failed, issue, detail in checks:
                if failed:
                    self.issue(source, ref, issue, detail)
            order_id = f"{prefix}:{ref}"
            self.upsert("Orders", {"order_id": order_id, "source_system": system, "source_order_id": ref,
                                   "customer_id": customer, "source_customer_ref": who,
                                   "order_date": values["order_date"], "order_status": state})
            self.upsert("Order_Items", {"order_id": order_id, "product_id": product, "source_code": code,
                                        "quantity": values["quantity"], "unit_price": values["unit_price"]})

    # ---- payments and deliveries ------------------------------------------
    def load_payments(self):
        for r in self.pending_rows("payments"):
            pid, amount = clean_id(r["payment_id"]), clean_amount(r["payment_amount"])
            if not pid:
                self.issue("payments", r["order_reference"], "MISSING_PAYMENT_ID_REJECTED")
                continue
            if amount is None:
                self.issue("payments", pid, "INVALID_PAYMENT_AMOUNT", r["payment_amount"])
            self.upsert("Payments", {"payment_id": pid, "order_reference": clean_id(r["order_reference"]),
                                     "payment_date": clean_date(r["payment_date"]),
                                     "payment_method": clean_text(r["payment_method"]), "payment_amount": amount,
                                     "payment_status": map_status(r["payment_status"], PAYMENT_STATUS)})

    def load_deliveries(self):
        for r in self.pending_rows("deliveries"):
            did = clean_id(r["delivery_id"])
            if not did:
                self.issue("deliveries", r["order_reference"], "MISSING_DELIVERY_ID_REJECTED")
                continue
            self.upsert("Deliveries", {"delivery_id": did, "order_reference": clean_id(r["order_reference"]),
                                       "courier_partner": clean_text(r["courier_partner"]),
                                       "dispatch_date": clean_date(r["dispatch_date"]),
                                       "delivery_date": clean_date(r["delivery_date"]),
                                       "delivery_status": map_status(r["delivery_status"], DELIVERY_STATUS)})

    def relink(self):
        """Attach payments/deliveries/customers that arrived before their parent record."""
        for table in ("Payments", "Deliveries"):
            self.cur.execute(f"""
                UPDATE {table} t JOIN (SELECT source_order_id, MIN(order_id) AS order_id FROM Orders
                                       GROUP BY source_order_id HAVING COUNT(*) = 1) o
                  ON o.source_order_id = t.order_reference
                SET t.order_id = o.order_id WHERE t.order_id IS NULL""")
        self.cur.execute("""UPDATE Orders o JOIN Customer_Alias a ON a.source_customer_id = o.source_customer_ref
                            SET o.customer_id = a.customer_id
                            WHERE o.customer_id IS NULL AND o.source_system = 'WEBSITE'""")
        self.cur.execute("""UPDATE Orders o JOIN (SELECT mobile_number, MIN(customer_id) AS customer_id FROM Customers
                                                  GROUP BY mobile_number HAVING COUNT(*) = 1) c
                              ON c.mobile_number = o.source_customer_ref
                            SET o.customer_id = c.customer_id
                            WHERE o.customer_id IS NULL AND o.source_system = 'MOBILE_APP'""")

    def run(self):
        self.load_products()
        self.load_customers()
        self.load_orders("website_orders")
        self.load_orders("mobile_orders")
        self.load_payments()
        self.load_deliveries()
        self.relink()


def create_database(reset=False):
    """`reset` drops the database. Set DB_NAME to point elsewhere."""
    conn = connect(database=None)
    with conn.cursor() as cur:
        if reset:
            cur.execute(f"DROP DATABASE IF EXISTS `{DB_NAME}`")
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4")
        cur.execute(f"USE `{DB_NAME}`")
    run_script(conn, SQL / "01_schema.sql")
    run_script(conn, SQL / "02_views.sql")
    conn.close()


def load(folder=RAW):
    """Load one folder of source files as a single all-or-nothing transaction."""
    conn = connect()
    try:
        before = int(query(conn, "SELECT COALESCE(MAX(load_id), 0) FROM Etl_Load_Log").iloc[0, 0])
        Loader(conn, folder).run()
        conn.commit()
        log = query(conn, "SELECT source, rows_read, rows_new_or_changed FROM Etl_Load_Log "
                          "WHERE load_id > %s ORDER BY load_id", (before,))
        return log.astype({"rows_read": int, "rows_new_or_changed": int})
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", default=str(RAW), help="folder holding new source files")
    parser.add_argument("--reset", action="store_true", help="DROP and rebuild the database first")
    args = parser.parse_args()
    create_database(reset=args.reset)
    print(load(args.folder).to_string(index=False))
