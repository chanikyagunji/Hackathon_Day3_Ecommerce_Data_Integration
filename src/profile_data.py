"""Stage 01: profile the six source datasets."""
import pandas as pd

from src.common import KEYS, RAW, REPORTS, SOURCES, read_csv

def md_table(frame):
    head = "| " + " | ".join(map(str, frame.columns)) + " |"
    rule = "|" + "---|" * len(frame.columns)
    body = ["| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |"
            for row in frame.itertuples(index=False)]
    return "\n".join([head, rule, *body])


def main(folder=RAW):
    lines = ["# Source Data Profiling Report", ""]
    summary = []
    details = []
    for name, filename in SOURCES.items():
        text = read_csv(folder / filename)
        typed = pd.read_csv(folder / filename)
        key = KEYS[name]
        summary.append({"dataset": name, "records": len(text), "columns": len(text.columns),
                        "exact_duplicate_rows": int(text.duplicated().sum()),
                        "rows_repeating_a_business_key": int(text.duplicated(key).sum()),
                        "missing_values": int((text == "").sum().sum()), "business_key": " + ".join(key)})
        columns = pd.DataFrame({"column": text.columns,
                                "inferred_type": [str(typed[c].dtype) for c in text.columns],
                                "missing": [int((text[c] == "").sum()) for c in text.columns],
                                "distinct": [int(text[c].nunique()) for c in text.columns],
                                "sample": [text[c].iloc[0] for c in text.columns]})
        details += [f"## {name}", "", md_table(columns), ""]
    lines += [md_table(pd.DataFrame(summary)), "", *details,
              "## Website vs mobile order structure", "",
              md_table(pd.DataFrame(
                  [("website_order_id", "mobile_order_id", "order_id (WEB:/APP: prefix)"),
                   ("customer_id", "customer_mobile", "customer_id via mobile match"),
                   ("product_id", "item_code", "product_id via mapping table"),
                   ("order_date", "purchase_date", "order_date (ISO)"),
                   ("quantity", "item_quantity", "quantity"),
                   ("unit_price", "selling_price", "unit_price"),
                   ("order_status", "status", "order_status")], columns=["website", "mobile", "unified"])), "",
              "## Common business keys", "",
              "- `customer_id`: website orders to customer master. Mobile orders link through `mobile_number`.",
              "- `product_id`: website orders to product master. Mobile `item_code` needs `data/reference/product_mapping.csv`.",
              "- `order_reference`: payments and deliveries to the source order id.", ""]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "01_source_profiling_report.md").write_text("\n".join(lines))
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
