"""Acceptance tests from the brief. Uses a separate database that is dropped and rebuilt.

Run:  DB_NAME=ShopSphere_Test python -m pytest -q
"""
import shutil
import subprocess

import openpyxl
import pytest

import m3_load_mysql as etl
from src import dashboard
from src.common import (DB_NAME, INCREMENTAL, RAW, clean_amount, clean_date, clean_mobile, connect, query)

if "test" not in DB_NAME.lower():
    pytest.skip("set DB_NAME to a *test* database; these tests drop it", allow_module_level=True)


def one(sql):
    conn = connect()
    value = query(conn, sql).iloc[0, 0]
    conn.close()
    return value


@pytest.fixture(scope="module", autouse=True)
def database():
    etl.create_database(reset=True)
    etl.load(RAW)


def test_cleaning_helpers():
    assert clean_mobile("+91 98765 43210") == clean_mobile("098765-43210") == "9876543210"
    assert clean_mobile("12345") is None
    assert str(clean_date("05/03/2026")) == "2026-03-05"
    assert str(clean_amount("₹1,200")) == "1200.00"
    assert clean_amount("-5") is None and clean_amount("N/A") is None


def test_tc1_customer_matching():
    assert one("SELECT customer_id FROM Customer_Alias WHERE source_customer_id='CUST9001'") != "CUST9001"
    # same name, different contacts; and same phone, different people
    for cid in ("CUST8001", "CUST8002"):
        assert one(f"SELECT customer_id FROM Customer_Alias WHERE source_customer_id='{cid}'") == cid
    assert one("SELECT COUNT(*) FROM Data_Quality_Issues WHERE issue='AMBIGUOUS_MOBILE_NEEDS_REVIEW'") > 0


def test_tc2_product_mapping():
    assert one("SELECT product_id FROM Product_Mapping WHERE item_code='ITEM501'") == "PROD101"
    assert one("SELECT COUNT(*) FROM Order_Items WHERE source_code LIKE 'ITEM%' AND product_id='PROD101'") > 0


def test_tc3_no_duplicate_orders():
    before = one("SELECT COUNT(*) FROM Order_Items")
    log = etl.load(RAW)
    assert int(log.rows_new_or_changed.sum()) == 0
    assert one("SELECT COUNT(*) FROM Order_Items") == before
    assert one("SELECT COUNT(*) - COUNT(DISTINCT source_system, source_order_id) FROM Orders") == 0


def test_tc4_payment_mismatch():
    assert one("SELECT COUNT(*) FROM v_reconciliation WHERE issue_type='AMOUNT_MISMATCH' AND difference<0") > 0


def test_tc5_and_tc6_reconciliation():
    for kind in ("PAID_WITHOUT_DELIVERY", "CANCELLED_BUT_PAID", "ORDER_WITHOUT_PAYMENT",
                 "DELIVERED_BUT_CANCELLED"):
        assert one(f"SELECT COUNT(*) FROM v_reconciliation WHERE issue_type='{kind}'") > 0
    assert one("SELECT COUNT(*) FROM v_reconciliation WHERE issue_type='PAYMENT_WITHOUT_ORDER'") == 3


def test_tc7_incremental_load():
    orders = one("SELECT COUNT(*) FROM Orders")
    log = etl.load(INCREMENTAL / "batch_01").set_index("source")
    assert int(log.loc["website_orders", "rows_read"]) == 3
    assert int(log.loc["website_orders", "rows_new_or_changed"]) == 2
    assert one("SELECT COUNT(*) FROM Orders") == orders + 2
    assert one("SELECT order_status FROM Orders WHERE order_id='APP:MOB6001'") == "PENDING"
    assert one("SELECT COUNT(*) FROM Payments WHERE order_id IN ('WEB:WEB2001','APP:MOB6001')") == 2


def test_reverted_change_is_applied(tmp_path):
    header = "website_order_id,customer_id,product_id,order_date,quantity,unit_price,order_status\n"
    for status in ("Pending", "Shipped", "Pending"):
        (tmp_path / "website_orders.csv").write_text(header + f"WEB3001,CUST0004,PROD101,2026-12-17,1,1499,{status}\n")
        etl.load(tmp_path)
    assert one("SELECT order_status FROM Orders WHERE order_id='WEB:WEB3001'") == "PENDING"


@pytest.mark.skipif(not shutil.which("soffice"), reason="LibreOffice needed to recalculate formulas")
@pytest.mark.parametrize("source,status", [("All", "All"), ("MOBILE_APP", "DELIVERED")])
def test_dashboard_matches_database(tmp_path, source, status):
    path = tmp_path / "d.xlsx"
    dashboard.main(path)
    book = openpyxl.load_workbook(path)
    book["Dashboard"]["B4"], book["Dashboard"]["H4"] = source, status
    book.save(path)
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp_path / "out"), str(path)],
                   check=True, capture_output=True)
    sheet = openpyxl.load_workbook(tmp_path / "out" / "d.xlsx", data_only=True)["Dashboard"]
    where = "1=1" if source == "All" else f"source_system='{source}' AND order_status='{status}'"
    assert sheet["A7"].value == one(f"SELECT COUNT(*) FROM v_order_summary WHERE {where}")
    expected = one(f"SELECT COALESCE(SUM(order_amount),0) FROM v_order_summary WHERE is_revenue=1 AND {where}")
    assert sheet["C7"].value == pytest.approx(float(expected))
    issues = one(f"""SELECT COUNT(*) FROM v_reconciliation r JOIN v_order_summary s ON s.order_id=r.order_id
                     WHERE {where}""")
    assert sheet["I7"].value == issues
