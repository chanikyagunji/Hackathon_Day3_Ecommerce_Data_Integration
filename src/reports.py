"""Stages 03, 05, 06: export unified data, business reports and reconciliation."""
import re

from src.common import PROCESSED, REPORTS, SQL, connect, query
from src.profile_data import md_table

EXPORTS = {
    "unified_orders": "SELECT * FROM v_unified_orders ORDER BY order_date, order_id, source_code",
    "customers_clean": "SELECT * FROM Customers ORDER BY customer_id",
    "customer_alias": "SELECT * FROM Customer_Alias ORDER BY source_customer_id",
    "products_clean": "SELECT * FROM Products ORDER BY product_id",
    "payments_clean": "SELECT * FROM Payments ORDER BY payment_id",
    "deliveries_clean": "SELECT * FROM Deliveries ORDER BY delivery_id",
    "data_quality_issues": "SELECT source, record_key, issue, detail FROM Data_Quality_Issues ORDER BY source, issue, record_key",
}


def named_queries(path):
    parts = re.split(r"^-- name: (\S+)\s*$", path.read_text(), flags=re.M)[1:]
    for name, body in zip(parts[::2], parts[1::2]):
        yield name, re.sub(r"--[^\n]*", "", body).strip().rstrip(";")


def main():
    conn = connect()
    for folder in (PROCESSED, REPORTS / "business", REPORTS / "reconciliation"):
        folder.mkdir(parents=True, exist_ok=True)
    for name, sql in EXPORTS.items():
        query(conn, sql).to_csv(PROCESSED / f"{name}.csv", index=False)

    quality = query(conn, "SELECT source, issue, COUNT(*) AS records FROM Data_Quality_Issues "
                          "GROUP BY source, issue ORDER BY source, issue")
    counts = query(conn, " UNION ALL ".join(
        f"SELECT '{t}' AS table_name, COUNT(*) AS records FROM {t}"
        for t in ("Customers", "Products", "Orders", "Order_Items", "Payments", "Deliveries")))
    (REPORTS / "02_data_quality_summary.md").write_text(
        "# Data Quality Summary\n\n## Records in the central database\n\n" + md_table(counts)
        + "\n\nProducts includes one `UNKNOWN` placeholder for unmapped references.\n\n## Issues detected\n\n"
        + md_table(quality) + "\n\nRecord-level detail: `data/processed/data_quality_issues.csv`.\n")

    report = ["# Business Intelligence Report", "",
              "Data is synthetic. Revenue excludes cancelled and returned orders, and orders whose "
              "price or quantity is invalid.", ""]
    for name, sql in named_queries(SQL / "03_business_queries.sql"):
        frame = query(conn, sql)
        frame.to_csv(REPORTS / "business" / f"{name}.csv", index=False)
        report += [f"## {name.replace('_', ' ')}", ""]
        if len(frame) > 15:
            report += [f"{len(frame)} rows, first 10 shown. Full list: `business/{name}.csv`.", "",
                       md_table(frame.head(10)), ""]
        else:
            report += [md_table(frame) if len(frame) else "No matching records.", ""]
    (REPORTS / "03_business_report.md").write_text("\n".join(report))

    issues = query(conn, "SELECT * FROM v_reconciliation ORDER BY issue_type, reference")
    issues.to_csv(REPORTS / "reconciliation" / "all_issues.csv", index=False)
    for issue_type, group in issues.groupby("issue_type"):
        group.to_csv(REPORTS / "reconciliation" / f"{issue_type.lower()}.csv", index=False)
    summary = (issues.groupby(["issue_type", "severity"]).agg(
        records=("reference", "size")).reset_index())
    lines = ["# Order Reconciliation Report", "", f"**Total issues: {len(issues)}**", "", md_table(summary), ""]
    for issue_type, group in issues.groupby("issue_type"):
        shown = group[["reference", "order_amount", "paid_amount", "difference", "detail"]].head(10)
        lines += [f"## {issue_type}", "", md_table(shown), ""]
        if len(group) > 10:
            lines += [f"Showing 10 of {len(group)}. Full list: `reconciliation/{issue_type.lower()}.csv`.", ""]
    (REPORTS / "04_reconciliation_report.md").write_text("\n".join(lines))
    conn.close()
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
