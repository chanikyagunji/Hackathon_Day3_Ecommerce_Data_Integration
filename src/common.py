"""Shared paths, database connection and value-standardisation helpers."""
import hashlib
import os
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
import pymysql

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
REFERENCE = ROOT / "data" / "reference"
INCREMENTAL = ROOT / "data" / "incremental"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
SQL = ROOT / "sql"
DB_NAME = os.getenv("DB_NAME", "ShopSphere_Ecommerce_DB")

SOURCES = {
    "website_orders": "website_orders.csv",
    "mobile_orders": "mobile_orders.csv",
    "customers": "customers.csv",
    "products": "products.csv",
    "payments": "payments.csv",
    "deliveries": "deliveries.csv",
}

KEYS = {"website_orders": ["website_order_id", "product_id"], "mobile_orders": ["mobile_order_id", "item_code"],
        "customers": ["customer_id"], "products": ["product_id"], "payments": ["payment_id"],
        "deliveries": ["delivery_id"]}

# Slash and dash dates are read day-first (Indian convention).
DATE_FORMATS = ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%Y/%m/%d")


def connect(database=DB_NAME):
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "shopsphere"),
        password=os.getenv("DB_PASSWORD", "shopsphere"),
        database=database,
        charset="utf8mb4",
        autocommit=False,
    )


def query(conn, sql, params=None):
    """Run a SELECT and return a DataFrame."""
    with conn.cursor() as cur:
        cur.execute(sql, params)
        columns = [c[0] for c in cur.description]
        # dtype=object keeps SQL NULL as None and DECIMAL exact.
        return pd.DataFrame(list(cur.fetchall()), columns=columns, dtype=object)


def run_script(conn, path):
    text = re.sub(r"--[^\n]*", "", Path(path).read_text())
    with conn.cursor() as cur:
        for statement in text.split(";"):
            if statement.strip():
                cur.execute(statement)
    conn.commit()


def read_csv(path):
    """Read every column as text so that nothing is silently coerced."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def row_hash(source, row):
    payload = source + "|" + "|".join(f"{k}={str(v).strip()}" for k, v in row.items())
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def clean_text(value):
    return " ".join(str(value or "").split())


def clean_id(value):
    return clean_text(value).upper()


def clean_email(value):
    email = clean_text(value).lower()
    return email if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", email) else None


def name_key(value):
    return re.sub(r"[^a-z]", "", str(value or "").lower())


def clean_mobile(value):
    """Return a 10-digit Indian mobile number, or None if it cannot be one."""
    digits = re.sub(r"\D", "", str(value or ""))
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits if re.fullmatch(r"[6-9]\d{9}", digits) else None


def clean_date(value):
    text = clean_text(value)
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def clean_amount(value):
    """Parse money such as '₹1,200.50' or 'Rs. 900'. Must be greater than zero."""
    text = re.sub(r"(?i)₹|rs\.?|inr|,|\s", "", str(value or ""))
    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    if not number.is_finite() or number <= 0:
        return None
    return number.quantize(Decimal("0.01"))


def clean_quantity(value):
    number = clean_amount(value)
    if number is None or number != number.to_integral_value():
        return None
    return int(number)


ORDER_STATUS = {
    "placed": "PENDING", "pending": "PENDING", "confirmed": "PENDING", "processing": "PENDING",
    "shipped": "SHIPPED", "dispatched": "SHIPPED",
    "delivered": "DELIVERED", "completed": "DELIVERED",
    "cancelled": "CANCELLED", "canceled": "CANCELLED",
    "returned": "RETURNED",
}
PAYMENT_STATUS = {
    "success": "SUCCESS", "successful": "SUCCESS", "paid": "SUCCESS", "captured": "SUCCESS",
    "failed": "FAILED", "failure": "FAILED", "declined": "FAILED",
    "pending": "PENDING", "refunded": "REFUNDED",
}
DELIVERY_STATUS = {
    "delivered": "DELIVERED", "in transit": "IN_TRANSIT", "shipped": "IN_TRANSIT",
    "out for delivery": "IN_TRANSIT", "pending": "PENDING", "returned": "RETURNED",
}


def map_status(value, mapping):
    return mapping.get(clean_text(value).lower().replace("_", " "), "UNKNOWN")
