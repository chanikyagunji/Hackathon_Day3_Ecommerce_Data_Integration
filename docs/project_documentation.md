# Project Documentation

## Architecture

```
6 source CSVs + product mapping
        |  src/profile_data.py   profiling report
        v
    m3_load_mysql.py             clean, match, upsert (one transaction)
        v
MySQL ShopSphere_Ecommerce_DB    tables + views (business rules)
        |-- src/reports.py       unified dataset, BI report, reconciliation
        `-- src/dashboard.py     Excel dashboard
```

## Business rules and assumptions

- Revenue excludes CANCELLED and RETURNED orders, and orders with an invalid price or quantity.
- "Paid" is the sum of SUCCESS payments, so a failed attempt followed by a success is not a mismatch.
- An unknown order amount is never compared with a payment.
- Low stock is 15 units or fewer; high sales is above the average units per product.
- COD payments are taken as recorded in the payment file.
- The brief mentions marketplaces but supplies no marketplace dataset, so none is integrated.

## Acceptance test cases

| Case | How it is handled | Test |
|---|---|---|
| 1 Customer matching | merge needs two matching attributes; `Customer_Alias` keeps the trail | `test_tc1_customer_matching` |
| 2 Product mapping | `Product_Mapping` table links ITEM501 to PROD101 | `test_tc2_product_mapping` |
| 3 Duplicate orders | unique (source_system, source_order_id), upsert, row hashes | `test_tc3_no_duplicate_orders` |
| 4 Payment mismatch | `AMOUNT_MISMATCH` with paid minus order amount (4500 vs 5000 gives -500) | `test_tc4_payment_mismatch` |
| 5 Missing delivery | `PAID_WITHOUT_DELIVERY`: LOW if awaiting dispatch, HIGH otherwise | `test_tc5_and_tc6_reconciliation` |
| 6 Cancelled order | `CANCELLED_BUT_PAID`, severity CRITICAL | `test_tc5_and_tc6_reconciliation` |
| 7 Incremental loading | hash per business key; only new or changed rows are written | `test_tc7_incremental_load` |

## Incremental loading

Put each hour's extract in its own folder (same file names, any subset) and run
`python m3_load_mysql.py <folder>`. Unchanged rows are skipped. Payments or deliveries that
arrive before their order are linked on a later load. A cron entry for hourly runs:

```
0 * * * * cd /path/to/repo && python m3_load_mysql.py /path/to/latest_extract && python -m src.reports && python -m src.dashboard
```

## Limitations

- Source data is synthetic.
- Rows deleted in a source system, or lines removed from an order, are not deleted centrally.
- The dashboard is Excel. No Power BI `.pbix` file is included; see `power_bi_guide.md`.
- Database credentials default to local demo values; set `DB_USER` and `DB_PASSWORD` elsewhere.
